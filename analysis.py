import sqlite3
import pandas as pd
import numpy as np
import os

def create_output_dir():
    """Create output directory if it doesn't exist."""
    os.makedirs('output', exist_ok=True)

def load_query(filename):
    """Load SQL query from the sql/ directory."""
    filepath = os.path.join('sql', filename)
    with open(filepath, 'r') as f:
        return f.read()

def run_analysis(db_path='field_ops.db'):
    """
    Run the full analysis pipeline:
    - 3-Month Rolling Average of Attainment
    - Activity vs Sales Correlation
    - Outlier Detection (IQR Method)
    - Data Quality Summary
    
    Returns a dict of all DataFrames and computed metrics.
    """
    create_output_dir()
    conn = sqlite3.connect(db_path)
    
    results = {}
    
    # A. 3-Month Rolling Average of Attainment
    q1 = load_query('q1_target_attainment.sql')
    df_q1 = pd.read_sql_query(q1, conn)
    
    df_q1 = df_q1.sort_values(by=['rep_id', 'month'])
    df_q1['rolling_attainment'] = df_q1.groupby('rep_id')['attainment_pct'].transform(lambda x: x.rolling(3).mean())
    df_q1.to_csv('output/rolling_attainment.csv', index=False)
    results['rolling_attainment'] = df_q1
    
    # B. Activity vs Sales Correlation
    q2 = load_query('q2_activity_volume.sql')
    df_act = pd.read_sql_query(q2, conn)
    
    df_sales = pd.read_sql_query("SELECT rep_id, month, actual_sales FROM sales", conn)
    df_merged = pd.merge(df_act, df_sales, on=['rep_id', 'month'])
    
    corr = df_merged['visit_count'].corr(df_merged['actual_sales'])
    print(f"Correlation between visit_count and actual_sales: {corr:.4f}")
    df_merged.to_csv('output/activity_sales_corr.csv', index=False)
    results['activity_sales_corr'] = df_merged
    results['correlation'] = corr
    
    # C. Outlier Detection (IQR Method)
    def get_outliers(df, col):
        Q1 = df[col].quantile(0.25)
        Q3 = df[col].quantile(0.75)
        IQR = Q3 - Q1
        lower = Q1 - 1.5 * IQR
        upper = Q3 + 1.5 * IQR
        return df[(df[col] < lower) | (df[col] > upper)]
        
    outliers_attainment = get_outliers(df_q1, 'attainment_pct')
    outliers_activity = get_outliers(df_merged, 'visit_count')
    
    outliers_att_df = outliers_attainment.copy()
    outliers_att_df['outlier_type'] = 'attainment'
    
    outliers_act_df = outliers_activity.copy()
    outliers_act_df['outlier_type'] = 'activity'
    
    outliers = pd.concat([outliers_att_df, outliers_act_df], ignore_index=True)
    outliers.to_csv('output/outliers.csv', index=False)
    results['outliers'] = outliers
    
    # D. Data Quality Summary
    q5 = load_query('q5_data_quality.sql')
    df_q5 = pd.read_sql_query(q5, conn)
    print("\nData Quality Report:")
    print(df_q5.to_string())
    df_q5.to_csv('output/data_quality_report.csv', index=False)
    results['data_quality'] = df_q5
    
    # Fetch reps for downstream
    reps_df = pd.read_sql_query("SELECT * FROM reps", conn)
    results['reps'] = reps_df
    
    conn.close()
    return results

if __name__ == '__main__':
    run_analysis()
