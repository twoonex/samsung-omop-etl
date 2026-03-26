"""
Vocabulary Mapping Table: Samsung Health Stack → OMOP CDM v5.4
Maps source health data types to standardized LOINC/SNOMED CT concepts.
"""
import pandas as pd

# ================================================================
# 1. MEASUREMENT CONCEPT MAPPING (Source Term → LOINC/SNOMED CT)
# ================================================================
MEASUREMENT_MAPPING = [
    # Heart Rate
    {"source_code": "HEART_RATE", "source_description": "Heart Rate (BPM)",
     "target_concept_id": 3027018, "target_concept_name": "Heart rate",
     "target_vocabulary_id": "LOINC", "target_concept_code": "8867-4",
     "domain_id": "Measurement", "unit_concept_id": 8483, "unit_name": "beats/min",
     "frequency": "Continuous (1-min intervals)", "aggregation_strategy": "Hourly mean/min/max/std"},

    {"source_code": "HEART_RATE_RESTING", "source_description": "Resting Heart Rate",
     "target_concept_id": 40443189, "target_concept_name": "Heart rate --resting",
     "target_vocabulary_id": "LOINC", "target_concept_code": "40443-4",
     "domain_id": "Measurement", "unit_concept_id": 8483, "unit_name": "beats/min",
     "frequency": "Daily", "aggregation_strategy": "Daily single value"},

    # SpO2
    {"source_code": "SPO2", "source_description": "Blood Oxygen Saturation (%)",
     "target_concept_id": 40762499, "target_concept_name": "Oxygen saturation in Arterial blood by Pulse oximetry",
     "target_vocabulary_id": "LOINC", "target_concept_code": "59408-5",
     "domain_id": "Measurement", "unit_concept_id": 8554, "unit_name": "%",
     "frequency": "Periodic (10-min intervals)", "aggregation_strategy": "Hourly mean/min"},

    # ECG
    {"source_code": "ECG", "source_description": "Electrocardiogram (12-lead panel)",
     "target_concept_id": 3004249, "target_concept_name": "12 lead EKG panel",
     "target_vocabulary_id": "LOINC", "target_concept_code": "34534-8",
     "domain_id": "Measurement", "unit_concept_id": 0, "unit_name": "mV (waveform)",
     "frequency": "500Hz continuous", "aggregation_strategy": "Summary stats + raw ref in NOTE"},

    # PPG Green
    {"source_code": "PPG_GREEN", "source_description": "Photoplethysmography (Green wavelength)",
     "target_concept_id": 0, "target_concept_name": "Photoplethysmography measurement [Custom]",
     "target_vocabulary_id": "SNOMED", "target_concept_code": "CUSTOM_PPG_GREEN",
     "domain_id": "Measurement", "unit_concept_id": 0, "unit_name": "arbitrary unit",
     "frequency": "25Hz continuous", "aggregation_strategy": "Summary stats + raw ref in NOTE"},

    # PPG IR
    {"source_code": "PPG_IR", "source_description": "Photoplethysmography (Infrared)",
     "target_concept_id": 0, "target_concept_name": "Photoplethysmography IR [Custom]",
     "target_vocabulary_id": "SNOMED", "target_concept_code": "CUSTOM_PPG_IR",
     "domain_id": "Measurement", "unit_concept_id": 0, "unit_name": "arbitrary unit",
     "frequency": "25Hz continuous", "aggregation_strategy": "Summary stats + raw ref in NOTE"},

    # Steps
    {"source_code": "STEPS", "source_description": "Step Count",
     "target_concept_id": 40771035, "target_concept_name": "Number of steps in unspecified time Pedometer",
     "target_vocabulary_id": "LOINC", "target_concept_code": "55423-8",
     "domain_id": "Measurement", "unit_concept_id": 9483, "unit_name": "steps",
     "frequency": "Continuous", "aggregation_strategy": "Hourly/daily sum"},

    {"source_code": "STEPS_DAILY", "source_description": "Daily Step Count",
     "target_concept_id": 40771024, "target_concept_name": "Number of steps in 24 hour Measured",
     "target_vocabulary_id": "LOINC", "target_concept_code": "41950-7",
     "domain_id": "Measurement", "unit_concept_id": 9483, "unit_name": "steps",
     "frequency": "Daily", "aggregation_strategy": "Daily total"},

    # Body Weight
    {"source_code": "WEIGHT", "source_description": "Body Weight (kg)",
     "target_concept_id": 3025315, "target_concept_name": "Body weight Measured",
     "target_vocabulary_id": "LOINC", "target_concept_code": "3141-9",
     "domain_id": "Measurement", "unit_concept_id": 9529, "unit_name": "kg",
     "frequency": "Manual measurement", "aggregation_strategy": "Single value per event"},

    # BMI
    {"source_code": "BMI", "source_description": "Body Mass Index",
     "target_concept_id": 3038553, "target_concept_name": "Body mass index (BMI) [Ratio]",
     "target_vocabulary_id": "LOINC", "target_concept_code": "39156-5",
     "domain_id": "Measurement", "unit_concept_id": 9531, "unit_name": "kg/m2",
     "frequency": "Manual measurement", "aggregation_strategy": "Single value per event"},

    # Body Fat
    {"source_code": "BODY_FAT", "source_description": "Body Fat Percentage (%)",
     "target_concept_id": 3036150, "target_concept_name": "Percentage of body fat Measured",
     "target_vocabulary_id": "LOINC", "target_concept_code": "41982-0",
     "domain_id": "Measurement", "unit_concept_id": 8554, "unit_name": "%",
     "frequency": "Manual measurement (BIA)", "aggregation_strategy": "Single value per event"},

    # Blood Pressure
    {"source_code": "SYSTOLIC_BP", "source_description": "Systolic Blood Pressure",
     "target_concept_id": 3004249, "target_concept_name": "Systolic blood pressure",
     "target_vocabulary_id": "LOINC", "target_concept_code": "8480-6",
     "domain_id": "Measurement", "unit_concept_id": 8876, "unit_name": "mmHg",
     "frequency": "Manual measurement", "aggregation_strategy": "Single value per event"},

    {"source_code": "DIASTOLIC_BP", "source_description": "Diastolic Blood Pressure",
     "target_concept_id": 3012888, "target_concept_name": "Diastolic blood pressure",
     "target_vocabulary_id": "LOINC", "target_concept_code": "8462-4",
     "domain_id": "Measurement", "unit_concept_id": 8876, "unit_name": "mmHg",
     "frequency": "Manual measurement", "aggregation_strategy": "Single value per event"},

    # Accelerometer
    {"source_code": "ACCELEROMETER", "source_description": "3-axis Accelerometer (X,Y,Z)",
     "target_concept_id": 0, "target_concept_name": "Accelerometer measurement [Custom]",
     "target_vocabulary_id": "SNOMED", "target_concept_code": "CUSTOM_ACCEL",
     "domain_id": "Observation", "unit_concept_id": 0, "unit_name": "m/s^2",
     "frequency": "50Hz continuous", "aggregation_strategy": "Epoch-level activity counts + raw ref"},

    # Skin Temperature
    {"source_code": "SKIN_TEMPERATURE", "source_description": "Skin Temperature",
     "target_concept_id": 3020891, "target_concept_name": "Skin temperature",
     "target_vocabulary_id": "LOINC", "target_concept_code": "8328-7",
     "domain_id": "Measurement", "unit_concept_id": 586323, "unit_name": "Celsius",
     "frequency": "Periodic", "aggregation_strategy": "Hourly mean"},

    # Light Sensor
    {"source_code": "LIGHT", "source_description": "Ambient Light Sensor (lux)",
     "target_concept_id": 0, "target_concept_name": "Ambient light level [Custom]",
     "target_vocabulary_id": "SNOMED", "target_concept_code": "CUSTOM_LIGHT",
     "domain_id": "Observation", "unit_concept_id": 0, "unit_name": "lux",
     "frequency": "Periodic", "aggregation_strategy": "Hourly mean"},
]

# ================================================================
# 2. OBSERVATION MAPPING (Sleep, Activity Type, etc.)
# ================================================================
OBSERVATION_MAPPING = [
    {"source_code": "SLEEP_SESSION", "source_description": "Sleep Duration (hours)",
     "target_concept_id": 40770676, "target_concept_name": "Hours of sleep",
     "target_vocabulary_id": "LOINC", "target_concept_code": "41393-7",
     "domain_id": "Measurement", "unit_name": "hours",
     "notes": "Total nightly sleep duration"},

    {"source_code": "SLEEP_STAGE_LIGHT", "source_description": "Light Sleep Stage Duration",
     "target_concept_id": 0, "target_concept_name": "Light sleep stage duration [Custom]",
     "target_vocabulary_id": "SNOMED", "target_concept_code": "CUSTOM_SLEEP_LIGHT",
     "domain_id": "Observation", "unit_name": "minutes",
     "notes": "NREM stage 1+2 combined duration"},

    {"source_code": "SLEEP_STAGE_DEEP", "source_description": "Deep Sleep Stage Duration",
     "target_concept_id": 0, "target_concept_name": "Deep sleep stage duration [Custom]",
     "target_vocabulary_id": "SNOMED", "target_concept_code": "CUSTOM_SLEEP_DEEP",
     "domain_id": "Observation", "unit_name": "minutes",
     "notes": "NREM stage 3 (slow wave) duration"},

    {"source_code": "SLEEP_STAGE_REM", "source_description": "REM Sleep Stage Duration",
     "target_concept_id": 0, "target_concept_name": "REM sleep stage duration [Custom]",
     "target_vocabulary_id": "SNOMED", "target_concept_code": "CUSTOM_SLEEP_REM",
     "domain_id": "Observation", "unit_name": "minutes",
     "notes": "Rapid eye movement sleep duration"},

    {"source_code": "SLEEP_STAGE_AWAKE", "source_description": "Awake During Sleep Period",
     "target_concept_id": 0, "target_concept_name": "Wakefulness during sleep [Custom]",
     "target_vocabulary_id": "SNOMED", "target_concept_code": "CUSTOM_SLEEP_AWAKE",
     "domain_id": "Observation", "unit_name": "minutes",
     "notes": "Time spent awake during sleep session"},

    {"source_code": "EXERCISE_TYPE", "source_description": "Exercise/Activity Type",
     "target_concept_id": 0, "target_concept_name": "Type of physical activity [Custom]",
     "target_vocabulary_id": "SNOMED", "target_concept_code": "CUSTOM_EXERCISE_TYPE",
     "domain_id": "Observation", "unit_name": "categorical",
     "notes": "Walking, Running, Cycling, Swimming, etc."},

    {"source_code": "CALORIES_BURNED", "source_description": "Calories Burned (kcal)",
     "target_concept_id": 0, "target_concept_name": "Energy expenditure [Custom]",
     "target_vocabulary_id": "LOINC", "target_concept_code": "CUSTOM_KCAL",
     "domain_id": "Observation", "unit_name": "kcal",
     "notes": "Total or active calories burned"},
]

# ================================================================
# 3. DEVICE MAPPING
# ================================================================
DEVICE_MAPPING = [
    {"source_device": "Galaxy Watch 5", "device_concept_id": 0,
     "device_concept_name": "Wearable smartwatch [Custom]",
     "snomed_code": "1294181005", "device_type": "Smartwatch",
     "sensors": "PPG, ECG, Accelerometer, Gyroscope, Barometer, Light, BIA",
     "data_types": "HR, SpO2, ECG, Steps, Sleep, BP, Body Composition"},

    {"source_device": "Galaxy Watch 6", "device_concept_id": 0,
     "device_concept_name": "Wearable smartwatch [Custom]",
     "snomed_code": "1294181005", "device_type": "Smartwatch",
     "sensors": "PPG, ECG, Accelerometer, Gyroscope, Barometer, Light, BIA, Skin Temp",
     "data_types": "HR, SpO2, ECG, Steps, Sleep, BP, Body Composition, Temperature"},

    {"source_device": "Galaxy Ring", "device_concept_id": 0,
     "device_concept_name": "Wearable biometric ring [Custom]",
     "snomed_code": "1294188004", "device_type": "Smart Ring",
     "sensors": "PPG, Accelerometer, Skin Temperature",
     "data_types": "HR, SpO2, Steps, Sleep, Temperature"},
]

# ================================================================
# 4. TABLE-LEVEL MAPPING (Source → OMOP CDM Tables)
# ================================================================
TABLE_MAPPING = [
    {"source_entity": "Subject", "source_fields": "subjectId, studyId, status",
     "omop_table": "PERSON", "omop_fields": "person_id, person_source_value",
     "mapping_logic": "subjectId → person_id, demographic info from SubjectInfo",
     "notes": "1:1 mapping per study participant"},

    {"source_entity": "SubjectInfo", "source_fields": "age, gender",
     "omop_table": "PERSON", "omop_fields": "year_of_birth, gender_concept_id",
     "mapping_logic": "age → year_of_birth (calculated), gender → gender_concept_id (M→8507, F→8532)",
     "notes": "Demographics enrichment"},

    {"source_entity": "Study", "source_fields": "studyId, name, startDate, endDate",
     "omop_table": "CDM_SOURCE", "omop_fields": "cdm_source_name, source_release_date",
     "mapping_logic": "study metadata → CDM_SOURCE",
     "notes": "One CDM_SOURCE record per study"},

    {"source_entity": "HealthData(HEART_RATE)", "source_fields": "timestamp, value",
     "omop_table": "MEASUREMENT", "omop_fields": "measurement_datetime, value_as_number",
     "mapping_logic": "Hourly aggregation: mean/min/max/std → 4 measurement rows per hour",
     "notes": "High-frequency data aggregated"},

    {"source_entity": "HealthData(SPO2)", "source_fields": "timestamp, value",
     "omop_table": "MEASUREMENT", "omop_fields": "measurement_datetime, value_as_number",
     "mapping_logic": "Direct mapping per measurement event",
     "notes": "Lower frequency, direct 1:1 mapping feasible"},

    {"source_entity": "HealthData(ECG)", "source_fields": "timestamp, waveformData",
     "omop_table": "MEASUREMENT + NOTE", "omop_fields": "measurement_datetime + note_text",
     "mapping_logic": "Summary metrics → MEASUREMENT, raw waveform ref → NOTE",
     "notes": "Dual-layer strategy for high-frequency waveform"},

    {"source_entity": "HealthData(STEPS)", "source_fields": "timestamp, count",
     "omop_table": "MEASUREMENT", "omop_fields": "measurement_datetime, value_as_number",
     "mapping_logic": "Hourly sum + daily total",
     "notes": "Two granularity levels"},

    {"source_entity": "HealthData(SLEEP)", "source_fields": "startTime, endTime, stages",
     "omop_table": "MEASUREMENT + OBSERVATION", "omop_fields": "multiple",
     "mapping_logic": "Total duration → MEASUREMENT, stage breakdown → OBSERVATION",
     "notes": "Multi-row mapping per sleep session"},

    {"source_entity": "HealthData(ACCELEROMETER)", "source_fields": "timestamp, x, y, z",
     "omop_table": "OBSERVATION + NOTE", "omop_fields": "observation_datetime + note_text",
     "mapping_logic": "Epoch-level activity counts → OBSERVATION, raw ref → NOTE",
     "notes": "50Hz data requires heavy aggregation"},

    {"source_entity": "HealthData(BP)", "source_fields": "timestamp, systolic, diastolic",
     "omop_table": "MEASUREMENT", "omop_fields": "measurement_datetime, value_as_number",
     "mapping_logic": "Two MEASUREMENT rows per BP event (systolic + diastolic)",
     "notes": "1:2 mapping (source:target)"},

    {"source_entity": "HealthData(WEIGHT/BMI/FAT)", "source_fields": "timestamp, value",
     "omop_table": "MEASUREMENT", "omop_fields": "measurement_datetime, value_as_number",
     "mapping_logic": "Direct 1:1 mapping per measurement",
     "notes": "Infrequent, manual measurements"},

    {"source_entity": "Device metadata", "source_fields": "deviceModel, serialNumber",
     "omop_table": "DEVICE_EXPOSURE", "omop_fields": "device_concept_id, unique_device_id",
     "mapping_logic": "Device model → SNOMED concept, serial → unique_device_id",
     "notes": "One DEVICE_EXPOSURE per device per participant"},

    {"source_entity": "Study enrollment period", "source_fields": "enrollDate, withdrawDate",
     "omop_table": "OBSERVATION_PERIOD", "omop_fields": "observation_period_start_date, observation_period_end_date",
     "mapping_logic": "Enrollment → observation period boundaries",
     "notes": "Defines valid data window"},

    {"source_entity": "Wearable wearing session", "source_fields": "wearStart, wearEnd",
     "omop_table": "VISIT_OCCURRENCE", "omop_fields": "visit_start_datetime, visit_end_datetime",
     "mapping_logic": "Daily wearing session → visit_occurrence (visit_concept_id = Outpatient/Home)",
     "notes": "Captures device wearing compliance"},

    {"source_entity": "TaskResult(Survey)", "source_fields": "questionId, answer, timestamp",
     "omop_table": "OBSERVATION", "omop_fields": "observation_concept_id, value_as_string",
     "mapping_logic": "Survey response → OBSERVATION with questionnaire concept",
     "notes": "Patient-reported outcomes"},
]


def get_measurement_mapping_df():
    return pd.DataFrame(MEASUREMENT_MAPPING)

def get_observation_mapping_df():
    return pd.DataFrame(OBSERVATION_MAPPING)

def get_device_mapping_df():
    return pd.DataFrame(DEVICE_MAPPING)

def get_table_mapping_df():
    return pd.DataFrame(TABLE_MAPPING)

def export_all_mappings(output_dir):
    """Export all mapping tables to Excel."""
    with pd.ExcelWriter(f"{output_dir}/vocabulary_mapping_specification.xlsx", engine="openpyxl") as writer:
        get_measurement_mapping_df().to_excel(writer, sheet_name="Measurement_Mapping", index=False)
        get_observation_mapping_df().to_excel(writer, sheet_name="Observation_Mapping", index=False)
        get_device_mapping_df().to_excel(writer, sheet_name="Device_Mapping", index=False)
        get_table_mapping_df().to_excel(writer, sheet_name="Table_Level_Mapping", index=False)

        # Summary statistics
        summary = pd.DataFrame({
            "Category": ["Total Measurement Mappings", "Total Observation Mappings", "Total Device Types",
                         "Total Table Mappings", "Standard LOINC Mappings", "Custom Concept Needed",
                         "Mapping Coverage (%)"],
            "Count": [
                len(MEASUREMENT_MAPPING), len(OBSERVATION_MAPPING), len(DEVICE_MAPPING),
                len(TABLE_MAPPING),
                sum(1 for m in MEASUREMENT_MAPPING if m["target_concept_id"] != 0),
                sum(1 for m in MEASUREMENT_MAPPING if m["target_concept_id"] == 0) +
                sum(1 for m in OBSERVATION_MAPPING if m["target_concept_id"] == 0),
                round(sum(1 for m in MEASUREMENT_MAPPING if m["target_concept_id"] != 0) / len(MEASUREMENT_MAPPING) * 100, 1)
            ]
        })
        summary.to_excel(writer, sheet_name="Summary", index=False)

    print(f"Vocabulary mapping exported to {output_dir}/vocabulary_mapping_specification.xlsx")


if __name__ == "__main__":
    export_all_mappings("/sessions/inspiring-relaxed-carson/mnt/ph.d/samsung_omop_etl/results")
