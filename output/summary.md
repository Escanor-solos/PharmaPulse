# Field Rep Performance & Territory Analysis -- Monthly Report

## Executive Summary

The overall average target attainment across all sales teams was **97.9%**.
The **Charlie** team led performance at 98.4%, while **Alfa** 
trailed at 97.3%. Activity volume shows a weak positive correlation 
with sales (r = 0.36), suggesting that visit frequency is a meaningful driver of revenue.

---

## Key Findings

### Target Attainment
| Metric | Value |
|--------|-------|
| Overall average attainment | 97.9% |
| Rep-months above target (>=100%) | 38.6% |
| Best performing team | Charlie (98.4%) |
| Lowest performing team | Alfa (97.3%) |

### Activity & Engagement
| Metric | Value |
|--------|-------|
| Avg transactions per rep per month | 407 |
| Activity-sales correlation | r = 0.36 (weak positive) |
| Reps with below-avg activity | Daniel Gates, Erica Jones, Jimmy Grey, Mary Gerrard, Morris Garcia |

### Outliers & Variance
- **40** rep-months flagged as statistical outliers (IQR method)
- **Over-performers** (top 3 by avg attainment): Jimmy Grey, Stella Given, Mary Gerrard
- **Under-performers** (bottom 3 by avg attainment): Daniel Gates, Alan Ray, Sheila Stones

---

## Data Quality Notes

  - **NULL_CUSTOMER_NAME**: 10 issues (Activity records missing a customer_name)
  - **DUPLICATE_ACTIVITY**: 32 issues (Duplicate visits logged for the same rep, date, customer, and product)
  - **ORPHAN_SALES_REP**: 3 issues (Sales records referencing a rep_id that does not exist in reps table)
  - **ORPHAN_ACTIVITY_REP**: 2 issues (Activity records referencing a rep_id that does not exist in reps table)
  - **MISSING_TARGET**: 3 issues (Sales records for a month that has no defined target for the rep)

**Recommended actions:**
1. Investigate and resolve NULL customer names in activity records
2. Deduplicate overlapping visit/transaction entries
3. Map orphaned rep IDs (999, 998) to valid representatives or remove from reporting

---

## Recommendations

1. **Targeted Coaching:** Schedule pipeline reviews for under-performing reps (Daniel Gates, Alan Ray, Sheila Stones) 
   with their managers to identify root causes -- whether territory potential, product mix, 
   or call strategy.

2. **Best Practice Sharing:** Have top performers (Jimmy Grey, Stella Given, Mary Gerrard) present their 
   customer engagement strategies at the next team all-hands or regional huddle.

3. **Data Cleanup Sprint:** Execute the recommended data quality fixes before the next 
   reporting cycle to ensure accurate commission calculations and stakeholder trust.

4. **Territory Rebalancing:** Evaluate whether the Alfa team's lower attainment 
   reflects misaligned quotas vs. territory potential, or genuine performance gaps.

---

*Report auto-generated from analysis pipeline. Data source: Gottlieb-Cruickshank pharmaceutical dataset.*
