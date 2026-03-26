# Vocabulary Mapping Specification

## Samsung Health Stack → OMOP CDM v5.4

This document describes the complete vocabulary mapping from Samsung Health Research Stack source data types to OMOP CDM v5.4 standardized concepts.

## 1. Measurement Mappings (LOINC)

| Source Code | Source Description | LOINC Code | OMOP Concept Name | Unit | Aggregation |
|---|---|---|---|---|---|
| HEART_RATE | Heart Rate (BPM) | 8867-4 | Heart rate | beats/min | Hourly mean/min/max/std |
| HEART_RATE_RESTING | Resting Heart Rate | 40443-4 | Heart rate --resting | beats/min | Daily single value |
| SPO2 | Blood Oxygen Saturation | 59408-5 | Oxygen saturation by Pulse oximetry | % | Hourly mean/min |
| ECG | Electrocardiogram | 34534-8 | 12 lead EKG panel | mV | Summary + NOTE ref |
| STEPS | Step Count | 55423-8 | Number of steps Pedometer | steps | Hourly/daily sum |
| STEPS_DAILY | Daily Step Count | 41950-7 | Number of steps in 24h | steps | Daily total |
| WEIGHT | Body Weight | 3141-9 | Body weight Measured | kg | Single value |
| BMI | Body Mass Index | 39156-5 | Body mass index [Ratio] | kg/m2 | Single value |
| BODY_FAT | Body Fat Percentage | 41982-0 | Percentage of body fat | % | Single value |
| SYSTOLIC_BP | Systolic Blood Pressure | 8480-6 | Systolic blood pressure | mmHg | Single value |
| DIASTOLIC_BP | Diastolic Blood Pressure | 8462-4 | Diastolic blood pressure | mmHg | Single value |
| SKIN_TEMPERATURE | Skin Temperature | 8328-7 | Skin temperature | Celsius | Hourly mean |

## 2. Observation Mappings

| Source Code | Description | Vocabulary | Concept Code | Unit | Notes |
|---|---|---|---|---|---|
| SLEEP_SESSION | Sleep Duration | LOINC | 41393-7 | hours | Total nightly duration |
| SLEEP_STAGE_LIGHT | Light Sleep | SNOMED (Custom) | CUSTOM_SLEEP_LIGHT | minutes | NREM stage 1+2 |
| SLEEP_STAGE_DEEP | Deep Sleep | SNOMED (Custom) | CUSTOM_SLEEP_DEEP | minutes | NREM stage 3 |
| SLEEP_STAGE_REM | REM Sleep | SNOMED (Custom) | CUSTOM_SLEEP_REM | minutes | Rapid eye movement |
| SLEEP_STAGE_AWAKE | Awake During Sleep | SNOMED (Custom) | CUSTOM_SLEEP_AWAKE | minutes | Wake during sleep |
| EXERCISE_TYPE | Exercise Type | SNOMED (Custom) | CUSTOM_EXERCISE_TYPE | categorical | Walking, Running, etc. |
| CALORIES_BURNED | Calories Burned | LOINC (Custom) | CUSTOM_KCAL | kcal | Energy expenditure |

## 3. Device Mappings (SNOMED CT)

| Device | SNOMED Code | Type | Sensors | Data Types |
|---|---|---|---|---|
| Galaxy Watch 5 | 1294181005 | Smartwatch | PPG, ECG, Accelerometer, Gyroscope, Barometer, Light, BIA | HR, SpO2, ECG, Steps, Sleep, BP, Body Composition |
| Galaxy Watch 6 | 1294181005 | Smartwatch | PPG, ECG, Accelerometer, Gyroscope, Barometer, Light, BIA, Skin Temp | HR, SpO2, ECG, Steps, Sleep, BP, Body Composition, Temperature |
| Galaxy Ring | 1294188004 | Smart Ring | PPG, Accelerometer, Skin Temperature | HR, SpO2, Steps, Sleep, Temperature |

## 4. OMOP CDM Table Mapping

| Source Entity | OMOP Table | Mapping Logic |
|---|---|---|
| Subject | PERSON | subjectId → person_id, demographics from SubjectInfo |
| Study enrollment | OBSERVATION_PERIOD | Enrollment start/end → observation_period_start/end_date |
| Daily wearing session | VISIT_OCCURRENCE | One visit per participant-day |
| Device info | DEVICE_EXPOSURE | Device model → device_concept_id via SNOMED |
| HR, SpO2, BP, Weight, BMI, Body Fat, Steps, Skin Temp | MEASUREMENT | Source value + LOINC concept mapping |
| Sleep stages, Exercise type | OBSERVATION | Categorical/duration data via custom concepts |
| ECG waveform | NOTE | Raw waveform file reference (dual-layer strategy) |
| Study metadata | CDM_SOURCE | Study name, version, vocabulary info |
| Device-measurement links | FACT_RELATIONSHIP | Links DEVICE_EXPOSURE to MEASUREMENT rows |

## 5. High-Frequency Data Strategy

For sensor data exceeding 1Hz (ECG at 500Hz, PPG at 25Hz, Accelerometer at 50Hz):

1. **Summary Layer (MEASUREMENT)**: Epoch-level aggregated statistics (mean, min, max, std deviation)
2. **Raw Reference Layer (NOTE)**: File path pointer to original waveform data stored externally

This dual-layer approach preserves OMOP CDM structural compliance while maintaining full access to raw sensor data for downstream analysis.

## 6. Custom Concepts

Data types without existing LOINC/SNOMED CT mappings use custom concept codes (concept_id = 0) with descriptive names. These include sleep stage sub-types, accelerometer data, PPG signals, ambient light, exercise types, and calorie expenditure. Custom concepts follow OHDSI conventions and can be registered in a local vocabulary extension.
