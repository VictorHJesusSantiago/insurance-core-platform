"use strict";

const $ = (selector, root = document) => root.querySelector(selector);
const $$ = (selector, root = document) => [...root.querySelectorAll(selector)];
const accounts = {
  "operator-demo": "Operações", "underwriter-demo": "Subscritor", "broker-north-demo": "Corretor Norte",
  "broker-south-demo": "Corretor Sul", "adjuster-demo": "Regulador", "actuary-demo": "Atuário",
  "support-demo": "Atendimento"
};
let token = "operator-demo";
let activeView = "overview";
let cached = { products: [], proposals: [], policies: [], claims: [], invoices: [] };
let profileOffset = 0;
let nextProfileOffset = null;

function escapeHtml(value) {
  return String(value ?? "").replace(/[&<>"']/g, (character) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
  }[character]));
}

function money(value, currency = "USD") {
  const amount = Number(value || 0);
  return new Intl.NumberFormat("en-US", { style: "currency", currency, maximumFractionDigits: 2 }).format(amount);
}

function shortDate(value) {
  if (!value) return "—";
  const parsed = new Date(`${value.slice(0, 10)}T12:00:00`);
  return Number.isNaN(parsed.valueOf()) ? escapeHtml(value) : parsed.toLocaleDateString("pt-BR");
}

function showNotice(message, isError = false) {
  const notice = $("#notice");
  notice.textContent = message;
  notice.classList.toggle("error", isError);
  notice.hidden = false;
  window.clearTimeout(showNotice.timer);
  showNotice.timer = window.setTimeout(() => { notice.hidden = true; }, 7000);
}

async function request(path, options = {}) {
  const method = options.method || "GET";
  const headers = { Authorization: `Bearer ${token}`, Accept: "application/json" };
  const init = { method, headers, credentials: "same-origin" };
  if (options.body !== undefined) {
    headers["Content-Type"] = "application/json";
    headers["Idempotency-Key"] = `ui-${crypto.randomUUID ? crypto.randomUUID() : `${Date.now()}-${Math.random().toString(16).slice(2)}`}`;
    init.body = JSON.stringify(options.body);
  }
  const response = await fetch(path, init);
  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    const error = new Error(data.message || `A operação retornou HTTP ${response.status}.`);
    error.status = response.status;
    error.code = data.error;
    throw error;
  }
  return data;
}

function formObject(form) {
  const payload = Object.fromEntries(new FormData(form).entries());
  for (const key of ["insured_value", "deductible", "risk_score", "reported_amount"]) {
    if (payload[key] !== undefined) payload[key] = Number(payload[key]);
  }
  return payload;
}

function setView(view) {
  activeView = view;
  for (const section of $$(".view-panel")) section.hidden = section.id !== `view-${view}`;
  for (const button of $$(".nav-item")) button.classList.toggle("active", button.dataset.view === view);
  let copy = {
    overview: ["PAINEL DE CONTROLE", "Visão geral", "Acompanhe a carteira sintética e continue o fluxo de demonstração."],
    quotes: ["ORIGINAÇÃO", "Propostas e cotações", "Receba riscos, explique o prêmio e encaminhe decisões à subscrição."],
    policies: ["ADMINISTRAÇÃO", "Apólices e cobrança", "Gerencie vigência, endossos, renovações, cancelamentos e parcelas simuladas."],
    claims: ["REGULAÇÃO", "Sinistros", "Da abertura ao parecer humano, pagamento simulado e encerramento."],
    operations: ["CENTRO DE CONTROLE", "Tarefas e controles", "Acompanhe trabalho de reguladores, documentos, sinais e resseguro."],
    service: ["RELACIONAMENTO", "Atendimento", "Registre solicitações dos segurados e acompanhe sua resolução."],
    reports: ["INTELIGÊNCIA", "Relatórios de carteira", "Consulte métricas sintéticas com definições e limites explícitos."]
  }[view];
  if (view === "profiles") copy = ["REGRAS SINTÃ‰TICAS", "Perfis de subscriÃ§Ã£o", "Explore bundles locais, compare fatores e registre a versÃ£o aplicada."];
  $("#eyebrow").textContent = copy[0];
  $("#page-title").textContent = copy[1];
  $("#page-subtitle").textContent = copy[2];
  loadView().catch((error) => showNotice(error.message, true));
}

async function loadView() {
  if (activeView === "overview") await loadOverview();
  if (activeView === "quotes") await loadQuotes();
  if (activeView === "profiles") await loadProfiles();
  if (activeView === "policies") await loadPolicies();
  if (activeView === "claims") await loadClaims();
  if (activeView === "operations") await loadOperations();
  if (activeView === "service") await loadService();
  if (activeView === "reports") await loadReports();
}

async function loadOverview() {
  const data = await request("/api/overview");
  const policies = data.policies_by_state.reduce((total, row) => total + Number(row.count), 0);
  const claims = data.claims_by_state.reduce((total, row) => total + Number(row.count), 0);
  const premium = data.policies_by_state.reduce((total, row) => total + Number(row.written_premium || 0), 0);
  $("#overview-metrics").innerHTML = [
    metric("Propostas", data.proposals, "Entradas registradas", "◇"),
    metric("Apólices", policies, "Estados em carteira", "▣"),
    metric("Prêmio emitido", money(premium), "Valores sintéticos", "$"),
    metric("Sinistros", claims, "Todos os estados", "⌁")
  ].join("");
  $("#policy-state-table").innerHTML = table(["Estado da apólice", "Quantidade", "Prêmio sintético"],
    data.policies_by_state.map((row) => [status(row.state), row.count, money(row.written_premium)]));
}

async function loadQuotes() {
  const [products, brokers, proposalsList] = await Promise.all([
    request("/api/products"), request("/api/brokers"), request("/api/proposals")
  ]);
  cached.products = products;
  cached.proposals = proposalsList;
  fillSelect("#product-choice", products.map((item) => [item.id, `${item.name} · ${item.currency}`]));
  fillSelect("#broker-choice", [["", "Direto"], ...brokers.map((item) => [item.id, item.name])]);
  if (token.startsWith("broker-")) $("#broker-choice").value = token.replace("-demo", "");
  $("#proposal-count").textContent = String(proposalsList.length);
  $("#proposal-list").innerHTML = proposalsList.map(proposalCard).join("") || empty("Nenhuma proposta disponível para este perfil.");
}

async function loadProfiles(append = false) {
  const family = $("#profile-family").value;
  const params = new URLSearchParams({ limit: "100", offset: String(profileOffset) });
  if (family) params.set("family", family);
  const page = await request(`/api/rules/profiles?${params.toString()}`);
  const existing = append
    ? Array.from($("#profile-choice").options).map((option) => [option.value, option.textContent])
    : [];
  const newOptions = page.profiles.map((item) => [item.profile_id,
    `${item.profile_id} · ${item.display_name}`]);
  fillSelect("#profile-choice", [...existing, ...newOptions]);
  profileOffset = page.offset;
  nextProfileOffset = page.next_offset;
  $("#profile-count").textContent = `${Math.min(page.offset + page.profiles.length, page.total)} / ${page.total}`;
  $("#profiles-next").disabled = nextProfileOffset === null;
  if (!append && page.profiles.length) $("#profile-choice").value = page.profiles[0].profile_id;
}

async function evaluateSelectedProfile(form) {
  const profileId = $("#profile-choice").value;
  if (!profileId) throw new Error("Selecione um perfil de subscriÃ§Ã£o.");
  const result = await mutate(`/api/rules/profiles/${encodeURIComponent(profileId)}/evaluate`, formObject(form));
  const referred = result.factors.filter((factor) => factor.outcome === "REFER").length;
  $("#profile-summary").innerHTML = [
    metric("Perfil", result.profile_id, result.family, "R"),
    metric("Multiplicador", result.rating_multiplier.toFixed(4), "Agregado geomÃ©trico sintÃ©tico", "x"),
    metric("DimensÃµes", result.factor_count, "Fatores avaliados", "101"),
    metric("Encaminhamento", referred ? "REVISÃƒO" : "PADRÃƒO", `${referred} fatores de revisÃ£o`, "!")
  ].join("");
  $("#profile-rule-version").textContent = result.rule_version;
  const rows = result.factors.slice(0, 25).map((factor) => [
    escapeHtml(factor.code), escapeHtml(factor.field), escapeHtml(factor.observed_value),
    escapeHtml(factor.pivot), escapeHtml(factor.multiplier), escapeHtml(factor.outcome)
  ]);
  $("#profile-result").innerHTML = table(
    ["Regra", "Campo", "Observado", "ReferÃªncia", "Multiplicador", "Sinal"], rows
  );
  showNotice(`Perfil ${result.profile_id} avaliado. ${result.factor_count} fatores; regras ${result.rule_version}.`);
}

function proposalCard(item) {
  const quoteLine = item.quote_id
    ? `<span class="status-pill ${statusClass(item.quote_decision)}">Cotação ${escapeHtml(item.quote_decision)}</span> ${money(item.quote_premium)}`
    : "Sem cotação";
  let actions = "";
  if (item.state === "DRAFT") actions += actionButton("quote", item.id, "Gerar cotação", "button-primary");
  if (item.quote_id && item.quote_decision === "REFERRED" && ["operator-demo", "underwriter-demo"].includes(token)) {
    actions += actionButton("manual-approve", item.quote_id, "Aprovar revisão", "button-secondary");
    actions += actionButton("manual-decline", item.quote_id, "Recusar", "button-secondary");
  }
  if (item.quote_id && item.quote_decision === "APPROVED") actions += actionButton("issue", item.quote_id, "Emitir apólice", "button-primary");
  return record(`<strong>${escapeHtml(item.customer_name)}</strong> · ${escapeHtml(item.product_name)}`,
    `${status(item.state)} · Valor segurado ${money(item.insured_value)} · Vigência ${shortDate(item.start_date)} a ${shortDate(item.end_date)}<br>${quoteLine}`,
    actions);
}

async function loadPolicies() {
  const [policiesList, invoices, billingReport] = await Promise.all([
    request("/api/policies"), request("/api/billing/invoices"), request("/api/reports/billing")
  ]);
  cached.policies = policiesList;
  cached.invoices = invoices;
  $("#billing-metrics").innerHTML = [
    metric("Parcelas em aberto", billingReport.open_installments, "Cobranças simuladas", "◷"),
    metric("Saldo em aberto", money(billingReport.open_amount), "Sem transferência de fundos", "$"),
    metric("Adaptador", "Local", "Somente simulador", "◇")
  ].join("");
  $("#policy-list").innerHTML = policiesList.map(policyCard).join("") || empty("Nenhuma apólice disponível.");
  $("#invoice-list").innerHTML = invoices.flatMap((invoice) => invoice.installments.map((installment) => {
    const actions = installment.state === "OPEN" && token === "operator-demo" ? actionButton("pay-installment", installment.id, "Simular pagamento", "button-secondary") : "";
    return record(`${escapeHtml(invoice.policy_number)} · Parcela ${installment.sequence}/${invoice.installments.length}`,
      `${shortDate(installment.due_date)} · ${money(installment.amount)} · ${status(installment.state)}<br>Fatura ${escapeHtml(invoice.id)}`, actions);
  })).join("") || empty("Não há parcelas no perfil atual.");
}

function policyCard(item) {
  let actions = "";
  if (item.state === "ACTIVE" && ["operator-demo", "underwriter-demo"].includes(token)) {
    actions += actionButton("endorse", item.id, "Endossar", "button-secondary");
    actions += actionButton("renew", item.id, "Iniciar renovação", "button-secondary");
    actions += actionButton("cancel", item.id, "Cancelar", "button-secondary");
  }
  return record(`${escapeHtml(item.policy_number)} · ${escapeHtml(item.customer_name)}`,
    `${escapeHtml(item.product_name)} · ${status(item.state)} · ${money(item.premium)} · ${shortDate(item.start_date)} a ${shortDate(item.end_date)}<br>Regras: ${escapeHtml(item.rule_version)}`,
    actions);
}

async function loadClaims() {
  const [claimsList, policiesList] = await Promise.all([request("/api/claims"), request("/api/policies")]);
  cached.claims = claimsList;
  cached.policies = policiesList;
  const eligible = policiesList.filter((item) => ["ACTIVE", "EXPIRED"].includes(item.state));
  fillSelect("#claim-policy-choice", eligible.map((item) => [item.id, `${item.policy_number} · ${item.customer_name}`]));
  fillSelect("#document-claim-choice", claimsList.map((item) => [item.id, `${item.claim_number} · ${item.state}`]));
  const lossInput = $("#loss-date");
  if (!lossInput.value) lossInput.value = new Date(Date.now() - 2 * 86400000).toISOString().slice(0, 10);
  $("#claim-count").textContent = String(claimsList.length);
  $("#claim-list").innerHTML = claimsList.map(claimCard).join("") || empty("Nenhum sinistro no perfil atual. Use uma apólice ativa para abrir um aviso.");
}

function claimCard(item) {
  let actions = "";
  if (item.state === "REPORTED" && ["operator-demo", "adjuster-demo"].includes(token)) actions += actionButton("analyze-claim", item.id, "Analisar", "button-primary");
  if (item.state === "UNDER_REVIEW" && ["operator-demo", "adjuster-demo"].includes(token)) {
    actions += actionButton("approve-claim", item.id, "Aprovar", "button-secondary");
    actions += actionButton("request-info", item.id, "Pedir informação", "button-secondary");
    actions += actionButton("deny-claim", item.id, "Negar", "button-secondary");
  }
  if (item.state === "APPROVED" && ["operator-demo", "adjuster-demo"].includes(token)) actions += actionButton("pay-claim", item.id, "Simular pagamento", "button-primary");
  if (["PAYMENT_SIMULATED", "DENIED"].includes(item.state) && ["operator-demo", "adjuster-demo"].includes(token)) actions += actionButton("close-claim", item.id, "Encerrar", "button-secondary");
  return record(`${escapeHtml(item.claim_number)} · ${escapeHtml(item.customer_name)}`,
    `${status(item.state)} · Apólice ${escapeHtml(item.policy_number)} · Evento ${shortDate(item.loss_date)} · Informado ${money(item.reported_amount)}${item.approved_amount ? ` · Aprovado ${money(item.approved_amount)}` : ""}`,
    actions, item.id);
}

async function loadOperations() {
  const [tasks, treaties, fraud] = await Promise.all([
    request("/api/adjuster-tasks"), request("/api/reinsurance"), request("/api/fraud-signals")
  ]);
  $("#task-list").innerHTML = tasks.map((item) => record(`${escapeHtml(item.title)} · ${escapeHtml(item.claim_number)}`,
    `${status(item.state)} · Prazo ${shortDate(item.due_date)} · ${escapeHtml(item.assigned_to || "Sem responsável")}`,
    item.state === "OPEN" ? actionButton("assign-task", item.id, "Assumir e iniciar", "button-secondary") : "")).join("") || empty("Fila sem tarefas.");
  $("#treaty-list").innerHTML = treaties.map((item) => record(escapeHtml(item.name),
    `${escapeHtml(item.treaty_type)} · participação ${Number(item.share * 100).toFixed(0)}% · ${item.allocations.length} alocações`,
    "")).join("") || empty("Nenhum tratado configurado.");
  $("#fraud-list").innerHTML = fraud.map((item) => record(`${escapeHtml(item.signal_code)} · ${escapeHtml(item.claim_number)}`,
    `${escapeHtml(item.severity)} · ${escapeHtml(item.explanation)} · indicador ${item.score}/100 · não decisório`, "")).join("") || empty("Nenhum sinal foi levantado.");
  const choices = cached.claims.length ? cached.claims : await request("/api/claims");
  fillSelect("#document-claim-choice", choices.map((item) => [item.id, `${item.claim_number} · ${item.state}`]));
}

async function loadService() {
  const [policiesList, cases] = await Promise.all([request("/api/policies"), request("/api/service-cases")]);
  cached.policies = policiesList;
  fillSelect("#service-policy-choice", policiesList.map((item) => [item.id, `${item.policy_number} · ${item.customer_name}`]));
  $("#service-list").innerHTML = cases.map((item) => record(`${escapeHtml(item.subject)} · ${escapeHtml(item.customer_name)}`,
    `${status(item.status)} · ${escapeHtml(item.category)} · ${escapeHtml(item.priority)} · Responsável ${escapeHtml(item.owner || "—")}`,
    item.status === "OPEN" ? actionButton("resolve-case", item.id, "Resolver", "button-secondary") : "")).join("") || empty("Nenhum atendimento registrado.");
}

async function loadReports() {
  const data = await request("/api/reports/actuarial");
  const policies = data.products.reduce((sum, item) => sum + Number(item.policy_count), 0);
  const reserves = data.products.reduce((sum, item) => sum + Number(item.open_reserve), 0);
  $("#report-metrics").innerHTML = [
    metric("Exposição", policies, "Apólices agregadas", "▣"),
    metric("Reservas abertas", money(reserves), "Movimentações registradas", "$"),
    metric("Data de referência", shortDate(data.as_of), "Carteira sintética", "◷")
  ].join("");
  $("#as-of").textContent = `Data-base ${shortDate(data.as_of)}`;
  $("#actuarial-table").innerHTML = table(
    ["Produto", "Apólices", "Prêmio proxy", "Perdas comunicadas", "Sinistros", "Sinistralidade proxy", "Reserva"],
    data.products.map((row) => [escapeHtml(row.product_name), row.policy_count, money(row.earned_proxy),
      money(row.reported_loss), row.claim_count, row.loss_ratio_proxy === null ? "—" : `${(row.loss_ratio_proxy * 100).toFixed(1)}%`, money(row.open_reserve)])
  );
}

function fillSelect(selector, options) {
  const select = $(selector);
  if (!select) return;
  const previous = select.value;
  select.innerHTML = options.map(([value, label]) => `<option value="${escapeHtml(value)}">${escapeHtml(label)}</option>`).join("");
  if (options.some(([value]) => value === previous)) select.value = previous;
}

function status(value) {
  return `<span class="status-pill ${statusClass(value)}">${escapeHtml(value)}</span>`;
}

function statusClass(value) {
  return String(value || "").toLowerCase().replace(/[^a-z_]/g, "");
}

function metric(label, value, foot, icon) {
  return `<article class="metric-card"><span class="metric-label">${escapeHtml(label)}</span><strong class="metric-value">${escapeHtml(value)}</strong><span class="metric-foot">${escapeHtml(foot)} · ${escapeHtml(icon)}</span></article>`;
}

function record(title, meta, actions = "", detailsId = "") {
  const extra = detailsId ? `<div class="record-extra" id="extra-${escapeHtml(detailsId)}"></div>` : "";
  return `<article class="record-card"><div class="record-main"><p class="record-title">${title}</p><p class="record-meta">${meta}</p>${extra}</div><div class="record-actions">${actions}</div></article>`;
}

function actionButton(action, id, label, style) {
  return `<button class="button ${style}" data-action="${escapeHtml(action)}" data-id="${escapeHtml(id)}">${escapeHtml(label)}</button>`;
}

function empty(message) {
  return `<div class="empty-state">${escapeHtml(message)}</div>`;
}

function table(headers, rows) {
  return `<table class="data-table"><thead><tr>${headers.map((cell) => `<th>${escapeHtml(cell)}</th>`).join("")}</tr></thead><tbody>${rows.length ? rows.map((row) => `<tr>${row.map((cell) => `<td>${cell}</td>`).join("")}</tr>`).join("") : `<tr><td colspan="${headers.length}">Sem dados sintéticos disponíveis.</td></tr>`}</tbody></table>`;
}

async function mutate(path, body = {}, method = "POST") {
  const result = await request(path, { method, body });
  await loadView();
  return result;
}

function setDefaultDates() {
  const tomorrow = new Date(Date.now() + 86400000);
  const nextYear = new Date(tomorrow.getTime() + 364 * 86400000);
  $("#proposal-start").value = tomorrow.toISOString().slice(0, 10);
  $("#proposal-end").value = nextYear.toISOString().slice(0, 10);
  $("#loss-date").value = new Date(Date.now() - 2 * 86400000).toISOString().slice(0, 10);
}

function formDataValid(form) {
  if (!form.reportValidity()) return false;
  return true;
}

function installHandlers() {
  $("#main-nav").addEventListener("click", (event) => {
    const button = event.target.closest("[data-view]");
    if (button) setView(button.dataset.view);
  });
  document.addEventListener("click", (event) => {
    const jump = event.target.closest("[data-jump]");
    if (jump) setView(jump.dataset.jump);
    const button = event.target.closest("[data-action]");
    if (button) runAction(button.dataset.action, button.dataset.id, button).catch((error) => showNotice(error.message, true));
  });
  $("#account-select").addEventListener("change", (event) => {
    token = event.target.value;
    showNotice(`Perfil alterado para ${accounts[token]}. As permissões da API passam a refletir esse papel.`);
    loadView().catch((error) => showNotice(error.message, true));
  });
  $("#refresh-button").addEventListener("click", () => loadView().catch((error) => showNotice(error.message, true)));
  $("#profile-family").addEventListener("change", () => {
    profileOffset = 0;
    loadProfiles().catch((error) => showNotice(error.message, true));
  });
  $("#profiles-next").addEventListener("click", () => {
    if (nextProfileOffset === null) return;
    profileOffset = nextProfileOffset;
    loadProfiles(true).catch((error) => showNotice(error.message, true));
  });
  $("#profile-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    if (!formDataValid(event.currentTarget)) return;
    try {
      await evaluateSelectedProfile(event.currentTarget);
    } catch (error) { showNotice(error.message, true); }
  });
  $("#proposal-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    if (!formDataValid(event.currentTarget)) return;
    try {
      const proposal = await mutate("/api/proposals", formObject(event.currentTarget));
      showNotice(`Proposta ${proposal.id} registrada em estado ${proposal.state}.`);
      event.currentTarget.reset();
    } catch (error) { showNotice(error.message, true); }
  });
  $("#claim-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    if (!formDataValid(event.currentTarget)) return;
    try {
      const claim = await mutate("/api/claims", formObject(event.currentTarget));
      showNotice(`Aviso ${claim.claim_number} registrado; uma tarefa de regulador foi criada.`);
    } catch (error) { showNotice(error.message, true); }
  });
  $("#document-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    const content = $("#document-content").value;
    try {
      const documentRecord = await mutate("/api/documents", {
        claim_id: $("#document-claim-choice").value, name: $("#document-name").value,
        media_type: "text/plain", byte_size: new TextEncoder().encode(content).length, content
      });
      showNotice(`Metadados registrados: ${documentRecord.id}. Conteúdo armazenado: não.`);
    } catch (error) { showNotice(error.message, true); }
  });
  $("#service-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    if (!formDataValid(event.currentTarget)) return;
    try {
      const policy = await request(`/api/policies/${encodeURIComponent($("#service-policy-choice").value)}`);
      const payload = formObject(event.currentTarget);
      payload.policy_id = policy.id;
      payload.customer_id = policy.customer_id;
      const recordCreated = await mutate("/api/service-cases", payload);
      showNotice(`Atendimento ${recordCreated.id} aberto.`);
    } catch (error) { showNotice(error.message, true); }
  });
}

async function runAction(action, id, button) {
  button.disabled = true;
  try {
    if (action === "quote") {
      const quote = await mutate(`/api/proposals/${encodeURIComponent(id)}/quote`);
      const factors = quote.factors.premium.factors.map((factor) => `${factor.label}: ${factor.input} × ${factor.multiplier}`).join("; ");
      showNotice(`Cotação ${quote.id}: ${money(quote.premium)} · ${quote.decision} · ${quote.rule_version}. ${factors}`);
    } else if (action === "manual-approve" || action === "manual-decline") {
      const decision = action === "manual-approve" ? "APPROVED" : "DECLINED";
      const result = await mutate(`/api/quotes/${encodeURIComponent(id)}/decision`, {
        decision, rationale: decision === "APPROVED" ? "Revisão humana de demonstração concluída." : "Elegibilidade demo não confirmada após revisão humana."
      });
      showNotice(`Decisão humana ${result.decision}; ${result.rule_version}.`);
    } else if (action === "issue") {
      const result = await mutate(`/api/quotes/${encodeURIComponent(id)}/issue`);
      showNotice(`Apólice ${result.policy.policy_number} emitida no simulador. Fatura e alocação de resseguro criadas.`);
      setView("policies");
    } else if (action === "pay-installment") {
      const result = await mutate(`/api/installments/${encodeURIComponent(id)}/pay`);
      showNotice(`Pagamento de ${money(result.amount)} marcado ${result.payment_status.toLowerCase()}; referência ${result.reference}.`);
    } else if (action === "endorse") {
      const result = await mutate(`/api/policies/${encodeURIComponent(id)}/endorse`, {
        description: "Endosso de demonstração", reason: "Registro operacional sintético", premium_delta: 0
      });
      showNotice(`Endosso registrado. Novo prêmio ${money(result.revised_premium)}.`);
    } else if (action === "renew") {
      const result = await mutate(`/api/policies/${encodeURIComponent(id)}/renew`);
      showNotice(`Proposta de renovação ${result.proposal_id} criada. Gere uma nova cotação na fila.`);
      setView("quotes");
    } else if (action === "cancel") {
      const result = await mutate(`/api/policies/${encodeURIComponent(id)}/cancel`, {
        reason: "Cancelamento sintético solicitado na console", effective_date: new Date().toISOString().slice(0, 10)
      });
      showNotice(`Apólice cancelada no simulador. Reembolso: ${result.simulated_refund ? money(result.simulated_refund.amount) + " (simulado)" : "não aplicável"}.`);
    } else if (action === "analyze-claim") {
      const result = await mutate(`/api/claims/${encodeURIComponent(id)}/analyze`, { notes: "Revisão inicial pela console local." });
      const codes = result.analysis.factors.map((item) => item.code).join(", ");
      showNotice(`Análise ${result.analysis.rule_version}; fatores: ${codes}. A decisão continua humana.`);
    } else if (action === "approve-claim") {
      const claim = await request(`/api/claims/${encodeURIComponent(id)}`);
      const approved = Math.min(Number(claim.reported_amount), 4000);
      const result = await mutate(`/api/claims/${encodeURIComponent(id)}/decision`, {
        decision: "APPROVED", approved_amount: approved, rationale: "Elegibilidade confirmada na revisão humana demonstrativa."
      });
      showNotice(`Sinistro aprovado por ${money(result.approved_amount)} após decisão humana.`);
    } else if (action === "request-info") {
      await mutate(`/api/claims/${encodeURIComponent(id)}/decision`, {
        decision: "NEEDS_INFORMATION", rationale: "Documento adicional necessário para concluir a análise."
      });
      showNotice("Sinistro encaminhado para complementação de informações.");
    } else if (action === "deny-claim") {
      await mutate(`/api/claims/${encodeURIComponent(id)}/decision`, {
        decision: "DENIED", rationale: "Critério da cobertura não confirmado após avaliação humana."
      });
      showNotice("Decisão humana de negativa registrada com motivo.");
    } else if (action === "pay-claim") {
      const result = await mutate(`/api/claims/${encodeURIComponent(id)}/simulate-payment`);
      showNotice(`Pagamento de sinistro ${money(result.amount)} registrado como simulado; referência ${result.reference}.`);
    } else if (action === "close-claim") {
      const result = await mutate(`/api/claims/${encodeURIComponent(id)}/close`, { closure_note: "Conferência final concluída no fluxo de demonstração." });
      showNotice(`Sinistro ${result.claim_number} encerrado.`);
    } else if (action === "assign-task") {
      await mutate(`/api/adjuster-tasks/${encodeURIComponent(id)}`, {
        state: "IN_PROGRESS", assigned_to: "adjuster-demo", notes: "Assumida pela fila de demonstração."
      }, "PATCH");
      showNotice("Tarefa atribuída ao regulador de demonstração.");
    } else if (action === "resolve-case") {
      await mutate(`/api/service-cases/${encodeURIComponent(id)}`, { status: "RESOLVED" }, "PATCH");
      showNotice("Atendimento marcado como resolvido.");
    }
  } finally {
    button.disabled = false;
  }
}

function boot() {
  $("#app-version").textContent = "v0.1.0";
  installHandlers();
  setDefaultDates();
  setView("overview");
}

boot();
