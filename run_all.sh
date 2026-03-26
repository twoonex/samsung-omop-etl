#!/bin/bash
# Samsung Health Stack to OMOP CDM ETL - Full Pipeline
# Usage: bash run_all.sh

set -e

echo "============================================"
echo "Samsung Health Stack → OMOP CDM ETL Pipeline"
echo "============================================"
echo ""

# Install dependencies
echo "[0/4] Installing dependencies..."
pip install -r requirements.txt -q
echo "      Done."
echo ""

# Step 1: Generate synthetic data
echo "[1/4] Generating synthetic Samsung Health Stack data..."
python src/synthetic_data_generator.py
echo "      Done. Source data saved to data/"
echo ""

# Step 2: Export vocabulary mapping specification
echo "[2/4] Exporting vocabulary mapping specification..."
python src/vocabulary_mapping.py
echo "      Done. Mapping spec saved to results/"
echo ""

# Step 3: Run ETL pipeline
echo "[3/4] Running ETL pipeline (source → OMOP CDM)..."
python src/etl_pipeline.py
echo "      Done. OMOP CDM tables saved to results/"
echo ""

# Step 4: Run Data Quality Dashboard
echo "[4/4] Running Data Quality Dashboard validation..."
python src/data_quality_dashboard.py
echo "      Done. DQD results saved to results/"
echo ""

echo "============================================"
echo "Pipeline complete! Check results/ for output."
echo "============================================"
