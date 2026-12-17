"""Document metadata intake that never retains user supplied document contents."""

from __future__ import annotations

import hashlib
from typing import Any

from .models import DomainError, Principal, row_dict, rows_dict
from .util import new_id, now_utc, record_audit
from .validation import bounded_number, required_text

ALLOWED_MEDIA = {"application/pdf", "image/jpeg", "image/png", "text/plain"}
MAX_DOCUMENT_BYTES = 1_048_576


def register_document(connection: Any, principal: Principal, payload: dict[str, Any]) -> dict[str, Any]:
    name = validate_document_name(required_text(payload, "name", "Document name", 120))
    media_type = required_text(payload, "media_type", "Media type", 80).lower()
    if media_type not in ALLOWED_MEDIA:
        raise DomainError("This demo accepts PDF, JPEG, PNG, and plain-text metadata only.", 415, "unsupported_media")
    content = payload.get("content", "")
    if not isinstance(content, str):
        raise DomainError("Document content must be text in this local demo.", 422, "validation_error")
    content_bytes = content.encode("utf-8")
    declared = bounded_number(payload, "byte_size", "Document size", 0, MAX_DOCUMENT_BYTES, len(content_bytes))
    if declared != len(content_bytes):
        raise DomainError("Declared size must match the supplied UTF-8 sample content.", 422, "size_mismatch")
    if declared == 0:
        raise DomainError("An empty document cannot be registered.", 422, "validation_error")
    claim_id = payload.get("claim_id")
    policy_id = payload.get("policy_id")
    if bool(claim_id) == bool(policy_id):
        raise DomainError("Provide exactly one claim_id or policy_id.", 422, "validation_error")
    if claim_id:
        exists = connection.execute(
            "SELECT c.id,q.broker_id FROM claims c JOIN policies p ON p.id=c.policy_id "
            "JOIN proposals q ON q.id=p.proposal_id WHERE c.id=?", (claim_id,),
        ).fetchone()
        if exists is None:
            raise DomainError("Claim was not found.", 404, "not_found")
        if principal.role == "broker" and exists["broker_id"] != principal.subject:
            raise DomainError("Claim was not found.", 404, "not_found")
        classification = "CLAIM_SUPPORTING"
    else:
        exists = connection.execute(
            "SELECT p.id,q.broker_id FROM policies p JOIN proposals q ON q.id=p.proposal_id WHERE p.id=?",
            (policy_id,),
        ).fetchone()
        if exists is None:
            raise DomainError("Policy was not found.", 404, "not_found")
        if principal.role == "broker" and exists["broker_id"] != principal.subject:
            raise DomainError("Policy was not found.", 404, "not_found")
        classification = "POLICY_SUPPORTING"
    document_id = new_id("doc")
    created = now_utc()
    digest = hashlib.sha256(content_bytes).hexdigest()
    connection.execute(
        "INSERT INTO documents(id,claim_id,policy_id,name,media_type,byte_size,checksum,classification,uploaded_by,created_at) "
        "VALUES(?,?,?,?,?,?,?,?,?,?)",
        (document_id, claim_id, policy_id, name, media_type, int(declared), digest, classification, principal.subject, created),
    )
    record_audit(connection, principal, "document.registered", "document", document_id,
                 {"claim_id": claim_id, "policy_id": policy_id, "media_type": media_type,
                  "byte_size": int(declared), "checksum": digest})
    return {"id": document_id, "claim_id": claim_id, "policy_id": policy_id, "name": name,
            "media_type": media_type, "byte_size": int(declared), "checksum": digest,
            "classification": classification, "content_retained": False}


def list_documents(connection: Any, principal: Principal, claim_id: str | None = None,
                   policy_id: str | None = None) -> list[dict[str, Any]]:
    if claim_id:
        allowed = connection.execute(
            "SELECT q.broker_id FROM claims c JOIN policies p ON p.id=c.policy_id "
            "JOIN proposals q ON q.id=p.proposal_id WHERE c.id=?", (claim_id,),
        ).fetchone()
        if allowed is None or (principal.role == "broker" and allowed["broker_id"] != principal.subject):
            raise DomainError("Claim was not found.", 404, "not_found")
        return rows_dict(connection.execute(
            "SELECT id,name,media_type,byte_size,checksum,classification,uploaded_by,created_at "
            "FROM documents WHERE claim_id=? ORDER BY created_at DESC", (claim_id,),
        ))
    allowed = connection.execute(
        "SELECT q.broker_id FROM policies p JOIN proposals q ON q.id=p.proposal_id WHERE p.id=?",
        (policy_id,),
    ).fetchone()
    if allowed is None or (principal.role == "broker" and allowed["broker_id"] != principal.subject):
        raise DomainError("Policy was not found.", 404, "not_found")
    return rows_dict(connection.execute(
        "SELECT id,name,media_type,byte_size,checksum,classification,uploaded_by,created_at "
        "FROM documents WHERE policy_id=? ORDER BY created_at DESC", (policy_id,),
    ))


def get_document(connection: Any, principal: Principal, document_id: str) -> dict[str, Any]:
    document = connection.execute(
        "SELECT d.*,q.broker_id FROM documents d "
        "LEFT JOIN claims c ON c.id=d.claim_id LEFT JOIN policies pc ON pc.id=d.policy_id "
        "LEFT JOIN policies pp ON pp.id=c.policy_id LEFT JOIN proposals q "
        "ON q.id=COALESCE(pc.proposal_id,pp.proposal_id) WHERE d.id=?", (document_id,),
    ).fetchone()
    result = row_dict(document)
    if result is None or (principal.role == "broker" and result["broker_id"] != principal.subject):
        raise DomainError("Document was not found.", 404, "not_found")
    result.pop("broker_id", None)
    result["content_retained"] = False
    return result


def validate_document_name(value: str) -> str:
    """Keep metadata names bounded and reject path traversal or hidden control characters."""
    normalized = value.strip()
    if not normalized or len(normalized) > 120:
        raise DomainError("Document name must contain 1 to 120 characters.", 422, "validation_error")
    if any(character in normalized for character in ("/", "\\", "\x00")):
        raise DomainError("Document name cannot contain a path or control separator.", 422, "validation_error")
    if normalized in {".", ".."} or ".." in normalized:
        raise DomainError("Document name cannot contain traversal markers.", 422, "validation_error")
    return normalized
