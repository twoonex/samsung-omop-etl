# Samsung Health Stack to OMOP CDM ETL Framework

An open-source ETL (Extract-Transform-Load) framework for transforming Samsung Health Research Stack wearable data into OMOP Common Data Model (CDM) v5.4.

**Associated Publication:** *Design and Evaluation of an ETL Framework for Transforming Samsung Health Stack Wearable Data into the OMOP Common Data Model: Development and Usability Study* (Submitted to JMIR Medical Informatics)

## Overview

This repository contains the complete, reproducible implementation of an ETL framework that maps 10 wearable health data types from Samsung Health Stack to OMOP CDM v5.4 standardized tables.

### Key Results
| Metric | Value |
|--------|-------|
| Source records | 328,537 |
| OMOP output records | 334,794 |
| DQD overall pass rate | 93.8% (30/32 checks) |
| Completeness | 100% (14/14) |
| Conformance | 83.3% (5/6) |
| Plausibility | 90.0% (9/10) |
| Data type coverage | 100% (10/10 types) |
| Standard vocabulary coverage | 100% |

## Repository Structure

```
samsung-omop-etl/
├── src/
│   ├── vocabulary_mapping.py        # LOINC/SNOMED CT vocabulary mapping specification
│   ├── synthetic_data_generator.py  # Synthetic data generator (50 participants, 30 days)
│   ├── etl_pipeline.py              # Main ETL pipeline (Samsung Health Stack → OMOP CDM)
│   └── data_quality_dashboard.py    # OHDSI-style Data Quality Dashboard validation
├── data/                            # Generated source data (run Step 1 to populate)
├── results/                         # OMOP CDM output + validation results
│   ├── vocabulary_mapping_specification.xlsx
│   ├── dqd_results.csv
│   └── dqd_summary.json
├── docs/                            # Documentation
│   └── mapping_specification.md
├── requirements.txt
├── run_all.sh                       # One-command full pipeline execution
├── LICENSE
└── README.md
```

## Quick Start

### Prerequisites
- Python 3.8+
- pip

### Installation
```bash
git clone https://github.com/PJTHealthStack/samsung-omop-etl.git
cd samsung-omop-etl
pip install -r requirements.txt
```

### Run Full Pipeline
```bash
# One command to run everything (generate data → ETL → validate)
bash run_all.sh
```

### Or Run Step by Step
```bash
# Step 1: Generate synthetic Samsung Health Stack data
python src/synthetic_data_generator.py

# Step 2: Export vocabulary mapping specification
python src/vocabulary_mapping.py

# Step 3: Run ETL pipeline (source → OMOP CDM)
python src/etl_pipeline.py

# Step 4: Run Data Quality Dashboard validation
python src/data_quality_dashboard.py
```

## Supported Data Types

| Samsung Health Data Type | OMOP CDM Table | Standard Vocabulary | Concept Code |
|-------------------------|----------------|--------------------:|-------------|
| Heart Rate (BPM) | Measurement | LOINC | 8867-4 |
| SpO2 (%) | Measurement | LOINC | 59408-5 |
| ECG | Measurement + Note | LOINC | 34534-8 |
| Steps | Measurement | LOINC | 55423-8 |
| Sleep (stages, duration) | Observation | LOINC | 41393-7 |
| Blood Pressure | Measurement | LOINC | 8480-6 / 8462-4 |
| Body Weight | Measurement | LOINC | 3141-9 |
| BMI | Measurement | LOINC | 39156-5 |
| Body Fat (%) | Measurement | LOINC | 41982-0 |
| Skin Temperature | Measurement | LOINC | 8328-7 |

## OMOP CDM Tables Generated

- **PERSON** — Participant demographics
- **OBSERVATION_PERIOD** — Study enrollment periods
- **VISIT_OCCURRENCE** — Daily wearable wearing sessions
- **DEVICE_EXPOSURE** — Galaxy Watch / Galaxy Ring metadata
- **MEASUREMENT** — Quantitative health metrics (HR, SpO2, BP, weight, etc.)
- **OBSERVATION** — Categorical data (sleep stages, activity types)
- **NOTE** — ECG waveform references (dual-layer strategy)
- **CDM_SOURCE** — Study metadata
- **FACT_RELATIONSHIP** — Device-to-measurement links

## High-Frequency Data Strategy

Wearable sensors generate data at frequencies up to 500Hz (ECG), which cannot be stored row-per-sample in OMOP Measurement tables. We implement a **dual-layer strategy**:

1. **Summary Layer**: Aggregated statistics (mean, min, max, std) stored in Measurement table
2. **Raw Reference Layer**: Pointers to original waveform files stored in Note table

This preserves OMOP CDM compliance while maintaining access to raw sensor data.

## Reproducibility

All results can be fully reproduced:
- Synthetic data uses `numpy.random.seed(42)` for deterministic generation
- All mapping rules are codified in `vocabulary_mapping.py`
- DQD validation is automated in `data_quality_dashboard.py`

## Citation

If you use this framework in your research, please cite:

```bibtex
@article{samsung_omop_etl_2026,
  title={Design and Evaluation of an ETL Framework for Transforming Samsung Health Stack Wearable Data into the OMOP Common Data Model: Development and Usability Study},
  author={[Authors]},
  journal={JMIR Medical Informatics},
  year={2026},
  note={Submitted}
}
```

## License

This project is licensed under the Apache License 2.0 - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- [OHDSI](https://ohdsi.org/) for OMOP CDM and open-source tools
- [Samsung Health Research Stack](https://developer.samsung.com/health/research) for the open-source research platform
- OHDSI PGHD Working Group for ongoing wearable data standardization efforts
