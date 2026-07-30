"""
run_pipeline.py — Field Rep Performance & Territory Analysis
=============================================================

Single entry point for the entire analytics pipeline.
Run this script to execute all steps in order:

    1. Data Preparation  → Load CSV, normalize, inject issues, create SQLite DB
    2. SQL Queries        → Execute all 5 analytical queries against the DB
    3. Python Analysis    → Rolling averages, correlation, outlier detection
    4. Visualizations     → Generate 3 publication-quality charts
    5. Summary            → Auto-generate the findings report

Usage:
    python run_pipeline.py

All outputs are written to the `output/` directory.
The SQLite database is created as `field_ops.db` in the project root.

Author: Aryan
Date: July 2026
"""

import os
import sys
import time


def ensure_output_dir():
    """Create the output directory if it doesn't exist."""
    os.makedirs("output", exist_ok=True)
    print("✓ Output directory ready")


def step_banner(step_num, title):
    """Print a formatted step banner for pipeline progress tracking."""
    print(f"\n{'='*60}")
    print(f"  STEP {step_num}: {title}")
    print(f"{'='*60}\n")


def run_pipeline():
    """
    Execute the full analytics pipeline end-to-end.
    
    This function orchestrates all project components in the correct
    dependency order. Each step is timed for performance verification
    (NFR: full pipeline runs in under a minute on a laptop).
    """
    pipeline_start = time.time()
    
    print("+----------------------------------------------------------+")
    print("|   PharmaPulse Analytics Pipeline                         |")
    print("|   -------------------------------------------------------  |")
    print("|   Simulating Field Excellence Operations Reporting        |")
    print("+----------------------------------------------------------+")
    
    ensure_output_dir()

    # ─────────────────────────────────────────────────────────────
    # STEP 1: Data Preparation
    # Load raw CSV → normalize into 4 tables → inject quality 
    # issues → load into SQLite database
    # ─────────────────────────────────────────────────────────────
    step_banner(1, "DATA PREPARATION")
    t0 = time.time()
    
    try:
        from data_preparation import main as prepare_data
        prepare_data()
        analysis_results = None  # will be populated in step 2
        print(f"\n  ⏱  Completed in {time.time() - t0:.1f}s")
    except Exception as e:
        print(f"  ✗ Data preparation failed: {e}")
        sys.exit(1)

    # ─────────────────────────────────────────────────────────────
    # STEP 2: Python Analysis
    # Execute SQL queries → rolling averages → correlation → 
    # outlier detection → data quality report
    # ─────────────────────────────────────────────────────────────
    step_banner(2, "ANALYSIS")
    t0 = time.time()
    
    try:
        from analysis import run_analysis
        analysis_results = run_analysis()
        print(f"\n  ⏱  Completed in {time.time() - t0:.1f}s")
    except Exception as e:
        print(f"  ✗ Analysis failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

    # ─────────────────────────────────────────────────────────────
    # STEP 3: Visualizations
    # Generate 3 publication-quality charts from analysis results
    # ─────────────────────────────────────────────────────────────
    step_banner(3, "VISUALIZATIONS")
    t0 = time.time()
    
    try:
        from visualizations import main as create_charts
        create_charts()  # loads its own data from analysis module
        print(f"\n  ⏱  Completed in {time.time() - t0:.1f}s")
    except Exception as e:
        print(f"  ✗ Visualization failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

    # ─────────────────────────────────────────────────────────────
    # STEP 4: Summary Report
    # Auto-generate the 1-page findings report from analysis data
    # ─────────────────────────────────────────────────────────────
    step_banner(4, "SUMMARY REPORT")
    t0 = time.time()
    
    try:
        from summary_generator import generate_summary
        generate_summary()  # loads its own data from analysis module
        print(f"\n  ⏱  Completed in {time.time() - t0:.1f}s")
    except Exception as e:
        print(f"  ✗ Summary generation failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

    # ─────────────────────────────────────────────────────────────
    # DONE
    # ─────────────────────────────────────────────────────────────
    total_time = time.time() - pipeline_start
    
    print(f"\n{'='*60}")
    print(f"  ✓ PIPELINE COMPLETE — {total_time:.1f}s total")
    print(f"{'='*60}")
    print(f"\n  Outputs generated:")
    print(f"  ├── field_ops.db                    (SQLite database)")
    print(f"  ├── output/rolling_attainment.csv   (trend analysis)")
    print(f"  ├── output/activity_sales_corr.csv  (correlation data)")
    print(f"  ├── output/outliers.csv             (flagged outliers)")
    print(f"  ├── output/data_quality_report.csv  (quality checks)")
    print(f"  ├── output/attainment_by_region.png (bar chart)")
    print(f"  ├── output/attainment_trend.png     (line chart)")
    print(f"  ├── output/activity_vs_sales.png    (scatter plot)")
    print(f"  └── output/summary.md               (findings report)")
    print()


if __name__ == "__main__":
    run_pipeline()
