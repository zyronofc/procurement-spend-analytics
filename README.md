# Procurement Spend Analytics

An end-to-end analysis of **₹59 Cr of material and equipment spend** across five infrastructure projects (PWD roads, a bridge and Minor Irrigation works), answering the questions management asks every month: where the money goes, which vendors matter, where we overpay, and which projects are over budget.

> All data is synthetic and for demonstration only. It is shaped like the procurement data I work with, not taken from it.

![Vendor Pareto](images/vendor_pareto.png)

## Key findings (sample data)

- **Steel (TMT)** is the largest category at ₹14.2 Cr, 24% of spend.
- **14 A-class vendors** (25% of vendors) carry **69% of spend**, so rate contracts with them give the most leverage.
- **₹205 lakh was paid above benchmark rates**, with steel alone at ₹49 lakh. The notebook lists the top 10 vendor and category pairs to renegotiate.
- **3 of 5 projects are over their material budget** (MI Check Dam at 106%).

## What's in the analysis

| Section | Technique |
|---|---|
| Spend by category and project | Group-by, pivot tables |
| Vendor concentration | Pareto chart, ABC classification (70 / 20 / 10) |
| Price variance | Rate vs monthly benchmark, excess paid, renegotiation shortlist |
| Budget vs actual | Utilisation % and variance by project |
| Monthly trend | Time-series resampling, stacked area chart |

![Budget vs actual](images/budget_vs_actual.png)
![Monthly trend](images/monthly_trend.png)

## Run it

```bash
pip install -r requirements.txt
python make_sample_data.py          # regenerate the synthetic data (optional)
jupyter notebook spend_analysis.ipynb
```

`build_notebook.py` rebuilds the notebook from source if you want to change the analysis.

## Data

`data/transactions.csv`: `date, project, category, vendor, unit, qty, unit_rate, benchmark_rate, amount`
`data/project_budgets.csv`: `project, contract_value, material_budget`

Both files load straight into Power BI or Excel for a dashboard version.

## Skills shown

Spend analysis, vendor segmentation, cost control, Python (pandas, NumPy, matplotlib), Jupyter, data storytelling for management.

## Author

**Darshan Harish Bhandary** · Procurement Analyst · MBA in Analytics and Data Science
