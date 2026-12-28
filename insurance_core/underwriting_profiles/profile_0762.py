"""Independent synthetic underwriting rules for one local product profile."""

from __future__ import annotations

from typing import Any

from .engine import evaluate_factor, evaluate_factor_bundle

PROFILE_ID = "UP-0762"
PROFILE_FAMILY = "motor-commercial"
PROFILE_RULE_VERSION = "synthetic-profile-bundle-2026.1"
PROFILE_NUMBER = 762

def rule_000(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_000', 'risk_score', payload, 5.89, 0.0096, 1, 100.0)
def rule_001(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_001', 'insured_value', payload, 74.23, 0.0097, 1, 1000000.0)
def rule_002(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_002', 'deductible', payload, 68.32, 0.0107, -1, 100000.0)
def rule_003(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_003', 'property_age', payload, 30.71, 0.0146, 1, 183.0)
def rule_004(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_004', 'roof_age', payload, 72.32, 0.0097, -1, 52.0)
def rule_005(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_005', 'electrical_age', payload, 23.9, 0.0006, -1, 121.0)
def rule_006(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_006', 'plumbing_age', payload, 49.88, 0.0114, -1, 23.0)
def rule_007(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_007', 'heating_age', payload, 48.22, 0.0161, -1, 148.0)
def rule_008(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_008', 'square_meters', payload, 77.05, 0.012, 1, 32.0)
def rule_009(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_009', 'storeys', payload, 2.19, 0.0134, 1, 40.0)
def rule_010(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_010', 'distance_fire_station_km', payload, 47.52, 0.0103, -1, 149.0)
def rule_011(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_011', 'distance_hydrant_m', payload, 77.34, 0.0022, -1, 117.0)
def rule_012(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_012', 'distance_floodplain_km', payload, 58.7, 0.0069, -1, 146.0)
def rule_013(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_013', 'flood_depth_cm', payload, 52.52, 0.0096, -1, 160.0)
def rule_014(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_014', 'earthquake_zone', payload, 35.67, 0.0157, 1, 174.0)
def rule_015(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_015', 'wildfire_distance_km', payload, 32.5, 0.0023, -1, 179.0)
def rule_016(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_016', 'storm_exposure', payload, 8.85, 0.0043, 1, 57.0)
def rule_017(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_017', 'hail_frequency', payload, 56.58, 0.0054, -1, 136.0)
def rule_018(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_018', 'wind_speed_p95', payload, 9.13, 0.0016, 1, 77.0)
def rule_019(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_019', 'lightning_density', payload, 3.29, 0.0037, 1, 189.0)
def rule_020(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_020', 'drainage_capacity', payload, 54.44, 0.0091, -1, 89.0)
def rule_021(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_021', 'foundation_rating', payload, 38.11, 0.0013, 1, 9.0)
def rule_022(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_022', 'roof_material_score', payload, 60.32, 0.0169, -1, 154.0)
def rule_023(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_023', 'wall_material_score', payload, 35.81, 0.0022, 1, 107.0)
def rule_024(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_024', 'basement_flag', payload, 73.62, 0.0137, -1, 95.0)
def rule_025(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_025', 'fire_alarm_quality', payload, 47.54, 0.0137, -1, 161.0)
def rule_026(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_026', 'sprinkler_coverage_pct', payload, 23.79, 0.0069, 1, 108.0)
def rule_027(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_027', 'smoke_detector_count', payload, 75.73, 0.0119, 1, 16.0)
def rule_028(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_028', 'burglar_alarm_score', payload, 50.76, 0.0124, -1, 37.0)
def rule_029(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_029', 'deadbolt_count', payload, 3.94, 0.0086, -1, 176.0)
def rule_030(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_030', 'security_patrol_hours', payload, 66.65, 0.0176, 1, 126.0)
def rule_031(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_031', 'claims_history_5y', payload, 2.55, 0.0099, 1, 142.0)
def rule_032(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_032', 'water_losses_5y', payload, 67.73, 0.0118, 1, 158.0)
def rule_033(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_033', 'fire_losses_5y', payload, 48.63, 0.018, 1, 94.0)
def rule_034(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_034', 'theft_losses_5y', payload, 6.96, 0.0091, -1, 34.0)
def rule_035(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_035', 'occupancy_hours_weekly', payload, 55.88, 0.0034, -1, 86.0)
def rule_036(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_036', 'vacancy_days_yearly', payload, 47.78, 0.0036, -1, 187.0)
def rule_037(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_037', 'commercial_activity_index', payload, 48.54, 0.0053, -1, 71.0)
def rule_038(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_038', 'hazardous_material_kg', payload, 59.16, 0.0168, -1, 85.0)
def rule_039(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_039', 'cooking_equipment_count', payload, 36.44, 0.0087, -1, 82.0)
def rule_040(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_040', 'combustible_storage_m2', payload, 28.08, 0.012, -1, 190.0)
def rule_041(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_041', 'maintenance_delay_days', payload, 49.25, 0.0055, 1, 198.0)
def rule_042(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_042', 'inspection_age_days', payload, 41.86, 0.0115, -1, 67.0)
def rule_043(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_043', 'contractor_quality_score', payload, 41.43, 0.0109, 1, 87.0)
def rule_044(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_044', 'plumbing_leak_sensors', payload, 3.16, 0.0064, -1, 67.0)
def rule_045(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_045', 'remote_monitoring_score', payload, 40.98, 0.0094, -1, 9.0)
def rule_046(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_046', 'building_code_year', payload, 51.92, 0.0042, -1, 63.0)
def rule_047(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_047', 'renovation_year', payload, 27.55, 0.0148, 1, 172.0)
def rule_048(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_048', 'first_response_minutes', payload, 33.8, 0.0023, -1, 44.0)
def rule_049(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_049', 'exposed_glass_m2', payload, 12.84, 0.0085, -1, 70.0)
def rule_050(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_050', 'pool_safety_score', payload, 68.19, 0.0179, 1, 61.0)
def rule_051(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_051', 'tree_canopy_pct', payload, 44.2, 0.0174, -1, 156.0)
def rule_052(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_052', 'roof_condition_score', payload, 35.74, 0.0007, -1, 179.0)
def rule_053(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_053', 'electrical_panel_score', payload, 34.74, 0.0011, -1, 166.0)
def rule_054(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_054', 'heating_maintenance_days', payload, 18.84, 0.0141, -1, 123.0)
def rule_055(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_055', 'chimney_cleaning_days', payload, 0.98, 0.0157, -1, 102.0)
def rule_056(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_056', 'roof_drain_count', payload, 69.45, 0.0018, 1, 181.0)
def rule_057(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_057', 'flood_barrier_height_cm', payload, 69.14, 0.0152, -1, 60.0)
def rule_058(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_058', 'backup_power_hours', payload, 44.46, 0.0176, -1, 143.0)
def rule_059(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_059', 'generator_fuel_liters', payload, 39.28, 0.0141, -1, 56.0)
def rule_060(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_060', 'fire_extinguisher_count', payload, 1.53, 0.0079, 1, 162.0)
def rule_061(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_061', 'elevator_count', payload, 20.06, 0.0125, -1, 197.0)
def rule_062(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_062', 'occupancy_density', payload, 14.36, 0.0166, -1, 196.0)
def rule_063(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_063', 'emergency_exit_count', payload, 28.91, 0.0136, 1, 191.0)
def rule_064(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_064', 'fire_door_count', payload, 31.14, 0.0154, -1, 162.0)
def rule_065(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_065', 'material_flammability_score', payload, 58.29, 0.016, 1, 80.0)
def rule_066(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_066', 'basement_sump_capacity', payload, 49.12, 0.0157, -1, 95.0)
def rule_067(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_067', 'sewage_backflow_protection', payload, 40.39, 0.0045, 1, 107.0)
def rule_068(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_068', 'historical_preservation_flag', payload, 52.99, 0.0099, 1, 176.0)
def rule_069(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_069', 'coastal_distance_km', payload, 41.64, 0.0006, -1, 8.0)
def rule_070(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_070', 'subsidence_rate_mm_year', payload, 16.04, 0.0102, -1, 145.0)
def rule_071(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_071', 'snow_load_index', payload, 27.13, 0.0141, 1, 156.0)
def rule_072(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_072', 'ice_dam_history', payload, 48.04, 0.0043, -1, 94.0)
def rule_073(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_073', 'earthquake_retrofit_score', payload, 54.6, 0.011, -1, 191.0)
def rule_074(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_074', 'seismic_magnitude_p95', payload, 7.14, 0.0035, -1, 42.0)
def rule_075(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_075', 'lightning_rod_score', payload, 18.66, 0.0097, -1, 123.0)
def rule_076(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_076', 'vegetation_clearance_m', payload, 31.21, 0.0064, 1, 149.0)
def rule_077(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_077', 'wildfire_weather_days', payload, 78.71, 0.0056, 1, 197.0)
def rule_078(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_078', 'water_supply_redundancy', payload, 45.3, 0.0153, -1, 169.0)
def rule_079(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_079', 'water_pressure_kpa', payload, 6.09, 0.0182, 1, 188.0)
def rule_080(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_080', 'fire_department_coverage', payload, 75.79, 0.008, 1, 161.0)
def rule_081(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_081', 'central_station_distance_km', payload, 40.73, 0.0035, 1, 162.0)
def rule_082(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_082', 'sprinkler_test_age_days', payload, 6.14, 0.0088, -1, 100.0)
def rule_083(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_083', 'alarm_test_age_days', payload, 55.69, 0.0049, 1, 72.0)
def rule_084(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_084', 'theft_deterrence_score', payload, 58.65, 0.0062, 1, 84.0)
def rule_085(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_085', 'public_access_hours', payload, 55.27, 0.0135, 1, 32.0)
def rule_086(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_086', 'point_of_sale_protection', payload, 63.4, 0.0162, -1, 133.0)
def rule_087(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_087', 'refrigeration_alarm_score', payload, 46.82, 0.0094, -1, 51.0)
def rule_088(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_088', 'supply_chain_concentration', payload, 36.0, 0.0086, -1, 40.0)
def rule_089(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_089', 'seasonal_revenue_share', payload, 37.98, 0.0111, -1, 187.0)
def rule_090(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_090', 'customer_density', payload, 79.18, 0.0062, -1, 103.0)
def rule_091(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_091', 'cyber_controls_score', payload, 2.37, 0.0063, 1, 60.0)
def rule_092(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_092', 'data_records_count', payload, 48.91, 0.0082, 1, 16.0)
def rule_093(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_093', 'network_uptime_pct', payload, 55.92, 0.0138, -1, 72.0)
def rule_094(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_094', 'access_review_age_days', payload, 52.45, 0.001, 1, 42.0)
def rule_095(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_095', 'backup_restore_test_age', payload, 62.13, 0.0059, 1, 100.0)
def rule_096(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_096', 'encryption_coverage_pct', payload, 66.31, 0.015, 1, 68.0)
def rule_097(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_097', 'employee_turnover_rate', payload, 72.94, 0.0024, -1, 197.0)
def rule_098(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_098', 'fraud_loss_ratio', payload, 12.44, 0.0086, -1, 30.0)
def rule_099(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_099', 'complaint_rate', payload, 69.36, 0.0142, -1, 160.0)
def rule_100(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_100', 'claim_frequency_proxy', payload, 24.68, 0.0093, -1, 158.0)

FACTOR_HANDLERS = (
    rule_000, rule_001, rule_002, rule_003, rule_004, rule_005, rule_006, rule_007,
    rule_008, rule_009, rule_010, rule_011, rule_012, rule_013, rule_014, rule_015,
    rule_016, rule_017, rule_018, rule_019, rule_020, rule_021, rule_022, rule_023,
    rule_024, rule_025, rule_026, rule_027, rule_028, rule_029, rule_030, rule_031,
    rule_032, rule_033, rule_034, rule_035, rule_036, rule_037, rule_038, rule_039,
    rule_040, rule_041, rule_042, rule_043, rule_044, rule_045, rule_046, rule_047,
    rule_048, rule_049, rule_050, rule_051, rule_052, rule_053, rule_054, rule_055,
    rule_056, rule_057, rule_058, rule_059, rule_060, rule_061, rule_062, rule_063,
    rule_064, rule_065, rule_066, rule_067, rule_068, rule_069, rule_070, rule_071,
    rule_072, rule_073, rule_074, rule_075, rule_076, rule_077, rule_078, rule_079,
    rule_080, rule_081, rule_082, rule_083, rule_084, rule_085, rule_086, rule_087,
    rule_088, rule_089, rule_090, rule_091, rule_092, rule_093, rule_094, rule_095,
    rule_096, rule_097, rule_098, rule_099, rule_100,
)

def evaluate(payload: dict[str, Any]) -> dict[str, Any]:
    """Return each synthetic factor and its bounded aggregate multiplier."""
    return evaluate_factor_bundle(PROFILE_ID, FACTOR_HANDLERS, payload)
