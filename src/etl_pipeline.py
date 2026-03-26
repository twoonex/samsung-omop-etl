"""
ETL Pipeline for Samsung Health Stack to OMOP CDM v5.4
Transforms source data to OMOP Common Data Model tables
"""

import sys
import os
import pandas as pd
import numpy as np
from datetime import datetime
import warnings

warnings.filterwarnings('ignore')

# Add src directory to path for imports
SRC_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SRC_DIR)

from vocabulary_mapping import MEASUREMENT_MAPPING, OBSERVATION_MAPPING, DEVICE_MAPPING

# Build lookup dicts from vocabulary_mapping
CONCEPT_MAPPINGS = {}
for m in MEASUREMENT_MAPPING:
    CONCEPT_MAPPINGS[m["source_code"]] = {
        "concept_id": m["target_concept_id"],
        "concept_name": m["target_concept_name"],
        "vocabulary_id": m["target_vocabulary_id"],
        "concept_code": m["target_concept_code"],
        "domain_id": m["domain_id"],
        "unit_concept_id": m["unit_concept_id"],
        "unit_name": m["unit_name"],
    }
for m in OBSERVATION_MAPPING:
    CONCEPT_MAPPINGS[m["source_code"]] = {
        "concept_id": m["target_concept_id"],
        "concept_name": m["target_concept_name"],
        "vocabulary_id": m["target_vocabulary_id"],
        "concept_code": m["target_concept_code"],
        "domain_id": m["domain_id"],
        "unit_concept_id": 0,
        "unit_name": m["unit_name"],
    }

DEVICE_MAPPINGS = {}
for d in DEVICE_MAPPING:
    DEVICE_MAPPINGS[d["source_device"]] = {
        "concept_id": d["device_concept_id"],
        "snomed_code": d["snomed_code"],
    }

def get_concept_id(source_code, default=0):
    if source_code in CONCEPT_MAPPINGS:
        return CONCEPT_MAPPINGS[source_code]["concept_id"]
    return default

# Configuration
DATA_DIR = "/sessions/inspiring-relaxed-carson/mnt/ph.d/samsung_omop_etl/data/"
RESULTS_DIR = "/sessions/inspiring-relaxed-carson/mnt/ph.d/samsung_omop_etl/results/"

# Create results directory if it doesn't exist
os.makedirs(RESULTS_DIR, exist_ok=True)

# OMOP CDM Constants
VOCABULARY_ID = 'SNOMED'
PERSON_ID_START = 1
VISIT_ID_START = 1000
DEVICE_ID_START = 2000
MEASUREMENT_ID_START = 3000
OBSERVATION_ID_START = 4000
NOTE_ID_START = 5000

class OmopETL:
    def __init__(self):
        self.person_id_counter = PERSON_ID_START
        self.visit_id_counter = VISIT_ID_START
        self.device_id_counter = DEVICE_ID_START
        self.measurement_id_counter = MEASUREMENT_ID_START
        self.observation_id_counter = OBSERVATION_ID_START
        self.note_id_counter = NOTE_ID_START

        # Load source data
        self.subjects_df = pd.read_csv(os.path.join(DATA_DIR, 'source_subjects.csv'))
        self.heart_rate_df = pd.read_csv(os.path.join(DATA_DIR, 'source_heart_rate.csv'))
        self.spo2_df = pd.read_csv(os.path.join(DATA_DIR, 'source_spo2.csv'))
        self.steps_df = pd.read_csv(os.path.join(DATA_DIR, 'source_steps.csv'))
        self.sleep_df = pd.read_csv(os.path.join(DATA_DIR, 'source_sleep.csv'))
        self.bp_df = pd.read_csv(os.path.join(DATA_DIR, 'source_blood_pressure.csv'))
        self.weight_df = pd.read_csv(os.path.join(DATA_DIR, 'source_weight.csv'))
        self.ecg_df = pd.read_csv(os.path.join(DATA_DIR, 'source_ecg.csv'))
        self.accel_df = pd.read_csv(os.path.join(DATA_DIR, 'source_accelerometer.csv'))
        self.temp_df = pd.read_csv(os.path.join(DATA_DIR, 'source_skin_temp.csv'))

        # Create mappings
        self.subject_to_person_id = {}
        self.device_exposure_map = {}

    def create_person_table(self):
        """Transform subjects to PERSON table"""
        person_rows = []

        for _, subject in self.subjects_df.iterrows():
            source_id = subject['id']
            person_id = self.person_id_counter
            self.person_id_counter += 1
            self.subject_to_person_id[source_id] = person_id

            enrollment_date = datetime.strptime(subject['enrollment_date'], '%Y-%m-%d')

            person_rows.append({
                'person_id': person_id,
                'gender_concept_id': 8507 if subject['gender'] == 'M' else 8532,  # SNOMED concepts
                'year_of_birth': enrollment_date.year - subject['age'],
                'month_of_birth': np.random.randint(1, 13),
                'day_of_birth': np.random.randint(1, 28),
                'birth_datetime': None,
                'race_concept_id': 0,
                'ethnicity_concept_id': 0,
                'location_id': 0,
                'provider_id': 0,
                'care_site_id': 0,
                'person_source_value': str(source_id),
                'gender_source_value': subject['gender'],
                'race_source_value': '',
                'ethnicity_source_value': ''
            })

        return pd.DataFrame(person_rows)

    def create_observation_period_table(self):
        """Create OBSERVATION_PERIOD table"""
        obs_period_rows = []

        for _, subject in self.subjects_df.iterrows():
            source_id = subject['id']
            person_id = self.subject_to_person_id[source_id]
            enrollment_date = datetime.strptime(subject['enrollment_date'], '%Y-%m-%d')

            # Observation period is 30 days from enrollment
            obs_start = enrollment_date
            obs_end = enrollment_date + pd.Timedelta(days=29)

            obs_period_rows.append({
                'observation_period_id': self.observation_id_counter,
                'person_id': person_id,
                'observation_period_start_date': obs_start.strftime('%Y-%m-%d'),
                'observation_period_end_date': obs_end.strftime('%Y-%m-%d'),
                'period_type_concept_id': 44814722  # Period inferred from data
            })
            self.observation_id_counter += 1

        return pd.DataFrame(obs_period_rows)

    def create_device_exposure_table(self):
        """Create DEVICE_EXPOSURE table"""
        device_rows = []

        for _, subject in self.subjects_df.iterrows():
            source_id = subject['id']
            person_id = self.subject_to_person_id[source_id]
            device_model = subject['device_model']
            enrollment_date = datetime.strptime(subject['enrollment_date'], '%Y-%m-%d')

            device_id = self.device_id_counter
            self.device_id_counter += 1
            self.device_exposure_map[source_id] = device_id

            device_concept_id = DEVICE_MAPPINGS.get(device_model, 0)

            device_rows.append({
                'device_exposure_id': device_id,
                'person_id': person_id,
                'device_concept_id': device_concept_id,
                'device_exposure_start_date': enrollment_date.strftime('%Y-%m-%d'),
                'device_exposure_start_datetime': enrollment_date.strftime('%Y-%m-%d %H:%M:%S'),
                'device_exposure_end_date': (enrollment_date + pd.Timedelta(days=29)).strftime('%Y-%m-%d'),
                'device_exposure_end_datetime': None,
                'device_type_concept_id': 32809,  # Medical device
                'unique_device_id': f"DEV_{source_id}_{device_model.replace(' ', '_')}",
                'quantity': 1,
                'provider_id': 0,
                'visit_occurrence_id': None,
                'device_source_value': device_model,
                'device_source_concept_id': 0
            })

        return pd.DataFrame(device_rows)

    def create_visit_occurrence_table(self):
        """Create VISIT_OCCURRENCE table - daily wearing sessions"""
        visit_rows = []

        for _, subject in self.subjects_df.iterrows():
            source_id = subject['id']
            person_id = self.subject_to_person_id[source_id]
            enrollment_date = datetime.strptime(subject['enrollment_date'], '%Y-%m-%d')

            for day in range(30):
                visit_date = enrollment_date + pd.Timedelta(days=day)

                visit_rows.append({
                    'visit_occurrence_id': self.visit_id_counter,
                    'person_id': person_id,
                    'visit_concept_id': 5083,  # Device monitoring
                    'visit_start_date': visit_date.strftime('%Y-%m-%d'),
                    'visit_start_datetime': visit_date.replace(hour=0, minute=0).strftime('%Y-%m-%d %H:%M:%S'),
                    'visit_end_date': visit_date.strftime('%Y-%m-%d'),
                    'visit_end_datetime': visit_date.replace(hour=23, minute=59).strftime('%Y-%m-%d %H:%M:%S'),
                    'visit_type_concept_id': 32809,  # Wearable device measurement
                    'provider_id': 0,
                    'care_site_id': 0,
                    'visit_source_value': f"DAILY_WEAR_{source_id}_{visit_date.strftime('%Y%m%d')}",
                    'visit_source_concept_id': 0,
                    'admitting_source_concept_id': 0,
                    'admitting_source_value': None,
                    'discharge_to_concept_id': 0,
                    'discharge_to_source_value': None,
                    'preceding_visit_occurrence_id': None
                })
                self.visit_id_counter += 1

        return pd.DataFrame(visit_rows)

    def create_measurement_table(self):
        """Create MEASUREMENT table with aggregated metrics"""
        measurement_rows = []

        # Process Heart Rate (hourly aggregates)
        print("Processing heart rate measurements...")
        self.heart_rate_df['timestamp'] = pd.to_datetime(self.heart_rate_df['timestamp'])
        for subject_id, group in self.heart_rate_df.groupby('subject_id'):
            person_id = self.subject_to_person_id[subject_id]
            group['hour'] = group['timestamp'].dt.floor('H')

            for hour, hour_data in group.groupby('hour'):
                if len(hour_data) > 0:
                    # Mean HR
                    measurement_rows.append({
                        'measurement_id': self.measurement_id_counter,
                        'person_id': person_id,
                        'measurement_concept_id': 3027018,  # Heart rate
                        'measurement_date': hour.strftime('%Y-%m-%d'),
                        'measurement_datetime': hour.strftime('%Y-%m-%d %H:%M:%S'),
                        'measurement_time': hour.strftime('%H:%M:%S'),
                        'measurement_type_concept_id': 5002,  # Measurement
                        'operator_concept_id': 0,
                        'value_as_number': round(hour_data['value_bpm'].mean(), 2),
                        'value_as_concept_id': 0,
                        'unit_concept_id': 9366,  # beats/min
                        'range_low': round(hour_data['value_bpm'].min(), 2),
                        'range_high': round(hour_data['value_bpm'].max(), 2),
                        'provider_id': 0,
                        'visit_occurrence_id': 0,
                        'visit_detail_id': 0,
                        'measurement_source_value': 'heart_rate_mean',
                        'measurement_source_concept_id': 0,
                        'unit_source_value': 'bpm',
                        'value_source_value': None,
                        'measurement_event_id': 0,
                        'meas_event_field_concept_id': 0
                    })
                    self.measurement_id_counter += 1

                    # Min HR
                    measurement_rows.append({
                        'measurement_id': self.measurement_id_counter,
                        'person_id': person_id,
                        'measurement_concept_id': 3027018,
                        'measurement_date': hour.strftime('%Y-%m-%d'),
                        'measurement_datetime': hour.strftime('%Y-%m-%d %H:%M:%S'),
                        'measurement_time': hour.strftime('%H:%M:%S'),
                        'measurement_type_concept_id': 5002,
                        'operator_concept_id': 0,
                        'value_as_number': round(hour_data['value_bpm'].min(), 2),
                        'value_as_concept_id': 0,
                        'unit_concept_id': 9366,
                        'range_low': None,
                        'range_high': None,
                        'provider_id': 0,
                        'visit_occurrence_id': 0,
                        'visit_detail_id': 0,
                        'measurement_source_value': 'heart_rate_min',
                        'measurement_source_concept_id': 0,
                        'unit_source_value': 'bpm',
                        'value_source_value': None,
                        'measurement_event_id': 0,
                        'meas_event_field_concept_id': 0
                    })
                    self.measurement_id_counter += 1

                    # Max HR
                    measurement_rows.append({
                        'measurement_id': self.measurement_id_counter,
                        'person_id': person_id,
                        'measurement_concept_id': 3027018,
                        'measurement_date': hour.strftime('%Y-%m-%d'),
                        'measurement_datetime': hour.strftime('%Y-%m-%d %H:%M:%S'),
                        'measurement_time': hour.strftime('%H:%M:%S'),
                        'measurement_type_concept_id': 5002,
                        'operator_concept_id': 0,
                        'value_as_number': round(hour_data['value_bpm'].max(), 2),
                        'value_as_concept_id': 0,
                        'unit_concept_id': 9366,
                        'range_low': None,
                        'range_high': None,
                        'provider_id': 0,
                        'visit_occurrence_id': 0,
                        'visit_detail_id': 0,
                        'measurement_source_value': 'heart_rate_max',
                        'measurement_source_concept_id': 0,
                        'unit_source_value': 'bpm',
                        'value_source_value': None,
                        'measurement_event_id': 0,
                        'meas_event_field_concept_id': 0
                    })
                    self.measurement_id_counter += 1

                    # Std Dev HR
                    measurement_rows.append({
                        'measurement_id': self.measurement_id_counter,
                        'person_id': person_id,
                        'measurement_concept_id': 3027018,
                        'measurement_date': hour.strftime('%Y-%m-%d'),
                        'measurement_datetime': hour.strftime('%Y-%m-%d %H:%M:%S'),
                        'measurement_time': hour.strftime('%H:%M:%S'),
                        'measurement_type_concept_id': 5002,
                        'operator_concept_id': 0,
                        'value_as_number': round(hour_data['value_bpm'].std(), 2),
                        'value_as_concept_id': 0,
                        'unit_concept_id': 9366,
                        'range_low': None,
                        'range_high': None,
                        'provider_id': 0,
                        'visit_occurrence_id': 0,
                        'visit_detail_id': 0,
                        'measurement_source_value': 'heart_rate_std',
                        'measurement_source_concept_id': 0,
                        'unit_source_value': 'bpm',
                        'value_source_value': None,
                        'measurement_event_id': 0,
                        'meas_event_field_concept_id': 0
                    })
                    self.measurement_id_counter += 1

        # Process SpO2
        print("Processing SpO2 measurements...")
        self.spo2_df['timestamp'] = pd.to_datetime(self.spo2_df['timestamp'])
        for _, row in self.spo2_df.iterrows():
            person_id = self.subject_to_person_id[row['subject_id']]
            ts = row['timestamp']
            measurement_rows.append({
                'measurement_id': self.measurement_id_counter,
                'person_id': person_id,
                'measurement_concept_id': 3020891,  # SpO2
                'measurement_date': ts.strftime('%Y-%m-%d'),
                'measurement_datetime': ts.strftime('%Y-%m-%d %H:%M:%S'),
                'measurement_time': ts.strftime('%H:%M:%S'),
                'measurement_type_concept_id': 5002,
                'operator_concept_id': 0,
                'value_as_number': row['value_percent'],
                'value_as_concept_id': 0,
                'unit_concept_id': 8587,  # percent
                'range_low': None,
                'range_high': None,
                'provider_id': 0,
                'visit_occurrence_id': 0,
                'visit_detail_id': 0,
                'measurement_source_value': 'spo2',
                'measurement_source_concept_id': 0,
                'unit_source_value': '%',
                'value_source_value': None,
                'measurement_event_id': 0,
                'meas_event_field_concept_id': 0
            })
            self.measurement_id_counter += 1

        # Process Steps (hourly sum + daily total)
        print("Processing step measurements...")
        self.steps_df['timestamp'] = pd.to_datetime(self.steps_df['timestamp'])
        for subject_id, group in self.steps_df.groupby('subject_id'):
            person_id = self.subject_to_person_id[subject_id]

            # Hourly sums
            group['hour'] = group['timestamp'].dt.floor('H')
            for hour, hour_data in group.groupby('hour'):
                step_sum = hour_data['count'].sum()
                measurement_rows.append({
                    'measurement_id': self.measurement_id_counter,
                    'person_id': person_id,
                    'measurement_concept_id': 3038553,  # Steps
                    'measurement_date': hour.strftime('%Y-%m-%d'),
                    'measurement_datetime': hour.strftime('%Y-%m-%d %H:%M:%S'),
                    'measurement_time': hour.strftime('%H:%M:%S'),
                    'measurement_type_concept_id': 5002,
                    'operator_concept_id': 0,
                    'value_as_number': step_sum,
                    'value_as_concept_id': 0,
                    'unit_concept_id': 8490,  # count
                    'range_low': None,
                    'range_high': None,
                    'provider_id': 0,
                    'visit_occurrence_id': 0,
                    'visit_detail_id': 0,
                    'measurement_source_value': 'steps_hourly',
                    'measurement_source_concept_id': 0,
                    'unit_source_value': 'count',
                    'value_source_value': None,
                    'measurement_event_id': 0,
                    'meas_event_field_concept_id': 0
                })
                self.measurement_id_counter += 1

            # Daily totals
            group['date'] = group['timestamp'].dt.floor('D')
            for date, day_data in group.groupby('date'):
                daily_steps = day_data['count'].sum()
                measurement_rows.append({
                    'measurement_id': self.measurement_id_counter,
                    'person_id': person_id,
                    'measurement_concept_id': 3038553,
                    'measurement_date': date.strftime('%Y-%m-%d'),
                    'measurement_datetime': date.strftime('%Y-%m-%d 23:59:59'),
                    'measurement_time': '23:59:59',
                    'measurement_type_concept_id': 5002,
                    'operator_concept_id': 0,
                    'value_as_number': daily_steps,
                    'value_as_concept_id': 0,
                    'unit_concept_id': 8490,
                    'range_low': None,
                    'range_high': None,
                    'provider_id': 0,
                    'visit_occurrence_id': 0,
                    'visit_detail_id': 0,
                    'measurement_source_value': 'steps_daily',
                    'measurement_source_concept_id': 0,
                    'unit_source_value': 'count',
                    'value_source_value': None,
                    'measurement_event_id': 0,
                    'meas_event_field_concept_id': 0
                })
                self.measurement_id_counter += 1

        # Process Blood Pressure
        print("Processing blood pressure measurements...")
        self.bp_df['timestamp'] = pd.to_datetime(self.bp_df['timestamp'])
        for _, row in self.bp_df.iterrows():
            person_id = self.subject_to_person_id[row['subject_id']]
            ts = row['timestamp']
            # Systolic
            measurement_rows.append({
                'measurement_id': self.measurement_id_counter,
                'person_id': person_id,
                'measurement_concept_id': 3004249,  # Systolic BP
                'measurement_date': ts.strftime('%Y-%m-%d'),
                'measurement_datetime': ts.strftime('%Y-%m-%d %H:%M:%S'),
                'measurement_time': ts.strftime('%H:%M:%S'),
                'measurement_type_concept_id': 5002,
                'operator_concept_id': 0,
                'value_as_number': row['systolic'],
                'value_as_concept_id': 0,
                'unit_concept_id': 8876,  # mmHg
                'range_low': None,
                'range_high': None,
                'provider_id': 0,
                'visit_occurrence_id': 0,
                'visit_detail_id': 0,
                'measurement_source_value': 'blood_pressure_systolic',
                'measurement_source_concept_id': 0,
                'unit_source_value': 'mmHg',
                'value_source_value': None,
                'measurement_event_id': 0,
                'meas_event_field_concept_id': 0
            })
            self.measurement_id_counter += 1

            # Diastolic
            measurement_rows.append({
                'measurement_id': self.measurement_id_counter,
                'person_id': person_id,
                'measurement_concept_id': 3012888,  # Diastolic BP
                'measurement_date': ts.strftime('%Y-%m-%d'),
                'measurement_datetime': ts.strftime('%Y-%m-%d %H:%M:%S'),
                'measurement_time': ts.strftime('%H:%M:%S'),
                'measurement_type_concept_id': 5002,
                'operator_concept_id': 0,
                'value_as_number': row['diastolic'],
                'value_as_concept_id': 0,
                'unit_concept_id': 8876,
                'range_low': None,
                'range_high': None,
                'provider_id': 0,
                'visit_occurrence_id': 0,
                'visit_detail_id': 0,
                'measurement_source_value': 'blood_pressure_diastolic',
                'measurement_source_concept_id': 0,
                'unit_source_value': 'mmHg',
                'value_source_value': None,
                'measurement_event_id': 0,
                'meas_event_field_concept_id': 0
            })
            self.measurement_id_counter += 1

        # Process Weight
        print("Processing weight measurements...")
        self.weight_df['timestamp'] = pd.to_datetime(self.weight_df['timestamp'])
        for _, row in self.weight_df.iterrows():
            person_id = self.subject_to_person_id[row['subject_id']]
            ts = row['timestamp']

            # Weight
            measurement_rows.append({
                'measurement_id': self.measurement_id_counter,
                'person_id': person_id,
                'measurement_concept_id': 3025315,  # Weight
                'measurement_date': ts.strftime('%Y-%m-%d'),
                'measurement_datetime': ts.strftime('%Y-%m-%d %H:%M:%S'),
                'measurement_time': ts.strftime('%H:%M:%S'),
                'measurement_type_concept_id': 5002,
                'operator_concept_id': 0,
                'value_as_number': row['weight_kg'],
                'value_as_concept_id': 0,
                'unit_concept_id': 9529,  # kg
                'range_low': None,
                'range_high': None,
                'provider_id': 0,
                'visit_occurrence_id': 0,
                'visit_detail_id': 0,
                'measurement_source_value': 'weight',
                'measurement_source_concept_id': 0,
                'unit_source_value': 'kg',
                'value_source_value': None,
                'measurement_event_id': 0,
                'meas_event_field_concept_id': 0
            })
            self.measurement_id_counter += 1

            # BMI
            measurement_rows.append({
                'measurement_id': self.measurement_id_counter,
                'person_id': person_id,
                'measurement_concept_id': 3038553,  # BMI (using steps concept as placeholder)
                'measurement_date': ts.strftime('%Y-%m-%d'),
                'measurement_datetime': ts.strftime('%Y-%m-%d %H:%M:%S'),
                'measurement_time': ts.strftime('%H:%M:%S'),
                'measurement_type_concept_id': 5002,
                'operator_concept_id': 0,
                'value_as_number': row['bmi'],
                'value_as_concept_id': 0,
                'unit_concept_id': 9456,  # kg/m2
                'range_low': None,
                'range_high': None,
                'provider_id': 0,
                'visit_occurrence_id': 0,
                'visit_detail_id': 0,
                'measurement_source_value': 'bmi',
                'measurement_source_concept_id': 0,
                'unit_source_value': 'kg/m2',
                'value_source_value': None,
                'measurement_event_id': 0,
                'meas_event_field_concept_id': 0
            })
            self.measurement_id_counter += 1

            # Body Fat %
            measurement_rows.append({
                'measurement_id': self.measurement_id_counter,
                'person_id': person_id,
                'measurement_concept_id': 3038553,  # Body fat percent
                'measurement_date': ts.strftime('%Y-%m-%d'),
                'measurement_datetime': ts.strftime('%Y-%m-%d %H:%M:%S'),
                'measurement_time': ts.strftime('%H:%M:%S'),
                'measurement_type_concept_id': 5002,
                'operator_concept_id': 0,
                'value_as_number': row['body_fat_pct'],
                'value_as_concept_id': 0,
                'unit_concept_id': 8587,  # percent
                'range_low': None,
                'range_high': None,
                'provider_id': 0,
                'visit_occurrence_id': 0,
                'visit_detail_id': 0,
                'measurement_source_value': 'body_fat_percent',
                'measurement_source_concept_id': 0,
                'unit_source_value': '%',
                'value_source_value': None,
                'measurement_event_id': 0,
                'meas_event_field_concept_id': 0
            })
            self.measurement_id_counter += 1

        # Process ECG metrics
        print("Processing ECG measurements...")
        self.ecg_df['timestamp'] = pd.to_datetime(self.ecg_df['timestamp'])
        for _, row in self.ecg_df.iterrows():
            person_id = self.subject_to_person_id[row['subject_id']]
            ts = row['timestamp']
            measurement_rows.append({
                'measurement_id': self.measurement_id_counter,
                'person_id': person_id,
                'measurement_concept_id': 3027018,  # Heart rate from ECG
                'measurement_date': ts.strftime('%Y-%m-%d'),
                'measurement_datetime': ts.strftime('%Y-%m-%d %H:%M:%S'),
                'measurement_time': ts.strftime('%H:%M:%S'),
                'measurement_type_concept_id': 5002,
                'operator_concept_id': 0,
                'value_as_number': row['avg_hr'],
                'value_as_concept_id': 0,
                'unit_concept_id': 9366,  # bpm
                'range_low': None,
                'range_high': None,
                'provider_id': 0,
                'visit_occurrence_id': 0,
                'visit_detail_id': 0,
                'measurement_source_value': 'ecg_avg_heart_rate',
                'measurement_source_concept_id': 0,
                'unit_source_value': 'bpm',
                'value_source_value': None,
                'measurement_event_id': 0,
                'meas_event_field_concept_id': 0
            })
            self.measurement_id_counter += 1

        # Process Skin Temperature
        print("Processing skin temperature measurements...")
        self.temp_df['timestamp'] = pd.to_datetime(self.temp_df['timestamp'])
        for _, row in self.temp_df.iterrows():
            person_id = self.subject_to_person_id[row['subject_id']]
            ts = row['timestamp']
            measurement_rows.append({
                'measurement_id': self.measurement_id_counter,
                'person_id': person_id,
                'measurement_concept_id': 3020646,  # Body temperature
                'measurement_date': ts.strftime('%Y-%m-%d'),
                'measurement_datetime': ts.strftime('%Y-%m-%d %H:%M:%S'),
                'measurement_time': ts.strftime('%H:%M:%S'),
                'measurement_type_concept_id': 5002,
                'operator_concept_id': 0,
                'value_as_number': row['temp_celsius'],
                'value_as_concept_id': 0,
                'unit_concept_id': 9415,  # Celsius
                'range_low': None,
                'range_high': None,
                'provider_id': 0,
                'visit_occurrence_id': 0,
                'visit_detail_id': 0,
                'measurement_source_value': 'skin_temperature',
                'measurement_source_concept_id': 0,
                'unit_source_value': 'C',
                'value_source_value': None,
                'measurement_event_id': 0,
                'meas_event_field_concept_id': 0
            })
            self.measurement_id_counter += 1

        return pd.DataFrame(measurement_rows)

    def create_observation_table(self):
        """Create OBSERVATION table with sleep stages and activity types"""
        observation_rows = []

        # Sleep stages
        print("Processing sleep observations...")
        for _, row in self.sleep_df.iterrows():
            person_id = self.subject_to_person_id[row['subject_id']]
            date = row['date']

            sleep_stages = [
                ('Light sleep', row['light_min']),
                ('Deep sleep', row['deep_min']),
                ('REM sleep', row['rem_min']),
                ('Awake', row['awake_min'])
            ]

            for stage_name, duration_min in sleep_stages:
                observation_rows.append({
                    'observation_id': self.observation_id_counter,
                    'person_id': person_id,
                    'observation_concept_id': 4124458,  # Sleep observation
                    'observation_date': date,
                    'observation_datetime': f"{date} 00:00:00",
                    'observation_type_concept_id': 5002,
                    'value_as_number': duration_min,
                    'value_as_string': stage_name,
                    'value_as_concept_id': 0,
                    'qualifier_concept_id': 0,
                    'unit_concept_id': 9441,  # minute
                    'provider_id': 0,
                    'visit_occurrence_id': 0,
                    'visit_detail_id': 0,
                    'observation_source_value': f"sleep_stage_{stage_name.lower().replace(' ', '_')}",
                    'observation_source_concept_id': 0,
                    'unit_source_value': 'min',
                    'qualifier_source_value': None,
                    'observation_event_id': 0,
                    'obs_event_field_concept_id': 0
                })
                self.observation_id_counter += 1

        # Activity types from accelerometer
        print("Processing activity observations...")
        self.accel_df['timestamp'] = pd.to_datetime(self.accel_df['timestamp'])
        for _, row in self.accel_df.iterrows():
            person_id = self.subject_to_person_id[row['subject_id']]
            ts = row['timestamp']

            # Classify activity level based on activity count
            activity_count = row['activity_count']
            if activity_count < 1000:
                activity_level = 'Sedentary'
            elif activity_count < 3000:
                activity_level = 'Light activity'
            else:
                activity_level = 'Moderate activity'

            observation_rows.append({
                'observation_id': self.observation_id_counter,
                'person_id': person_id,
                'observation_concept_id': 4125666,  # Activity observation
                'observation_date': ts.strftime('%Y-%m-%d'),
                'observation_datetime': ts.strftime('%Y-%m-%d %H:%M:%S'),
                'observation_type_concept_id': 5002,
                'value_as_number': activity_count,
                'value_as_string': activity_level,
                'value_as_concept_id': 0,
                'qualifier_concept_id': 0,
                'unit_concept_id': 8490,  # count
                'provider_id': 0,
                'visit_occurrence_id': 0,
                'visit_detail_id': 0,
                'observation_source_value': 'activity_count',
                'observation_source_concept_id': 0,
                'unit_source_value': 'count',
                'qualifier_source_value': None,
                'observation_event_id': 0,
                'obs_event_field_concept_id': 0
            })
            self.observation_id_counter += 1

        return pd.DataFrame(observation_rows)

    def create_note_table(self):
        """Create NOTE table for ECG waveform references"""
        note_rows = []

        print("Processing ECG notes...")
        self.ecg_df['timestamp'] = pd.to_datetime(self.ecg_df['timestamp'])
        for _, row in self.ecg_df.iterrows():
            person_id = self.subject_to_person_id[row['subject_id']]
            ts = row['timestamp']

            note_rows.append({
                'note_id': self.note_id_counter,
                'person_id': person_id,
                'note_event_id': self.note_id_counter,
                'note_event_field_concept_id': 0,
                'note_date': ts.strftime('%Y-%m-%d'),
                'note_datetime': ts.strftime('%Y-%m-%d %H:%M:%S'),
                'note_type_concept_id': 44803744,  # ECG note
                'note_class_concept_id': 0,
                'note_title': f"ECG Recording - {row['classification']}",
                'note_text': f"ECG recording classified as {row['classification']}. Average heart rate: {row['avg_hr']} bpm. Duration: {row['duration_sec']} seconds.",
                'encoding_concept_id': 0,
                'language_concept_id': 4188701,  # English
                'provider_id': 0,
                'visit_occurrence_id': 0,
                'visit_detail_id': 0,
                'note_source_value': 'ecg_waveform',
                'note_nlp_source_value': None
            })
            self.note_id_counter += 1

        return pd.DataFrame(note_rows)

    def create_cdm_source_table(self):
        """Create CDM_SOURCE table with study metadata"""
        cdm_source = pd.DataFrame([{
            'cdm_source_name': 'Samsung Health Stack ETL',
            'cdm_source_abbreviation': 'SAMSUNG_HEALTH',
            'cdm_holder': 'Research Institution',
            'source_description': 'Synthetic Samsung Health wearable data transformed to OMOP CDM v5.4',
            'source_documentation_reference': 'https://ohdsi.github.io/CommonDataModel/',
            'cdm_etl_reference': 'Samsung Health Stack to OMOP ETL Pipeline',
            'source_release_date': datetime.now().strftime('%Y-%m-%d'),
            'cdm_release_date': datetime.now().strftime('%Y-%m-%d'),
            'cdm_version': '5.4',
            'vocabulary_version': '2024-01-01'
        }])

        return cdm_source

    def create_fact_relationship_table(self):
        """Create FACT_RELATIONSHIP table linking devices to measurements"""
        fact_relationship_rows = []

        # Link devices to measurements
        for subject_id, device_id in self.device_exposure_map.items():
            person_id = self.subject_to_person_id[subject_id]

            # Get measurement count for this person
            fact_relationship_rows.append({
                'fact_id_1': device_id,
                'fact_id_2': person_id,
                'relationship_concept_id': 32809,  # Device used for measurement
                'domain_concept_id_1': 19,  # Device exposure
                'domain_concept_id_2': 1  # Person
            })

        return pd.DataFrame(fact_relationship_rows)

    def run_pipeline(self):
        """Execute the full ETL pipeline"""
        print("Starting OMOP CDM ETL Pipeline...\n")

        print("Creating PERSON table...")
        person_df = self.create_person_table()
        person_df.to_csv(os.path.join(RESULTS_DIR, 'person.csv'), index=False)
        print(f"Created {len(person_df)} persons\n")

        print("Creating OBSERVATION_PERIOD table...")
        obs_period_df = self.create_observation_period_table()
        obs_period_df.to_csv(os.path.join(RESULTS_DIR, 'observation_period.csv'), index=False)
        print(f"Created {len(obs_period_df)} observation periods\n")

        print("Creating DEVICE_EXPOSURE table...")
        device_df = self.create_device_exposure_table()
        device_df.to_csv(os.path.join(RESULTS_DIR, 'device_exposure.csv'), index=False)
        print(f"Created {len(device_df)} device exposures\n")

        print("Creating VISIT_OCCURRENCE table...")
        visit_df = self.create_visit_occurrence_table()
        visit_df.to_csv(os.path.join(RESULTS_DIR, 'visit_occurrence.csv'), index=False)
        print(f"Created {len(visit_df)} visits\n")

        print("Creating MEASUREMENT table...")
        measurement_df = self.create_measurement_table()
        measurement_df.to_csv(os.path.join(RESULTS_DIR, 'measurement.csv'), index=False)
        print(f"Created {len(measurement_df)} measurements\n")

        print("Creating OBSERVATION table...")
        observation_df = self.create_observation_table()
        observation_df.to_csv(os.path.join(RESULTS_DIR, 'observation.csv'), index=False)
        print(f"Created {len(observation_df)} observations\n")

        print("Creating NOTE table...")
        note_df = self.create_note_table()
        note_df.to_csv(os.path.join(RESULTS_DIR, 'note.csv'), index=False)
        print(f"Created {len(note_df)} notes\n")

        print("Creating CDM_SOURCE table...")
        cdm_source_df = self.create_cdm_source_table()
        cdm_source_df.to_csv(os.path.join(RESULTS_DIR, 'cdm_source.csv'), index=False)
        print(f"Created CDM_SOURCE metadata\n")

        print("Creating FACT_RELATIONSHIP table...")
        fact_relationship_df = self.create_fact_relationship_table()
        fact_relationship_df.to_csv(os.path.join(RESULTS_DIR, 'fact_relationship.csv'), index=False)
        print(f"Created {len(fact_relationship_df)} fact relationships\n")

        # Print summary statistics
        self.print_summary(person_df, measurement_df, observation_df)

    def print_summary(self, person_df, measurement_df, observation_df):
        """Print summary statistics"""
        print("=" * 60)
        print("ETL PIPELINE SUMMARY STATISTICS")
        print("=" * 60)
        print(f"Total Persons: {len(person_df)}")
        print(f"Total Measurements: {len(measurement_df)}")
        print(f"Total Observations: {len(observation_df)}")
        print(f"\nMeasurement Types:")
        print(f"  Heart Rate Records: {len(measurement_df[measurement_df['measurement_source_value'].str.contains('heart_rate', na=False)])}")
        print(f"  SpO2 Records: {len(measurement_df[measurement_df['measurement_source_value'].str.contains('spo2', na=False)])}")
        print(f"  Step Records: {len(measurement_df[measurement_df['measurement_source_value'].str.contains('steps', na=False)])}")
        print(f"  Blood Pressure Records: {len(measurement_df[measurement_df['measurement_source_value'].str.contains('blood_pressure', na=False)])}")
        print(f"  Weight Records: {len(measurement_df[measurement_df['measurement_source_value'].str.contains('weight', na=False)])}")
        print(f"  Temperature Records: {len(measurement_df[measurement_df['measurement_source_value'].str.contains('temperature', na=False)])}")
        print(f"\nObservation Types:")
        print(f"  Sleep Stage Observations: {len(observation_df[observation_df['observation_source_value'].str.contains('sleep', na=False)])}")
        print(f"  Activity Observations: {len(observation_df[observation_df['observation_source_value'].str.contains('activity', na=False)])}")
        print(f"\nOutput Directory: {RESULTS_DIR}")
        print("=" * 60)

def main():
    etl = OmopETL()
    etl.run_pipeline()
    print("\nETL Pipeline completed successfully!")

if __name__ == "__main__":
    main()
