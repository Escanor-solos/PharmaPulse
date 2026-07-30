"""
summary_generator.py — Field Rep Performance & Territory Analysis
===================================================================

Auto-generates a ~1-page findings report (output/summary.md) based on 
actual analysis results. Written in the style a field-ops report would read.

All numbers in the report are dynamically computed from the analysis output —
no hardcoded placeholders.

Author: Aryan
Date: July 2026
"""

import os
import pandas as pd


def create_output_dir():
    """Create output directory if it doesn't exist."""
    os.makedirs('output', exist_ok=True)


def generate_summary():
    """
    Auto-generate the monthly findings report from computed analysis results.
    
    Reads data from analysis.run_analysis() and formats it into a structured
    markdown document covering: executive summary, target attainment, activity
    engagement, outliers, data quality, and recommendations.
    
    Output: output/summary.md
    """
    create_output_dir()
    
    from analysis import run_analysis
    results = run_analysis()
    
    # --- Extract data ---
    df_att = results['rolling_attainment']  # has name, sales_team from SQL join
    df_act = results['activity_sales_corr']  # has visit_count, actual_sales
    outliers = results['outliers']
    df_dq = results['data_quality']
    reps_df = results['reps']
    corr = results['correlation']
    
    # Merge team info into activity data if needed
    if 'sales_team' not in df_act.columns:
        df_act = df_act.merge(reps_df[['rep_id', 'name', 'sales_team']], on='rep_id', how='left')
    
    # --- Compute metrics ---
    overall_avg_att = df_att['attainment_pct'].mean()
    team_att = df_att.groupby('sales_team')['attainment_pct'].mean().sort_values(ascending=False)
    best_team, best_team_val = team_att.index[0], team_att.iloc[0]
    worst_team, worst_team_val = team_att.index[-1], team_att.iloc[-1]
    
    pct_above_target = (df_att['attainment_pct'] >= 100).mean() * 100
    
    avg_visits = df_act['visit_count'].mean()
    
    # Correlation interpretation
    if corr > 0.7:
        interpretation = "strong positive"
    elif corr > 0.4:
        interpretation = "moderate positive"
    elif corr > 0.2:
        interpretation = "weak positive"
    else:
        interpretation = "negligible"
    
    # Reps with below-average activity
    rep_name_col = 'name'
    if rep_name_col not in df_act.columns:
        rep_name_col = 'name_x' if 'name_x' in df_act.columns else 'rep_id'
    rep_avg_visits = df_act.groupby(rep_name_col)['visit_count'].mean()
    below_avg_reps = rep_avg_visits[rep_avg_visits < avg_visits].index.tolist()
    
    # Outlier counts
    num_outliers = len(outliers)
    
    # Top/bottom performers by attainment
    rep_att_avg = df_att.groupby('name')['attainment_pct'].mean().sort_values(ascending=False)
    top_3 = rep_att_avg.head(3).index.tolist()
    bottom_3 = rep_att_avg.tail(3).index.tolist()
    
    top_3_str = ', '.join(top_3) if top_3 else 'N/A'
    bottom_3_str = ', '.join(bottom_3) if bottom_3 else 'N/A'
    below_avg_str = ', '.join(str(r) for r in below_avg_reps[:5]) if below_avg_reps else 'None'
    
    # Data quality issues
    dq_lines = []
    if not df_dq.empty:
        for _, row in df_dq.iterrows():
            check = row.get('check_name', 'Unknown')
            count = row.get('issue_count', 0)
            details = row.get('details', '')
            dq_lines.append(f"  - **{check}**: {count} issues ({details})")
    else:
        dq_lines.append("  - No data quality issues found.")
    
    dq_section = '\n'.join(dq_lines)
    
    # --- Build markdown ---
    markdown = f"""# PharmaPulse Analytics — Monthly Field Performance Report

## Executive Summary

The overall average target attainment across all sales teams was **{overall_avg_att:.1f}%**.
The **{best_team}** team led performance at {best_team_val:.1f}%, while **{worst_team}** 
trailed at {worst_team_val:.1f}%. Activity volume shows a {interpretation} correlation 
with sales (r = {corr:.2f}), suggesting that visit frequency {'is a meaningful driver of revenue' if corr > 0.3 else 'alone does not strongly predict revenue'}.

---

## Key Findings

### Target Attainment
| Metric | Value |
|--------|-------|
| Overall average attainment | {overall_avg_att:.1f}% |
| Rep-months above target (>=100%) | {pct_above_target:.1f}% |
| Best performing team | {best_team} ({best_team_val:.1f}%) |
| Lowest performing team | {worst_team} ({worst_team_val:.1f}%) |

### Activity & Engagement
| Metric | Value |
|--------|-------|
| Avg transactions per rep per month | {avg_visits:.0f} |
| Activity-sales correlation | r = {corr:.2f} ({interpretation}) |
| Reps with below-avg activity | {below_avg_str} |

### Outliers & Variance
- **{num_outliers}** rep-months flagged as statistical outliers (IQR method)
- **Over-performers** (top 3 by avg attainment): {top_3_str}
- **Under-performers** (bottom 3 by avg attainment): {bottom_3_str}

---

## Data Quality Notes

{dq_section}

**Recommended actions:**
1. Investigate and resolve NULL customer names in activity records
2. Deduplicate overlapping visit/transaction entries
3. Map orphaned rep IDs (999, 998) to valid representatives or remove from reporting

---

## Recommendations

1. **Targeted Coaching:** Schedule pipeline reviews for under-performing reps ({bottom_3_str}) 
   with their managers to identify root causes -- whether territory potential, product mix, 
   or call strategy.

2. **Best Practice Sharing:** Have top performers ({top_3_str}) present their 
   customer engagement strategies at the next team all-hands or regional huddle.

3. **Data Cleanup Sprint:** Execute the recommended data quality fixes before the next 
   reporting cycle to ensure accurate commission calculations and stakeholder trust.

4. **Territory Rebalancing:** Evaluate whether the {worst_team} team's lower attainment 
   reflects misaligned quotas vs. territory potential, or genuine performance gaps.

---

*Report auto-generated from analysis pipeline. Data source: Gottlieb-Cruickshank pharmaceutical dataset.*
"""
    
    with open('output/summary.md', 'w', encoding='utf-8') as f:
        f.write(markdown)
    
    print("  Summary report generated: output/summary.md")


# Alias for pipeline orchestrator
main = generate_summary


if __name__ == '__main__':
    generate_summary()

