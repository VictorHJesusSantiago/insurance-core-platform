"""Independent synthetic underwriting rules for one local product profile."""

from __future__ import annotations

from typing import Any

from .engine import evaluate_factor, evaluate_factor_bundle

PROFILE_ID = "UP-0125"
PROFILE_FAMILY = "marine-cargo"
PROFILE_RULE_VERSION = "synthetic-profile-bundle-2026.1"
PROFILE_NUMBER = 125

def rule_000(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_000', 'risk_score', payload, 35.85, 0.0141, 1, 100.0)
def rule_001(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_001', 'insured_value', payload, 25.23, 0.0181, 1, 1000000.0)
def rule_002(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_002', 'deductible', payload, 31.66, 0.0006, -1, 100000.0)
def rule_003(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_003', 'property_age', payload, 30.61, 0.0094, 1, 59.0)
def rule_004(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_004', 'roof_age', payload, 57.84, 0.0105, -1, 61.0)
def rule_005(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_005', 'electrical_age', payload, 20.38, 0.0057, -1, 196.0)
def rule_006(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_006', 'plumbing_age', payload, 69.54, 0.0143, -1, 65.0)
def rule_007(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_007', 'heating_age', payload, 45.28, 0.0118, -1, 173.0)
def rule_008(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_008', 'square_meters', payload, 69.2, 0.0119, -1, 131.0)
def rule_009(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_009', 'storeys', payload, 24.16, 0.0163, -1, 141.0)
def rule_010(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_010', 'distance_fire_station_km', payload, 78.0, 0.0157, -1, 28.0)
def rule_011(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_011', 'distance_hydrant_m', payload, 48.47, 0.0051, 1, 151.0)
def rule_012(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_012', 'distance_floodplain_km', payload, 65.87, 0.0183, 1, 12.0)
def rule_013(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_013', 'flood_depth_cm', payload, 5.21, 0.0035, 1, 59.0)
def rule_014(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_014', 'earthquake_zone', payload, 15.59, 0.0017, 1, 145.0)
def rule_015(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_015', 'wildfire_distance_km', payload, 6.17, 0.0031, 1, 179.0)
def rule_016(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_016', 'storm_exposure', payload, 65.66, 0.0055, -1, 6.0)
def rule_017(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_017', 'hail_frequency', payload, 47.19, 0.0084, 1, 48.0)
def rule_018(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_018', 'wind_speed_p95', payload, 29.2, 0.0163, -1, 45.0)
def rule_019(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_019', 'lightning_density', payload, 72.65, 0.0019, 1, 135.0)
def rule_020(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_020', 'drainage_capacity', payload, 36.08, 0.0072, -1, 79.0)
def rule_021(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_021', 'foundation_rating', payload, 19.03, 0.0149, 1, 152.0)
def rule_022(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_022', 'roof_material_score', payload, 27.52, 0.0043, -1, 75.0)
def rule_023(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_023', 'wall_material_score', payload, 51.25, 0.0046, 1, 174.0)
def rule_024(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_024', 'basement_flag', payload, 76.59, 0.0081, 1, 10.0)
def rule_025(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_025', 'fire_alarm_quality', payload, 22.04, 0.0071, -1, 121.0)
def rule_026(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_026', 'sprinkler_coverage_pct', payload, 17.74, 0.0034, -1, 85.0)
def rule_027(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_027', 'smoke_detector_count', payload, 42.12, 0.0111, -1, 55.0)
def rule_028(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_028', 'burglar_alarm_score', payload, 65.7, 0.0104, -1, 160.0)
def rule_029(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_029', 'deadbolt_count', payload, 11.64, 0.0072, -1, 22.0)
def rule_030(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_030', 'security_patrol_hours', payload, 32.97, 0.0084, 1, 44.0)
def rule_031(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_031', 'claims_history_5y', payload, 46.2, 0.0118, -1, 63.0)
def rule_032(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_032', 'water_losses_5y', payload, 69.33, 0.0017, 1, 3.0)
def rule_033(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_033', 'fire_losses_5y', payload, 79.64, 0.0099, -1, 49.0)
def rule_034(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_034', 'theft_losses_5y', payload, 63.54, 0.0023, -1, 190.0)
def rule_035(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_035', 'occupancy_hours_weekly', payload, 44.3, 0.0092, -1, 64.0)
def rule_036(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_036', 'vacancy_days_yearly', payload, 43.71, 0.004, 1, 153.0)
def rule_037(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_037', 'commercial_activity_index', payload, 23.06, 0.0109, -1, 11.0)
def rule_038(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_038', 'hazardous_material_kg', payload, 73.08, 0.0036, -1, 56.0)
def rule_039(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_039', 'cooking_equipment_count', payload, 2.56, 0.0163, -1, 42.0)
def rule_040(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_040', 'combustible_storage_m2', payload, 11.72, 0.002, -1, 37.0)
def rule_041(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_041', 'maintenance_delay_days', payload, 64.65, 0.0164, 1, 69.0)
def rule_042(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_042', 'inspection_age_days', payload, 2.45, 0.0153, 1, 44.0)
def rule_043(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_043', 'contractor_quality_score', payload, 18.09, 0.0045, 1, 188.0)
def rule_044(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_044', 'plumbing_leak_sensors', payload, 47.4, 0.0054, -1, 133.0)
def rule_045(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_045', 'remote_monitoring_score', payload, 56.72, 0.0148, -1, 178.0)
def rule_046(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_046', 'building_code_year', payload, 66.74, 0.0093, -1, 137.0)
def rule_047(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_047', 'renovation_year', payload, 69.74, 0.0064, -1, 113.0)
def rule_048(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_048', 'first_response_minutes', payload, 7.88, 0.017, -1, 14.0)
def rule_049(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_049', 'exposed_glass_m2', payload, 63.5, 0.0118, -1, 91.0)
def rule_050(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_050', 'pool_safety_score', payload, 69.68, 0.0159, -1, 85.0)
def rule_051(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_051', 'tree_canopy_pct', payload, 52.15, 0.0021, 1, 175.0)
def rule_052(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_052', 'roof_condition_score', payload, 57.93, 0.016, 1, 33.0)
def rule_053(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_053', 'electrical_panel_score', payload, 64.96, 0.0137, -1, 197.0)
def rule_054(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_054', 'heating_maintenance_days', payload, 50.73, 0.0166, 1, 183.0)
def rule_055(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_055', 'chimney_cleaning_days', payload, 60.26, 0.0152, -1, 153.0)
def rule_056(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_056', 'roof_drain_count', payload, 67.7, 0.0146, -1, 161.0)
def rule_057(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_057', 'flood_barrier_height_cm', payload, 3.3, 0.0108, -1, 103.0)
def rule_058(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_058', 'backup_power_hours', payload, 9.02, 0.0101, -1, 4.0)
def rule_059(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_059', 'generator_fuel_liters', payload, 42.06, 0.0125, -1, 103.0)
def rule_060(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_060', 'fire_extinguisher_count', payload, 58.4, 0.0152, -1, 85.0)
def rule_061(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_061', 'elevator_count', payload, 66.36, 0.0125, -1, 108.0)
def rule_062(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_062', 'occupancy_density', payload, 37.72, 0.007, -1, 173.0)
def rule_063(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_063', 'emergency_exit_count', payload, 58.1, 0.0062, -1, 84.0)
def rule_064(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_064', 'fire_door_count', payload, 57.03, 0.0112, 1, 29.0)
def rule_065(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_065', 'material_flammability_score', payload, 12.78, 0.0168, -1, 172.0)
def rule_066(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_066', 'basement_sump_capacity', payload, 69.44, 0.0137, -1, 178.0)
def rule_067(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_067', 'sewage_backflow_protection', payload, 24.33, 0.0054, 1, 167.0)
def rule_068(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_068', 'historical_preservation_flag', payload, 51.23, 0.0142, 1, 180.0)
def rule_069(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_069', 'coastal_distance_km', payload, 57.33, 0.0036, 1, 57.0)
def rule_070(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_070', 'subsidence_rate_mm_year', payload, 52.97, 0.0033, 1, 27.0)
def rule_071(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_071', 'snow_load_index', payload, 39.38, 0.0114, -1, 145.0)
def rule_072(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_072', 'ice_dam_history', payload, 63.67, 0.0016, 1, 39.0)
def rule_073(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_073', 'earthquake_retrofit_score', payload, 27.84, 0.0135, -1, 122.0)
def rule_074(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_074', 'seismic_magnitude_p95', payload, 48.43, 0.0147, 1, 39.0)
def rule_075(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_075', 'lightning_rod_score', payload, 38.73, 0.0086, 1, 172.0)
def rule_076(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_076', 'vegetation_clearance_m', payload, 23.63, 0.0107, 1, 71.0)
def rule_077(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_077', 'wildfire_weather_days', payload, 39.52, 0.0115, -1, 179.0)
def rule_078(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_078', 'water_supply_redundancy', payload, 57.94, 0.006, -1, 78.0)
def rule_079(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_079', 'water_pressure_kpa', payload, 27.65, 0.006, 1, 18.0)
def rule_080(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_080', 'fire_department_coverage', payload, 59.7, 0.0014, -1, 53.0)
def rule_081(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_081', 'central_station_distance_km', payload, 38.76, 0.0076, -1, 153.0)
def rule_082(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_082', 'sprinkler_test_age_days', payload, 39.96, 0.003, -1, 95.0)
def rule_083(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_083', 'alarm_test_age_days', payload, 39.35, 0.0177, 1, 96.0)
def rule_084(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_084', 'theft_deterrence_score', payload, 17.32, 0.0043, -1, 64.0)
def rule_085(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_085', 'public_access_hours', payload, 28.19, 0.0127, 1, 111.0)
def rule_086(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_086', 'point_of_sale_protection', payload, 26.44, 0.0069, -1, 147.0)
def rule_087(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_087', 'refrigeration_alarm_score', payload, 5.74, 0.0064, -1, 41.0)
def rule_088(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_088', 'supply_chain_concentration', payload, 6.37, 0.0159, 1, 78.0)
def rule_089(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_089', 'seasonal_revenue_share', payload, 74.79, 0.0096, 1, 64.0)
def rule_090(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_090', 'customer_density', payload, 74.43, 0.004, 1, 76.0)
def rule_091(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_091', 'cyber_controls_score', payload, 58.62, 0.0025, -1, 6.0)
def rule_092(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_092', 'data_records_count', payload, 8.79, 0.0074, 1, 183.0)
def rule_093(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_093', 'network_uptime_pct', payload, 9.73, 0.0161, 1, 83.0)
def rule_094(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_094', 'access_review_age_days', payload, 10.24, 0.0157, -1, 51.0)
def rule_095(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_095', 'backup_restore_test_age', payload, 75.73, 0.0059, 1, 138.0)
def rule_096(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_096', 'encryption_coverage_pct', payload, 56.97, 0.0091, 1, 126.0)
def rule_097(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_097', 'employee_turnover_rate', payload, 41.49, 0.0037, 1, 88.0)
def rule_098(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_098', 'fraud_loss_ratio', payload, 66.18, 0.0027, -1, 10.0)
def rule_099(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_099', 'complaint_rate', payload, 21.69, 0.0049, 1, 112.0)
def rule_100(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_100', 'claim_frequency_proxy', payload, 61.1, 0.0067, -1, 107.0)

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
