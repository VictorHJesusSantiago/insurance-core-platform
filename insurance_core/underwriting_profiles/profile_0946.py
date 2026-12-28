"""Independent synthetic underwriting rules for one local product profile."""

from __future__ import annotations

from typing import Any

from .engine import evaluate_factor, evaluate_factor_bundle

PROFILE_ID = "UP-0946"
PROFILE_FAMILY = "property-basic"
PROFILE_RULE_VERSION = "synthetic-profile-bundle-2026.1"
PROFILE_NUMBER = 946

def rule_000(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_000', 'risk_score', payload, 60.28, 0.0142, -1, 100.0)
def rule_001(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_001', 'insured_value', payload, 71.28, 0.011, -1, 1000000.0)
def rule_002(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_002', 'deductible', payload, 2.21, 0.004, 1, 100000.0)
def rule_003(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_003', 'property_age', payload, 14.07, 0.0096, 1, 65.0)
def rule_004(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_004', 'roof_age', payload, 12.48, 0.0087, -1, 126.0)
def rule_005(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_005', 'electrical_age', payload, 58.16, 0.0055, -1, 192.0)
def rule_006(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_006', 'plumbing_age', payload, 69.48, 0.0155, -1, 28.0)
def rule_007(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_007', 'heating_age', payload, 1.67, 0.0031, 1, 26.0)
def rule_008(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_008', 'square_meters', payload, 65.23, 0.013, 1, 49.0)
def rule_009(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_009', 'storeys', payload, 54.16, 0.0051, -1, 83.0)
def rule_010(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_010', 'distance_fire_station_km', payload, 53.46, 0.0068, -1, 185.0)
def rule_011(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_011', 'distance_hydrant_m', payload, 36.78, 0.0006, -1, 26.0)
def rule_012(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_012', 'distance_floodplain_km', payload, 56.36, 0.0143, -1, 57.0)
def rule_013(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_013', 'flood_depth_cm', payload, 70.22, 0.0149, -1, 62.0)
def rule_014(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_014', 'earthquake_zone', payload, 43.64, 0.018, -1, 94.0)
def rule_015(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_015', 'wildfire_distance_km', payload, 23.66, 0.0032, -1, 61.0)
def rule_016(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_016', 'storm_exposure', payload, 44.28, 0.0093, -1, 1.0)
def rule_017(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_017', 'hail_frequency', payload, 47.83, 0.0174, 1, 60.0)
def rule_018(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_018', 'wind_speed_p95', payload, 36.46, 0.0079, -1, 156.0)
def rule_019(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_019', 'lightning_density', payload, 63.91, 0.0148, 1, 107.0)
def rule_020(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_020', 'drainage_capacity', payload, 41.98, 0.0088, -1, 99.0)
def rule_021(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_021', 'foundation_rating', payload, 18.77, 0.0103, 1, 132.0)
def rule_022(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_022', 'roof_material_score', payload, 26.6, 0.0151, -1, 41.0)
def rule_023(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_023', 'wall_material_score', payload, 0.57, 0.0136, 1, 166.0)
def rule_024(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_024', 'basement_flag', payload, 61.05, 0.0038, 1, 68.0)
def rule_025(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_025', 'fire_alarm_quality', payload, 47.98, 0.0153, -1, 123.0)
def rule_026(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_026', 'sprinkler_coverage_pct', payload, 41.74, 0.0121, -1, 167.0)
def rule_027(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_027', 'smoke_detector_count', payload, 22.75, 0.016, 1, 121.0)
def rule_028(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_028', 'burglar_alarm_score', payload, 3.53, 0.0145, 1, 60.0)
def rule_029(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_029', 'deadbolt_count', payload, 54.79, 0.0058, 1, 108.0)
def rule_030(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_030', 'security_patrol_hours', payload, 72.08, 0.0139, -1, 93.0)
def rule_031(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_031', 'claims_history_5y', payload, 40.39, 0.018, 1, 85.0)
def rule_032(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_032', 'water_losses_5y', payload, 69.82, 0.0127, -1, 198.0)
def rule_033(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_033', 'fire_losses_5y', payload, 46.11, 0.0114, 1, 166.0)
def rule_034(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_034', 'theft_losses_5y', payload, 3.57, 0.0128, 1, 142.0)
def rule_035(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_035', 'occupancy_hours_weekly', payload, 0.07, 0.0085, 1, 36.0)
def rule_036(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_036', 'vacancy_days_yearly', payload, 29.71, 0.0064, 1, 191.0)
def rule_037(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_037', 'commercial_activity_index', payload, 18.55, 0.0112, 1, 17.0)
def rule_038(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_038', 'hazardous_material_kg', payload, 11.43, 0.0149, 1, 7.0)
def rule_039(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_039', 'cooking_equipment_count', payload, 5.58, 0.0062, -1, 118.0)
def rule_040(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_040', 'combustible_storage_m2', payload, 57.83, 0.0012, 1, 171.0)
def rule_041(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_041', 'maintenance_delay_days', payload, 16.92, 0.0029, -1, 196.0)
def rule_042(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_042', 'inspection_age_days', payload, 76.5, 0.0151, -1, 45.0)
def rule_043(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_043', 'contractor_quality_score', payload, 62.81, 0.0177, 1, 144.0)
def rule_044(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_044', 'plumbing_leak_sensors', payload, 0.66, 0.0104, -1, 181.0)
def rule_045(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_045', 'remote_monitoring_score', payload, 11.81, 0.0085, 1, 80.0)
def rule_046(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_046', 'building_code_year', payload, 53.63, 0.0147, 1, 123.0)
def rule_047(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_047', 'renovation_year', payload, 76.34, 0.0053, -1, 45.0)
def rule_048(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_048', 'first_response_minutes', payload, 11.5, 0.0125, -1, 46.0)
def rule_049(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_049', 'exposed_glass_m2', payload, 79.74, 0.0083, -1, 22.0)
def rule_050(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_050', 'pool_safety_score', payload, 62.43, 0.0021, 1, 148.0)
def rule_051(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_051', 'tree_canopy_pct', payload, 57.37, 0.0078, 1, 27.0)
def rule_052(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_052', 'roof_condition_score', payload, 54.46, 0.0052, -1, 193.0)
def rule_053(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_053', 'electrical_panel_score', payload, 63.66, 0.0166, -1, 14.0)
def rule_054(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_054', 'heating_maintenance_days', payload, 17.84, 0.0139, -1, 145.0)
def rule_055(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_055', 'chimney_cleaning_days', payload, 71.79, 0.0081, 1, 170.0)
def rule_056(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_056', 'roof_drain_count', payload, 6.2, 0.0053, -1, 19.0)
def rule_057(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_057', 'flood_barrier_height_cm', payload, 56.53, 0.0099, 1, 191.0)
def rule_058(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_058', 'backup_power_hours', payload, 79.16, 0.0127, -1, 57.0)
def rule_059(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_059', 'generator_fuel_liters', payload, 31.93, 0.0023, 1, 64.0)
def rule_060(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_060', 'fire_extinguisher_count', payload, 30.67, 0.0059, 1, 35.0)
def rule_061(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_061', 'elevator_count', payload, 24.13, 0.0069, 1, 114.0)
def rule_062(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_062', 'occupancy_density', payload, 71.38, 0.0064, -1, 191.0)
def rule_063(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_063', 'emergency_exit_count', payload, 8.63, 0.0039, 1, 179.0)
def rule_064(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_064', 'fire_door_count', payload, 78.91, 0.0065, 1, 57.0)
def rule_065(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_065', 'material_flammability_score', payload, 25.19, 0.0146, 1, 59.0)
def rule_066(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_066', 'basement_sump_capacity', payload, 5.35, 0.0099, 1, 148.0)
def rule_067(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_067', 'sewage_backflow_protection', payload, 52.01, 0.0086, 1, 188.0)
def rule_068(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_068', 'historical_preservation_flag', payload, 64.76, 0.0134, -1, 131.0)
def rule_069(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_069', 'coastal_distance_km', payload, 59.41, 0.0181, 1, 160.0)
def rule_070(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_070', 'subsidence_rate_mm_year', payload, 68.02, 0.0005, -1, 93.0)
def rule_071(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_071', 'snow_load_index', payload, 57.3, 0.0174, -1, 91.0)
def rule_072(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_072', 'ice_dam_history', payload, 33.84, 0.0144, -1, 180.0)
def rule_073(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_073', 'earthquake_retrofit_score', payload, 79.6, 0.0081, -1, 23.0)
def rule_074(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_074', 'seismic_magnitude_p95', payload, 40.63, 0.0009, 1, 197.0)
def rule_075(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_075', 'lightning_rod_score', payload, 31.27, 0.0165, 1, 20.0)
def rule_076(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_076', 'vegetation_clearance_m', payload, 0.36, 0.0142, -1, 189.0)
def rule_077(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_077', 'wildfire_weather_days', payload, 77.48, 0.0039, -1, 25.0)
def rule_078(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_078', 'water_supply_redundancy', payload, 55.98, 0.0041, -1, 146.0)
def rule_079(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_079', 'water_pressure_kpa', payload, 8.48, 0.0053, -1, 147.0)
def rule_080(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_080', 'fire_department_coverage', payload, 79.42, 0.0171, -1, 112.0)
def rule_081(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_081', 'central_station_distance_km', payload, 28.24, 0.0039, -1, 36.0)
def rule_082(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_082', 'sprinkler_test_age_days', payload, 32.15, 0.0012, 1, 64.0)
def rule_083(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_083', 'alarm_test_age_days', payload, 6.37, 0.0147, 1, 186.0)
def rule_084(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_084', 'theft_deterrence_score', payload, 63.64, 0.0161, -1, 83.0)
def rule_085(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_085', 'public_access_hours', payload, 71.82, 0.0093, -1, 185.0)
def rule_086(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_086', 'point_of_sale_protection', payload, 78.15, 0.0063, 1, 144.0)
def rule_087(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_087', 'refrigeration_alarm_score', payload, 62.32, 0.0011, -1, 78.0)
def rule_088(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_088', 'supply_chain_concentration', payload, 14.78, 0.009, -1, 168.0)
def rule_089(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_089', 'seasonal_revenue_share', payload, 25.28, 0.0047, -1, 145.0)
def rule_090(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_090', 'customer_density', payload, 3.03, 0.0136, 1, 143.0)
def rule_091(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_091', 'cyber_controls_score', payload, 61.52, 0.0047, -1, 12.0)
def rule_092(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_092', 'data_records_count', payload, 72.41, 0.0054, 1, 187.0)
def rule_093(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_093', 'network_uptime_pct', payload, 78.94, 0.005, -1, 11.0)
def rule_094(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_094', 'access_review_age_days', payload, 31.31, 0.0033, 1, 181.0)
def rule_095(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_095', 'backup_restore_test_age', payload, 38.08, 0.0138, -1, 149.0)
def rule_096(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_096', 'encryption_coverage_pct', payload, 54.71, 0.0183, 1, 60.0)
def rule_097(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_097', 'employee_turnover_rate', payload, 42.38, 0.004, -1, 143.0)
def rule_098(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_098', 'fraud_loss_ratio', payload, 27.48, 0.0016, -1, 200.0)
def rule_099(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_099', 'complaint_rate', payload, 57.34, 0.0107, -1, 180.0)
def rule_100(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_100', 'claim_frequency_proxy', payload, 66.88, 0.0128, -1, 14.0)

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
