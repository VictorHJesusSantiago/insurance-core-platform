"""Independent synthetic underwriting rules for one local product profile."""

from __future__ import annotations

from typing import Any

from .engine import evaluate_factor, evaluate_factor_bundle

PROFILE_ID = "UP-0814"
PROFILE_FAMILY = "property-rural"
PROFILE_RULE_VERSION = "synthetic-profile-bundle-2026.1"
PROFILE_NUMBER = 814

def rule_000(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_000', 'risk_score', payload, 48.17, 0.0055, 1, 100.0)
def rule_001(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_001', 'insured_value', payload, 62.58, 0.0075, -1, 1000000.0)
def rule_002(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_002', 'deductible', payload, 61.43, 0.0167, 1, 100000.0)
def rule_003(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_003', 'property_age', payload, 67.32, 0.0076, -1, 24.0)
def rule_004(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_004', 'roof_age', payload, 55.42, 0.0077, -1, 72.0)
def rule_005(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_005', 'electrical_age', payload, 9.4, 0.0084, -1, 27.0)
def rule_006(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_006', 'plumbing_age', payload, 15.31, 0.0069, 1, 97.0)
def rule_007(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_007', 'heating_age', payload, 27.76, 0.0039, -1, 180.0)
def rule_008(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_008', 'square_meters', payload, 55.96, 0.0158, -1, 13.0)
def rule_009(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_009', 'storeys', payload, 65.22, 0.0046, -1, 193.0)
def rule_010(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_010', 'distance_fire_station_km', payload, 23.9, 0.0069, -1, 179.0)
def rule_011(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_011', 'distance_hydrant_m', payload, 34.36, 0.0178, -1, 99.0)
def rule_012(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_012', 'distance_floodplain_km', payload, 25.27, 0.0034, 1, 61.0)
def rule_013(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_013', 'flood_depth_cm', payload, 53.74, 0.0085, -1, 16.0)
def rule_014(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_014', 'earthquake_zone', payload, 40.28, 0.0019, -1, 108.0)
def rule_015(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_015', 'wildfire_distance_km', payload, 0.09, 0.0087, 1, 149.0)
def rule_016(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_016', 'storm_exposure', payload, 71.52, 0.0026, -1, 110.0)
def rule_017(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_017', 'hail_frequency', payload, 68.74, 0.0051, -1, 176.0)
def rule_018(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_018', 'wind_speed_p95', payload, 63.74, 0.0104, -1, 118.0)
def rule_019(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_019', 'lightning_density', payload, 39.21, 0.0145, 1, 128.0)
def rule_020(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_020', 'drainage_capacity', payload, 16.31, 0.0172, 1, 55.0)
def rule_021(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_021', 'foundation_rating', payload, 18.88, 0.0152, -1, 105.0)
def rule_022(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_022', 'roof_material_score', payload, 60.69, 0.0093, 1, 148.0)
def rule_023(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_023', 'wall_material_score', payload, 27.14, 0.0109, -1, 84.0)
def rule_024(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_024', 'basement_flag', payload, 27.35, 0.017, 1, 181.0)
def rule_025(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_025', 'fire_alarm_quality', payload, 18.16, 0.008, -1, 110.0)
def rule_026(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_026', 'sprinkler_coverage_pct', payload, 24.83, 0.0123, 1, 118.0)
def rule_027(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_027', 'smoke_detector_count', payload, 0.55, 0.008, 1, 200.0)
def rule_028(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_028', 'burglar_alarm_score', payload, 1.93, 0.004, 1, 189.0)
def rule_029(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_029', 'deadbolt_count', payload, 77.52, 0.007, -1, 192.0)
def rule_030(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_030', 'security_patrol_hours', payload, 62.7, 0.0075, -1, 140.0)
def rule_031(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_031', 'claims_history_5y', payload, 33.13, 0.0026, 1, 69.0)
def rule_032(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_032', 'water_losses_5y', payload, 4.84, 0.0128, -1, 24.0)
def rule_033(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_033', 'fire_losses_5y', payload, 19.35, 0.0046, 1, 1.0)
def rule_034(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_034', 'theft_losses_5y', payload, 63.91, 0.0129, 1, 83.0)
def rule_035(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_035', 'occupancy_hours_weekly', payload, 69.7, 0.0095, -1, 173.0)
def rule_036(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_036', 'vacancy_days_yearly', payload, 47.31, 0.0173, 1, 19.0)
def rule_037(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_037', 'commercial_activity_index', payload, 37.93, 0.0087, 1, 83.0)
def rule_038(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_038', 'hazardous_material_kg', payload, 9.79, 0.0108, 1, 173.0)
def rule_039(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_039', 'cooking_equipment_count', payload, 33.6, 0.0154, -1, 145.0)
def rule_040(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_040', 'combustible_storage_m2', payload, 63.36, 0.0123, -1, 74.0)
def rule_041(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_041', 'maintenance_delay_days', payload, 77.96, 0.0105, -1, 127.0)
def rule_042(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_042', 'inspection_age_days', payload, 30.02, 0.018, -1, 24.0)
def rule_043(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_043', 'contractor_quality_score', payload, 12.74, 0.0017, -1, 180.0)
def rule_044(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_044', 'plumbing_leak_sensors', payload, 5.46, 0.0087, -1, 124.0)
def rule_045(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_045', 'remote_monitoring_score', payload, 54.31, 0.0086, 1, 158.0)
def rule_046(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_046', 'building_code_year', payload, 46.79, 0.0092, 1, 5.0)
def rule_047(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_047', 'renovation_year', payload, 65.1, 0.0064, -1, 103.0)
def rule_048(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_048', 'first_response_minutes', payload, 4.32, 0.0159, -1, 85.0)
def rule_049(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_049', 'exposed_glass_m2', payload, 24.36, 0.0109, -1, 15.0)
def rule_050(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_050', 'pool_safety_score', payload, 11.86, 0.0152, -1, 154.0)
def rule_051(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_051', 'tree_canopy_pct', payload, 36.03, 0.0145, 1, 156.0)
def rule_052(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_052', 'roof_condition_score', payload, 71.39, 0.0184, 1, 113.0)
def rule_053(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_053', 'electrical_panel_score', payload, 31.89, 0.0094, 1, 137.0)
def rule_054(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_054', 'heating_maintenance_days', payload, 7.28, 0.004, -1, 105.0)
def rule_055(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_055', 'chimney_cleaning_days', payload, 11.4, 0.0164, -1, 60.0)
def rule_056(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_056', 'roof_drain_count', payload, 8.38, 0.0165, -1, 10.0)
def rule_057(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_057', 'flood_barrier_height_cm', payload, 42.54, 0.007, -1, 88.0)
def rule_058(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_058', 'backup_power_hours', payload, 5.61, 0.0183, 1, 153.0)
def rule_059(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_059', 'generator_fuel_liters', payload, 57.56, 0.0171, -1, 7.0)
def rule_060(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_060', 'fire_extinguisher_count', payload, 18.51, 0.0108, 1, 88.0)
def rule_061(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_061', 'elevator_count', payload, 9.86, 0.016, -1, 159.0)
def rule_062(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_062', 'occupancy_density', payload, 67.39, 0.0126, 1, 134.0)
def rule_063(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_063', 'emergency_exit_count', payload, 46.05, 0.0075, 1, 18.0)
def rule_064(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_064', 'fire_door_count', payload, 17.61, 0.0169, 1, 115.0)
def rule_065(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_065', 'material_flammability_score', payload, 47.47, 0.0087, 1, 11.0)
def rule_066(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_066', 'basement_sump_capacity', payload, 61.04, 0.012, -1, 146.0)
def rule_067(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_067', 'sewage_backflow_protection', payload, 37.24, 0.0054, -1, 2.0)
def rule_068(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_068', 'historical_preservation_flag', payload, 4.08, 0.012, -1, 6.0)
def rule_069(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_069', 'coastal_distance_km', payload, 33.31, 0.0078, 1, 11.0)
def rule_070(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_070', 'subsidence_rate_mm_year', payload, 11.41, 0.0076, 1, 99.0)
def rule_071(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_071', 'snow_load_index', payload, 7.94, 0.0173, -1, 176.0)
def rule_072(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_072', 'ice_dam_history', payload, 67.4, 0.0005, -1, 10.0)
def rule_073(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_073', 'earthquake_retrofit_score', payload, 9.91, 0.0072, 1, 78.0)
def rule_074(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_074', 'seismic_magnitude_p95', payload, 11.95, 0.0183, 1, 46.0)
def rule_075(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_075', 'lightning_rod_score', payload, 34.87, 0.0039, 1, 108.0)
def rule_076(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_076', 'vegetation_clearance_m', payload, 44.25, 0.0037, 1, 18.0)
def rule_077(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_077', 'wildfire_weather_days', payload, 69.95, 0.0121, 1, 193.0)
def rule_078(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_078', 'water_supply_redundancy', payload, 60.55, 0.0137, 1, 119.0)
def rule_079(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_079', 'water_pressure_kpa', payload, 21.54, 0.0085, -1, 51.0)
def rule_080(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_080', 'fire_department_coverage', payload, 65.36, 0.0101, -1, 104.0)
def rule_081(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_081', 'central_station_distance_km', payload, 20.35, 0.0126, 1, 22.0)
def rule_082(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_082', 'sprinkler_test_age_days', payload, 32.63, 0.0092, 1, 155.0)
def rule_083(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_083', 'alarm_test_age_days', payload, 50.3, 0.0088, -1, 112.0)
def rule_084(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_084', 'theft_deterrence_score', payload, 38.85, 0.0115, 1, 87.0)
def rule_085(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_085', 'public_access_hours', payload, 47.01, 0.0098, 1, 31.0)
def rule_086(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_086', 'point_of_sale_protection', payload, 21.11, 0.0033, 1, 113.0)
def rule_087(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_087', 'refrigeration_alarm_score', payload, 73.06, 0.0141, -1, 183.0)
def rule_088(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_088', 'supply_chain_concentration', payload, 25.82, 0.0101, -1, 72.0)
def rule_089(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_089', 'seasonal_revenue_share', payload, 3.28, 0.0092, -1, 34.0)
def rule_090(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_090', 'customer_density', payload, 77.12, 0.0061, -1, 94.0)
def rule_091(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_091', 'cyber_controls_score', payload, 50.29, 0.0095, 1, 10.0)
def rule_092(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_092', 'data_records_count', payload, 77.16, 0.0182, -1, 29.0)
def rule_093(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_093', 'network_uptime_pct', payload, 35.06, 0.0026, -1, 99.0)
def rule_094(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_094', 'access_review_age_days', payload, 65.28, 0.0094, -1, 183.0)
def rule_095(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_095', 'backup_restore_test_age', payload, 50.81, 0.0049, 1, 24.0)
def rule_096(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_096', 'encryption_coverage_pct', payload, 63.63, 0.0179, 1, 6.0)
def rule_097(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_097', 'employee_turnover_rate', payload, 55.1, 0.0095, -1, 30.0)
def rule_098(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_098', 'fraud_loss_ratio', payload, 66.62, 0.0171, -1, 76.0)
def rule_099(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_099', 'complaint_rate', payload, 10.54, 0.005, -1, 56.0)
def rule_100(payload: dict[str, Any]) -> dict[str, Any]: return evaluate_factor(PROFILE_ID, 'axis_100', 'claim_frequency_proxy', payload, 35.99, 0.0074, 1, 54.0)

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
