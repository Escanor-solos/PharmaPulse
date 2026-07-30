import pandas as pd
import numpy as np
import sqlite3
import hashlib
import os

def load_data(file_path: str) -> pd.DataFrame:
    """
    Loads the raw pharmaceutical sales dataset.
    
    Args:
        file_path (str): The path to the CSV file.
        
    Returns:
        pd.DataFrame: The loaded raw dataset.
    """
    print(f"Loading data from {file_path}...")
    df = pd.read_csv(file_path)
    # Ensure sales column exists. If only Price and Quantity exist, compute Sales.
    if 'Sales' not in df.columns and 'Price' in df.columns and 'Quantity' in df.columns:
        df['Sales'] = df['Price'] * df['Quantity']
    return df

def build_reps_table(df: pd.DataFrame) -> pd.DataFrame:
    """
    Extracts unique sales representatives and their organizational hierarchy.
    Assigns a sequential rep_id to each unique representative.
    
    Args:
        df (pd.DataFrame): Raw dataset.
        
    Returns:
        pd.DataFrame: A normalized reps table.
    """
    print("Building 'reps' table...")
    # Extract unique combinations of Rep, Manager, and Team
    reps = df[['Name of Sales Rep', 'Manager', 'Sales Team']].drop_duplicates().reset_index(drop=True)
    reps['rep_id'] = reps.index + 1
    # Rename columns to match schema
    reps = reps.rename(columns={
        'Name of Sales Rep': 'name',
        'Manager': 'manager',
        'Sales Team': 'sales_team'
    })
    return reps[['rep_id', 'name', 'manager', 'sales_team']]

def _derive_visit_date(row, month_map) -> str:
    """
    Helper function to generate a synthetic visit_date.
    Uses a hash of the row's string representation to deterministically select a day (1-28).
    """
    month_str = row['Month']
    year = row['Year']
    # Map text month to numeric
    month_num = month_map.get(month_str.lower(), '01')
    
    # Deterministic pseudo-random day generation based on row index/content
    # Using row name (index) as seed
    hash_object = hashlib.md5(str(row.name).encode())
    # Convert hex to int and modulo 28 to ensure valid days for all months
    day_num = (int(hash_object.hexdigest(), 16) % 28) + 1
    
    return f"{year}-{month_num}-{day_num:02d}"

def build_activity_table(df: pd.DataFrame, reps_df: pd.DataFrame) -> pd.DataFrame:
    """
    Transforms raw data into an activity log, mapping reps to rep_id and generating synthetic visit dates.
    
    Args:
        df (pd.DataFrame): Raw dataset.
        reps_df (pd.DataFrame): Normalized reps table.
        
    Returns:
        pd.DataFrame: The activity table.
    """
    print("Building 'activity' table...")
    # Join to get rep_id
    activity = df.merge(
        reps_df, 
        left_on='Name of Sales Rep', 
        right_on='name', 
        how='left'
    )
    
    # Month mapping for date generation
    month_map = {
        'january': '01', 'february': '02', 'march': '03', 'april': '04',
        'may': '05', 'june': '06', 'july': '07', 'august': '08',
        'september': '09', 'october': '10', 'november': '11', 'december': '12'
    }
    
    # Derive synthetic visit_date
    activity['visit_date'] = activity.apply(lambda row: _derive_visit_date(row, month_map), axis=1)
    
    # Select and rename columns according to schema
    activity = activity.rename(columns={
        'Customer Name': 'customer_name',
        'Channel': 'channel',
        'Sub-channel': 'sub_channel',
        'Product Name': 'product_name',
        'Product Class': 'product_class'
    })
    
    return activity[['rep_id', 'visit_date', 'customer_name', 'channel', 'sub_channel', 'product_name', 'product_class']]

def build_sales_table(df: pd.DataFrame, reps_df: pd.DataFrame) -> pd.DataFrame:
    """
    Aggregates sales performance by representative and month.
    
    Args:
        df (pd.DataFrame): Raw dataset.
        reps_df (pd.DataFrame): Normalized reps table.
        
    Returns:
        pd.DataFrame: Monthly aggregated sales data.
    """
    print("Building 'sales' table...")
    # Merge to get rep_id
    sales = df.merge(
        reps_df, 
        left_on='Name of Sales Rep', 
        right_on='name', 
        how='left'
    )
    
    month_map = {
        'january': '01', 'february': '02', 'march': '03', 'april': '04',
        'may': '05', 'june': '06', 'july': '07', 'august': '08',
        'september': '09', 'october': '10', 'november': '11', 'december': '12'
    }
    
    # Create YYYY-MM format
    sales['month_num'] = sales['Month'].str.lower().map(month_map)
    sales['month'] = sales['Year'].astype(str) + '-' + sales['month_num']
    
    # Aggregate by rep_id and month
    agg_sales = sales.groupby(['rep_id', 'month']).agg(
        actual_sales=('Sales', 'sum'),
        total_quantity=('Quantity', 'sum'),
        num_transactions=('rep_id', 'count') # Count rows as transactions
    ).reset_index()
    
    return agg_sales

def build_targets_table(sales_df: pd.DataFrame) -> pd.DataFrame:
    """
    Generates synthetic monthly sales targets based on historical average performance,
    adding random noise to create realistic variance (some above, some below quota).
    
    Args:
        sales_df (pd.DataFrame): Aggregated sales data.
        
    Returns:
        pd.DataFrame: Monthly sales targets per representative.
    """
    print("Building 'targets' table...")
    np.random.seed(42) # Ensure reproducibility for interview project
    
    # Calculate average monthly sales per rep
    rep_avg = sales_df.groupby('rep_id')['actual_sales'].mean().reset_index()
    rep_avg = rep_avg.rename(columns={'actual_sales': 'avg_monthly_sales'})
    
    # Start with unique rep-month combinations from sales
    targets = sales_df[['rep_id', 'month']].copy()
    targets = targets.merge(rep_avg, on='rep_id', how='left')
    
    # Add noise: Target = avg * (1.0 + random(-0.05, 0.10))
    # This ensures targets are challenging but realistic
    noise = np.random.uniform(-0.05, 0.10, size=len(targets))
    targets['sales_target'] = targets['avg_monthly_sales'] * (1.0 + noise)
    
    return targets[['rep_id', 'month', 'sales_target']]

def inject_data_quality_issues(activity_df: pd.DataFrame, sales_df: pd.DataFrame):
    """
    Injects deliberate data quality issues to test data cleansing capabilities downstream.
    Issues injected:
    - 15 duplicate activity rows
    - 10 NULL customer names in activity
    - 3 orphaned FKs in sales (rep_id=999)
    - 2 orphaned FKs in activity (rep_id=998)
    
    Args:
        activity_df (pd.DataFrame): Activity dataframe (modified in-place)
        sales_df (pd.DataFrame): Sales dataframe (modified in-place)
        
    Returns:
        tuple: (modified activity_df, modified sales_df)
    """
    print("Injecting deliberate data quality issues...")
    np.random.seed(42)
    
    # 1. Add 15 duplicate rows in activity (copy random rows)
    duplicates = activity_df.sample(n=15, replace=True, random_state=42)
    activity_df = pd.concat([activity_df, duplicates], ignore_index=True)
    
    # 2. Set 10 customer_name values to NULL in activity
    null_indices = np.random.choice(activity_df.index, size=10, replace=False)
    activity_df.loc[null_indices, 'customer_name'] = None
    
    # 3. Add 3 rows to sales with rep_id=999 (orphaned FK)
    orphaned_sales = pd.DataFrame({
        'rep_id': [999, 999, 999],
        'month': ['2020-01', '2020-02', '2020-03'],
        'actual_sales': [15000.50, 12000.00, 18500.75],
        'total_quantity': [500, 450, 600],
        'num_transactions': [15, 12, 18]
    })
    sales_df = pd.concat([sales_df, orphaned_sales], ignore_index=True)
    
    # 4. Add 2 rows to activity with rep_id=998 (another orphan)
    orphaned_activity = pd.DataFrame({
        'rep_id': [998, 998],
        'visit_date': ['2020-01-15', '2020-01-20'],
        'customer_name': ['Dr. Orphan', 'Orphan Clinic'],
        'channel': ['Hospital', 'Pharmacy'],
        'sub_channel': ['Private', 'Retail'],
        'product_name': ['Unknown Drug', 'Mystery Med'],
        'product_class': ['Analgesics', 'Antibiotics']
    })
    activity_df = pd.concat([activity_df, orphaned_activity], ignore_index=True)
    
    return activity_df, sales_df

def load_to_sqlite(db_path: str, schema_path: str, data_frames: dict):
    """
    Initializes the SQLite database with the provided schema and loads dataframes into it.
    
    Args:
        db_path (str): Path to the SQLite database file.
        schema_path (str): Path to the SQL schema file.
        data_frames (dict): Dictionary mapping table names to pandas DataFrames.
    """
    print(f"Loading data into SQLite database at {db_path}...")
    
    # Read schema
    with open(schema_path, 'r') as f:
        schema_sql = f.read()
        
    # Connect and execute schema
    conn = sqlite3.connect(db_path)
    try:
        cursor = conn.cursor()
        cursor.executescript(schema_sql)
        conn.commit()
        
        # Load data
        for table_name, df in data_frames.items():
            print(f"  Inserting into {table_name}...")
            df.to_sql(table_name, conn, if_exists='append', index=False)
            
    finally:
        conn.close()

def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    raw_data_path = os.path.join(base_dir, "pharma-data.csv")
    db_path = os.path.join(base_dir, "field_ops.db")
    schema_path = os.path.join(base_dir, "sql", "schema.sql")
    
    # 1. Load data
    df = load_data(raw_data_path)
    
    # 2. Build reps
    reps_df = build_reps_table(df)
    
    # 3. Build activity
    activity_df = build_activity_table(df, reps_df)
    
    # 4. Build sales
    sales_df = build_sales_table(df, reps_df)
    
    # 5. Build targets
    targets_df = build_targets_table(sales_df)
    
    # 6. Inject issues
    activity_df, sales_df = inject_data_quality_issues(activity_df, sales_df)
    
    # 7. Load to SQLite
    # If DB exists, remove it to ensure clean run
    if os.path.exists(db_path):
        os.remove(db_path)
        
    tables = {
        'reps': reps_df,
        'activity': activity_df,
        'sales': sales_df,
        'targets': targets_df
    }
    load_to_sqlite(db_path, schema_path, tables)
    
    # 8. Print Summary Stats
    print("\n--- Summary Statistics ---")
    print(f"Reps Table: {len(reps_df)} rows")
    print(f"Activity Table: {len(activity_df)} rows")
    print(f"Sales Table: {len(sales_df)} rows")
    print(f"Targets Table: {len(targets_df)} rows")
    
    print(f"\nUnique Reps: {reps_df['rep_id'].nunique()}")
    
    # Calculate date ranges safely (ignoring NULLs/bad dates if any)
    valid_dates = pd.to_datetime(activity_df['visit_date'], errors='coerce')
    print(f"Activity Date Range: {valid_dates.min().date()} to {valid_dates.max().date()}")
    print("--------------------------")
    print("Data preparation complete!")

if __name__ == '__main__':
    main()
