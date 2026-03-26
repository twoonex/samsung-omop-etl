"""
Synthetic Data Generator for Samsung Health Stack
Generates realistic health data for 50 participants over 30 days
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta
import os

# Set random seed for reproducibility
np.random.seed(42)

# Configuration
N_SUBJECTS = 50
N_DAYS = 30
DATA_DIR = "/sessions/inspiring-relaxed-carson/mnt/ph.d/samsung_omop_etl/data/"

# Create data directory if it doesn't exist
os.makedirs(DATA_DIR, exist_ok=True)

def generate_subjects():
    """Generate subject demographics"""
    subjects = []
    for i in range(N_SUBJECTS):
        subject_id = i + 1
        age = np.random.randint(25, 75)
        gender = np.random.choice(['M', 'F'])
        enrollment_date = datetime(2024, 1, 1) + timedelta(days=np.random.randint(0, 5))
        device_models = ['Galaxy Watch 6', 'Galaxy Watch 5 Pro', 'Galaxy Watch 4', 'Galaxy Watch 6 Classic']
        device_model = np.random.choice(device_models)

        subjects.append({
            'id': subject_id,
            'age': age,
            'gender': gender,
            'enrollment_date': enrollment_date.strftime('%Y-%m-%d'),
            'device_model': device_model
        })

    df = pd.DataFrame(subjects)
    df.to_csv(os.path.join(DATA_DIR, 'source_subjects.csv'), index=False)
    print(f"Generated {len(df)} subjects")
    return df

def generate_heart_rate(subjects_df):
    """Generate heart rate data (4 readings per hour)"""
    heart_rates = []
    base_date = datetime(2024, 1, 1)

    for _, subject in subjects_df.iterrows():
        subject_id = subject['id']
        enrollment_date = datetime.strptime(subject['enrollment_date'], '%Y-%m-%d')

        for day in range(N_DAYS):
            current_date = enrollment_date + timedelta(days=day)

            for hour in range(24):
                # Circadian pattern: lower at night (2-4am), higher during day
                hour_factor = np.sin((hour - 2) * np.pi / 24)
                base_hr = 75 + (hour_factor * 15)

                # Add individual variation and noise
                for minute in [0, 15, 30, 45]:
                    timestamp = current_date.replace(hour=hour, minute=minute)
                    # Add some variability
                    hr = base_hr + np.random.normal(0, 3)
                    hr = max(50, min(150, hr))  # Clamp between realistic values

                    heart_rates.append({
                        'subject_id': subject_id,
                        'timestamp': timestamp.strftime('%Y-%m-%d %H:%M:%S'),
                        'value_bpm': round(hr, 1)
                    })

    df = pd.DataFrame(heart_rates)
    df.to_csv(os.path.join(DATA_DIR, 'source_heart_rate.csv'), index=False)
    print(f"Generated {len(df)} heart rate measurements")
    return df

def generate_spo2(subjects_df):
    """Generate SpO2 data"""
    spo2_data = []

    for _, subject in subjects_df.iterrows():
        subject_id = subject['id']
        enrollment_date = datetime.strptime(subject['enrollment_date'], '%Y-%m-%d')

        for day in range(N_DAYS):
            current_date = enrollment_date + timedelta(days=day)

            # 1-2 readings per day per subject
            n_readings = np.random.randint(1, 3)
            for _ in range(n_readings):
                hour = np.random.randint(0, 24)
                minute = np.random.randint(0, 60)
                timestamp = current_date.replace(hour=hour, minute=minute)

                # Most readings 98-100%, occasional dips to 95-97%
                if np.random.rand() < 0.1:
                    spo2 = np.random.normal(96, 1)
                else:
                    spo2 = np.random.normal(99, 0.5)
                spo2 = np.clip(spo2, 95, 100)

                spo2_data.append({
                    'subject_id': subject_id,
                    'timestamp': timestamp.strftime('%Y-%m-%d %H:%M:%S'),
                    'value_percent': round(spo2, 1)
                })

    df = pd.DataFrame(spo2_data)
    df.to_csv(os.path.join(DATA_DIR, 'source_spo2.csv'), index=False)
    print(f"Generated {len(df)} SpO2 measurements")
    return df

def generate_steps(subjects_df):
    """Generate step count data (hourly)"""
    steps_data = []

    for _, subject in subjects_df.iterrows():
        subject_id = subject['id']
        enrollment_date = datetime.strptime(subject['enrollment_date'], '%Y-%m-%d')

        for day in range(N_DAYS):
            current_date = enrollment_date + timedelta(days=day)

            for hour in range(24):
                # More steps during day (6am-10pm), fewer at night
                if 6 <= hour < 22:
                    base_steps = np.random.randint(200, 800)
                else:
                    base_steps = np.random.randint(0, 100)

                timestamp = current_date.replace(hour=hour, minute=0)

                steps_data.append({
                    'subject_id': subject_id,
                    'timestamp': timestamp.strftime('%Y-%m-%d %H:%M:%S'),
                    'count': base_steps
                })

    df = pd.DataFrame(steps_data)
    df.to_csv(os.path.join(DATA_DIR, 'source_steps.csv'), index=False)
    print(f"Generated {len(df)} step measurements")
    return df

def generate_sleep(subjects_df):
    """Generate sleep session data"""
    sleep_data = []

    for _, subject in subjects_df.iterrows():
        subject_id = subject['id']
        enrollment_date = datetime.strptime(subject['enrollment_date'], '%Y-%m-%d')

        for day in range(N_DAYS):
            current_date = enrollment_date + timedelta(days=day)

            # 70% chance of sleep data per night
            if np.random.rand() < 0.7:
                sleep_start_hour = np.random.randint(22, 24) if np.random.rand() < 0.5 else np.random.randint(0, 2)
                sleep_start = current_date.replace(hour=sleep_start_hour, minute=np.random.randint(0, 60))

                # Sleep duration: 6-9 hours
                sleep_duration = np.random.randint(360, 540)
                sleep_end = sleep_start + timedelta(minutes=sleep_duration)
                total_hours = sleep_duration / 60

                # Sleep stage breakdown
                light_pct = np.random.uniform(0.45, 0.65)
                deep_pct = np.random.uniform(0.10, 0.25)
                rem_pct = np.random.uniform(0.15, 0.30)
                awake_pct = 1 - (light_pct + deep_pct + rem_pct)

                light_min = int(total_hours * 60 * light_pct)
                deep_min = int(total_hours * 60 * deep_pct)
                rem_min = int(total_hours * 60 * rem_pct)
                awake_min = int(sleep_duration - light_min - deep_min - rem_min)

                sleep_data.append({
                    'subject_id': subject_id,
                    'date': current_date.strftime('%Y-%m-%d'),
                    'total_hours': round(total_hours, 2),
                    'light_min': light_min,
                    'deep_min': deep_min,
                    'rem_min': rem_min,
                    'awake_min': awake_min,
                    'sleep_start': sleep_start.strftime('%Y-%m-%d %H:%M:%S'),
                    'sleep_end': sleep_end.strftime('%Y-%m-%d %H:%M:%S')
                })

    df = pd.DataFrame(sleep_data)
    df.to_csv(os.path.join(DATA_DIR, 'source_sleep.csv'), index=False)
    print(f"Generated {len(df)} sleep sessions")
    return df

def generate_blood_pressure(subjects_df):
    """Generate blood pressure data"""
    bp_data = []

    for _, subject in subjects_df.iterrows():
        subject_id = subject['id']
        enrollment_date = datetime.strptime(subject['enrollment_date'], '%Y-%m-%d')

        # Generate baseline BP for this subject
        baseline_systolic = np.random.randint(110, 140)
        baseline_diastolic = np.random.randint(70, 90)

        for day in range(N_DAYS):
            current_date = enrollment_date + timedelta(days=day)

            # 2-3 readings per week
            if np.random.rand() < 0.4:
                hour = np.random.randint(7, 22)
                minute = np.random.randint(0, 60)
                timestamp = current_date.replace(hour=hour, minute=minute)

                systolic = baseline_systolic + np.random.normal(0, 5)
                diastolic = baseline_diastolic + np.random.normal(0, 3)

                bp_data.append({
                    'subject_id': subject_id,
                    'timestamp': timestamp.strftime('%Y-%m-%d %H:%M:%S'),
                    'systolic': int(systolic),
                    'diastolic': int(diastolic)
                })

    df = pd.DataFrame(bp_data)
    df.to_csv(os.path.join(DATA_DIR, 'source_blood_pressure.csv'), index=False)
    print(f"Generated {len(df)} blood pressure measurements")
    return df

def generate_weight(subjects_df):
    """Generate body weight data"""
    weight_data = []

    for _, subject in subjects_df.iterrows():
        subject_id = subject['id']
        enrollment_date = datetime.strptime(subject['enrollment_date'], '%Y-%m-%d')

        # Generate baseline weight for this subject
        baseline_weight = np.random.uniform(50, 100)
        height_m = np.random.uniform(1.50, 1.95)

        for day in range(N_DAYS):
            current_date = enrollment_date + timedelta(days=day)

            # 1-2 readings per week
            if np.random.rand() < 0.3:
                hour = np.random.randint(6, 10)
                timestamp = current_date.replace(hour=hour, minute=np.random.randint(0, 60))

                # Weight varies slightly day to day
                weight = baseline_weight + np.random.normal(0, 0.5)
                weight = max(weight * 0.95, min(weight * 1.05, weight))

                bmi = weight / (height_m ** 2)
                body_fat_pct = 20 + np.random.uniform(-5, 5)

                weight_data.append({
                    'subject_id': subject_id,
                    'timestamp': timestamp.strftime('%Y-%m-%d %H:%M:%S'),
                    'weight_kg': round(weight, 2),
                    'bmi': round(bmi, 2),
                    'body_fat_pct': round(body_fat_pct, 1)
                })

    df = pd.DataFrame(weight_data)
    df.to_csv(os.path.join(DATA_DIR, 'source_weight.csv'), index=False)
    print(f"Generated {len(df)} weight measurements")
    return df

def generate_ecg(subjects_df):
    """Generate ECG event data"""
    ecg_data = []

    for _, subject in subjects_df.iterrows():
        subject_id = subject['id']
        enrollment_date = datetime.strptime(subject['enrollment_date'], '%Y-%m-%d')

        for day in range(N_DAYS):
            current_date = enrollment_date + timedelta(days=day)

            # 5% chance of ECG recording per day
            if np.random.rand() < 0.05:
                hour = np.random.randint(7, 22)
                minute = np.random.randint(0, 60)
                timestamp = current_date.replace(hour=hour, minute=minute)

                avg_hr = np.random.randint(60, 100)
                classifications = ['normal', 'normal', 'normal', 'normal', 'irregular']
                classification = np.random.choice(classifications)
                duration_sec = np.random.randint(30, 120)

                ecg_data.append({
                    'subject_id': subject_id,
                    'timestamp': timestamp.strftime('%Y-%m-%d %H:%M:%S'),
                    'avg_hr': avg_hr,
                    'classification': classification,
                    'duration_sec': duration_sec
                })

    df = pd.DataFrame(ecg_data)
    df.to_csv(os.path.join(DATA_DIR, 'source_ecg.csv'), index=False)
    print(f"Generated {len(df)} ECG events")
    return df

def generate_accelerometer(subjects_df):
    """Generate accelerometer summary data"""
    accel_data = []

    for _, subject in subjects_df.iterrows():
        subject_id = subject['id']
        enrollment_date = datetime.strptime(subject['enrollment_date'], '%Y-%m-%d')

        for day in range(N_DAYS):
            current_date = enrollment_date + timedelta(days=day)

            for hour in range(24):
                # Activity counts correlate with steps/time of day
                if 6 <= hour < 22:
                    base_activity = np.random.randint(1000, 5000)
                else:
                    base_activity = np.random.randint(100, 500)

                timestamp = current_date.replace(hour=hour, minute=0)
                epoch_seconds = 3600

                accel_data.append({
                    'subject_id': subject_id,
                    'timestamp': timestamp.strftime('%Y-%m-%d %H:%M:%S'),
                    'activity_count': base_activity,
                    'epoch_seconds': epoch_seconds
                })

    df = pd.DataFrame(accel_data)
    df.to_csv(os.path.join(DATA_DIR, 'source_accelerometer.csv'), index=False)
    print(f"Generated {len(df)} accelerometer measurements")
    return df

def generate_skin_temperature(subjects_df):
    """Generate skin temperature data"""
    temp_data = []

    for _, subject in subjects_df.iterrows():
        subject_id = subject['id']
        enrollment_date = datetime.strptime(subject['enrollment_date'], '%Y-%m-%d')

        for day in range(N_DAYS):
            current_date = enrollment_date + timedelta(days=day)

            for hour in range(24):
                # Slight circadian variation (lower at night, higher during day)
                hour_factor = np.cos((hour - 12) * np.pi / 24)
                base_temp = 36.5 + (hour_factor * 0.4)

                # 2-4 readings per hour
                n_readings = np.random.randint(2, 5)
                for _ in range(n_readings):
                    minute = np.random.randint(0, 60)
                    timestamp = current_date.replace(hour=hour, minute=minute)

                    temp = base_temp + np.random.normal(0, 0.2)
                    temp = np.clip(temp, 35.0, 37.5)

                    temp_data.append({
                        'subject_id': subject_id,
                        'timestamp': timestamp.strftime('%Y-%m-%d %H:%M:%S'),
                        'temp_celsius': round(temp, 2)
                    })

    df = pd.DataFrame(temp_data)
    df.to_csv(os.path.join(DATA_DIR, 'source_skin_temp.csv'), index=False)
    print(f"Generated {len(df)} skin temperature measurements")
    return df

def main():
    """Generate all synthetic data"""
    print("Starting synthetic data generation...")
    print(f"Configuration: {N_SUBJECTS} subjects, {N_DAYS} days")
    print(f"Output directory: {DATA_DIR}\n")

    subjects_df = generate_subjects()
    generate_heart_rate(subjects_df)
    generate_spo2(subjects_df)
    generate_steps(subjects_df)
    generate_sleep(subjects_df)
    generate_blood_pressure(subjects_df)
    generate_weight(subjects_df)
    generate_ecg(subjects_df)
    generate_accelerometer(subjects_df)
    generate_skin_temperature(subjects_df)

    print("\nSynthetic data generation complete!")

if __name__ == "__main__":
    main()
