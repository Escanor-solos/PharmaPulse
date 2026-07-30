"""
visualizations.py — Field Rep Performance & Territory Analysis
================================================================

Generates 3 publication-quality charts from analysis results:
  1. Horizontal bar chart: attainment % by region (sales team)
  2. Multi-line chart: rolling attainment trend for selected reps
  3. Scatter plot: activity volume vs. sales, with outliers highlighted

All charts are saved as 300 DPI PNGs in the output/ directory.

Author: Aryan
Date: July 2026
"""

import pandas as pd
import matplotlib
matplotlib.use('Agg')  # Non-interactive backend for script-based rendering
import matplotlib.pyplot as plt
import seaborn as sns
import os
import numpy as np


def create_output_dir():
    """Create output directory if it doesn't exist."""
    os.makedirs('output', exist_ok=True)


# Professional color palette — muted, distinct, accessible
PALETTE = {
    'Alfa': '#2E86AB',
    'Bravo': '#A23B72',
    'Charlie': '#F18F01',
    'Delta': '#C73E1D'
}
PALETTE_LIST = ['#2E86AB', '#A23B72', '#F18F01', '#C73E1D', '#3B1F2B']


def set_style():
    """Set seaborn/matplotlib style for publication-quality charts."""
    sns.set_style('whitegrid')
    plt.rcParams['figure.figsize'] = (12, 7)
    plt.rcParams['savefig.dpi'] = 300
    plt.rcParams['font.size'] = 11


def plot_attainment_by_region(df_attainment):
    """
    Chart 1: Horizontal bar chart of average attainment by sales team.
    
    Shows which regions are above/below target (100% reference line).
    Color-coded by team with value labels on bars.
    
    Args:
        df_attainment: DataFrame with columns [sales_team, attainment_pct]
    """
    fig, ax = plt.subplots(figsize=(12, 7))
    
    avg_att = df_attainment.groupby('sales_team')['attainment_pct'].mean().sort_values(ascending=True).reset_index()
    
    colors = [PALETTE.get(team, '#888888') for team in avg_att['sales_team']]
    
    bars = ax.barh(avg_att['sales_team'], avg_att['attainment_pct'], color=colors, height=0.6, edgecolor='white')
    
    # 100% target reference line
    ax.axvline(100, color='#333333', linestyle='--', linewidth=1.5, alpha=0.7, label='Target (100%)')
    
    # Value labels on bars
    for bar, val in zip(bars, avg_att['attainment_pct']):
        ax.text(val + 1.5, bar.get_y() + bar.get_height()/2, f'{val:.1f}%',
                va='center', ha='left', fontweight='bold', fontsize=12)
    
    ax.set_title('Average Target Attainment by Sales Team', fontsize=16, fontweight='bold', pad=15)
    ax.set_xlabel('Attainment (%)', fontsize=12)
    ax.set_ylabel('')
    ax.legend(loc='lower right', fontsize=10)
    ax.set_xlim(0, max(avg_att['attainment_pct']) * 1.15)
    
    plt.tight_layout()
    plt.savefig('output/attainment_by_region.png', bbox_inches='tight')
    plt.close()
    print("  [Chart 1] output/attainment_by_region.png")


def plot_attainment_trend(df_attainment):
    """
    Chart 2: Multi-line chart of rolling attainment over time for selected reps.
    
    Picks 1 representative per team (the one with the most months of data)
    and plots their 3-month rolling attainment trend, plus the overall average.
    
    Args:
        df_attainment: DataFrame with columns [rep_id, name, sales_team, month, rolling_attainment]
    """
    fig, ax = plt.subplots(figsize=(14, 7))
    
    # Pick 1 rep per team with the most months of data
    rep_counts = df_attainment.groupby(['sales_team', 'rep_id', 'name']).size().reset_index(name='count')
    top_reps_idx = rep_counts.groupby('sales_team')['count'].idxmax()
    top_reps = rep_counts.loc[top_reps_idx]
    
    df_top = df_attainment[df_attainment['rep_id'].isin(top_reps['rep_id'])].copy()
    df_top = df_top.dropna(subset=['rolling_attainment'])
    
    # Plot each rep's rolling attainment
    for _, rep_info in top_reps.iterrows():
        rep_data = df_top[df_top['rep_id'] == rep_info['rep_id']].sort_values('month')
        color = PALETTE.get(rep_info['sales_team'], '#888888')
        ax.plot(rep_data['month'], rep_data['rolling_attainment'], 
                marker='o', markersize=4, linewidth=2, color=color,
                label=f"{rep_info['name']} ({rep_info['sales_team']})")
    
    # Overall average line
    overall_avg = df_attainment.dropna(subset=['rolling_attainment']).groupby('month')['rolling_attainment'].mean()
    ax.plot(overall_avg.index, overall_avg.values, color='gray', linestyle='--', 
            linewidth=2, alpha=0.7, label='Overall Average')
    
    # 100% target line
    ax.axhline(100, color='#333333', linestyle='-', alpha=0.3, linewidth=1)
    ax.text(0.02, 101, 'Target', transform=ax.get_yaxis_transform(), 
            fontsize=9, color='#555555', va='bottom')
    
    ax.set_title('Rep Target Attainment Trend (3-Month Rolling Average)', fontsize=16, fontweight='bold', pad=15)
    ax.set_xlabel('Month', fontsize=12)
    ax.set_ylabel('Attainment (%)', fontsize=12)
    
    # Rotate x labels for readability
    tick_positions = range(0, len(df_top['month'].unique()), max(1, len(df_top['month'].unique()) // 12))
    months_sorted = sorted(df_top['month'].unique())
    ax.set_xticks([months_sorted[i] for i in tick_positions if i < len(months_sorted)])
    plt.xticks(rotation=45, ha='right')
    
    ax.legend(title='Representative', loc='best', fontsize=9, title_fontsize=10)
    
    plt.tight_layout()
    plt.savefig('output/attainment_trend.png', bbox_inches='tight')
    plt.close()
    print("  [Chart 2] output/attainment_trend.png")


def plot_activity_vs_sales(df_corr, outliers_df):
    """
    Chart 3: Scatter plot of activity volume vs. sales performance.
    
    Points colored by sales team. IQR outliers highlighted with red edges.
    Includes regression line and correlation coefficient annotation.
    
    Args:
        df_corr: DataFrame with columns [rep_id, name, sales_team, month, visit_count, actual_sales]
        outliers_df: DataFrame of flagged outlier records
    """
    fig, ax = plt.subplots(figsize=(12, 7))
    
    # Main scatter — color by sales team
    teams = df_corr['sales_team'].unique()
    for team in sorted(teams):
        team_data = df_corr[df_corr['sales_team'] == team]
        color = PALETTE.get(team, '#888888')
        ax.scatter(team_data['visit_count'], team_data['actual_sales'],
                   c=color, alpha=0.6, s=40, label=team, edgecolors='white', linewidths=0.5)
    
    # Highlight outliers with red edge
    if outliers_df is not None and not outliers_df.empty:
        outliers_act = outliers_df[outliers_df['outlier_type'] == 'activity']
        if not outliers_act.empty:
            # Merge to get visit_count and actual_sales for outlier points
            outlier_points = df_corr.merge(
                outliers_act[['rep_id', 'month']].drop_duplicates(), 
                on=['rep_id', 'month'], how='inner'
            )
            if not outlier_points.empty:
                ax.scatter(outlier_points['visit_count'], outlier_points['actual_sales'],
                           facecolors='none', edgecolors='red', s=150, linewidths=2, 
                           label='Outliers', zorder=5)
    
    # Regression line
    valid = df_corr.dropna(subset=['visit_count', 'actual_sales'])
    if len(valid) > 1:
        z = np.polyfit(valid['visit_count'], valid['actual_sales'], 1)
        p = np.poly1d(z)
        x_line = np.linspace(valid['visit_count'].min(), valid['visit_count'].max(), 100)
        ax.plot(x_line, p(x_line), 'r--', alpha=0.5, linewidth=1.5)
        
        corr = valid['visit_count'].corr(valid['actual_sales'])
        ax.annotate(f'r = {corr:.3f}', xy=(0.05, 0.95), xycoords='axes fraction',
                    fontsize=13, fontweight='bold',
                    bbox=dict(boxstyle='round,pad=0.4', facecolor='white', edgecolor='gray', alpha=0.9))
    
    ax.set_title('Activity Volume vs. Sales Performance', fontsize=16, fontweight='bold', pad=15)
    ax.set_xlabel('Monthly Visit Count (Transactions)', fontsize=12)
    ax.set_ylabel('Monthly Actual Sales ($)', fontsize=12)
    ax.legend(title='Sales Team', loc='lower right', fontsize=10, title_fontsize=10)
    
    plt.tight_layout()
    plt.savefig('output/activity_vs_sales.png', bbox_inches='tight')
    plt.close()
    print("  [Chart 3] output/activity_vs_sales.png")


def main():
    """
    Main entry point: load analysis results and generate all 3 charts.
    
    Reads pre-computed data from the analysis module to avoid
    redundant database queries.
    """
    create_output_dir()
    set_style()
    
    from analysis import run_analysis
    results = run_analysis()
    
    # The rolling_attainment DataFrame already has name + sales_team from the SQL JOIN
    df_att = results['rolling_attainment']
    df_corr = results['activity_sales_corr']
    outliers = results['outliers']
    reps_df = results['reps']
    
    # Merge sales_team into correlation data if not present
    if 'sales_team' not in df_corr.columns:
        df_corr = df_corr.merge(reps_df[['rep_id', 'name', 'sales_team']], on='rep_id', how='left')
    
    plot_attainment_by_region(df_att)
    plot_attainment_trend(df_att)
    plot_activity_vs_sales(df_corr, outliers)
    
    print("\n  All 3 charts saved to output/")


if __name__ == '__main__':
    main()
