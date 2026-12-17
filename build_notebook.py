"""Writes spend_analysis.ipynb (run once, then execute with nbconvert)."""
import nbformat as nbf

nb = nbf.v4.new_notebook()
md, code = nbf.v4.new_markdown_cell, nbf.v4.new_code_cell
nb.cells = [
md("""# Procurement Spend Analytics
**Five infrastructure projects (PWD roads, bridge, Minor Irrigation), Apr 2025 to Sep 2026**

Questions this analysis answers for management:
1. Where is the money going (project, category, vendor)?
2. How concentrated is spend, and which vendors matter most (Pareto / ABC)?
3. Are we paying above benchmark rates, and how much could negotiation save?
4. Which projects are running over their material budget?
5. How does spend move month to month?

*All data is synthetic and for demonstration only.*"""),
code("""import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

plt.rcParams.update({"figure.dpi": 110, "axes.spines.top": False, "axes.spines.right": False})
CR = 1e7  # 1 crore
t = pd.read_csv("data/transactions.csv", parse_dates=["date"])
budgets = pd.read_csv("data/project_budgets.csv")
print(f"{len(t):,} transactions | {t.vendor.nunique()} vendors | {t.category.nunique()} categories")
print(f"Total spend: Rs {t.amount.sum() / CR:,.2f} Cr")
t.head()"""),
md("## 1. Spend by category and project"),
code("""cat = t.groupby("category").amount.sum().sort_values() / CR
fig, ax = plt.subplots(figsize=(8, 4.5))
cat.plot.barh(ax=ax, color="#264653")
ax.set_xlabel("Spend (Rs Cr)"); ax.set_ylabel(""); ax.set_title("Spend by category")
for i, v in enumerate(cat):
    ax.text(v, i, f" {v:.1f}", va="center")
plt.tight_layout(); plt.savefig("images/spend_by_category.png"); plt.show()

pivot = (t.pivot_table(index="project", columns="category", values="amount", aggfunc="sum") / CR).round(2)
pivot["Total"] = pivot.sum(axis=1)
pivot.sort_values("Total", ascending=False)"""),
md("""## 2. Vendor concentration: Pareto and ABC classification
A vendors make up the first 70% of spend, B the next 20%, C the last 10%. A vendors deserve rate contracts and close monitoring; C vendors are candidates for consolidation."""),
code("""v = t.groupby("vendor").amount.sum().sort_values(ascending=False).to_frame("spend")
v["cum_pct"] = 100 * v.spend.cumsum() / v.spend.sum()
v["abc"] = np.select([v.cum_pct <= 70, v.cum_pct <= 90], ["A", "B"], "C")

fig, ax = plt.subplots(figsize=(10, 4.5))
ax.bar(range(len(v)), v.spend / CR, color=v.abc.map({"A": "#2a9d8f", "B": "#e9c46a", "C": "#e76f51"}))
ax2 = ax.twinx(); ax2.plot(range(len(v)), v.cum_pct, color="#264653", marker=".")
ax2.axhline(80, ls="--", color="grey", lw=0.8); ax2.set_ylim(0, 105); ax2.set_ylabel("Cumulative %")
ax.set_xticks(range(len(v))); ax.set_xticklabels(v.index, rotation=90, fontsize=7)
ax.set_ylabel("Spend (Rs Cr)"); ax.set_title("Vendor Pareto (green = A, yellow = B, red = C)")
plt.tight_layout(); plt.savefig("images/vendor_pareto.png"); plt.show()

abc = v.groupby("abc").agg(vendors=("spend", "size"), spend_cr=("spend", lambda s: round(s.sum() / CR, 2)))
abc["share_of_vendors_%"] = (100 * abc.vendors / abc.vendors.sum()).round(1)
abc"""),
md("""## 3. Price variance against benchmark
Benchmark = negotiated / market rate for the month. Paying above it is the negotiation opportunity."""),
code("""t["excess"] = (t.unit_rate - t.benchmark_rate).clip(lower=0) * t.qty
t["var_pct"] = 100 * (t.unit_rate - t.benchmark_rate) / t.benchmark_rate

pv = t.groupby("category").agg(
    spend_cr=("amount", lambda s: s.sum() / CR),
    avg_var_pct=("var_pct", "mean"),
    paid_above_benchmark_lakh=("excess", lambda s: s.sum() / 1e5),
).sort_values("paid_above_benchmark_lakh", ascending=False).round(2)
print(f"Total paid above benchmark: Rs {t.excess.sum() / 1e5:,.1f} lakh "
      f"({100 * t.excess.sum() / t.amount.sum():.1f}% of spend)")
pv"""),
code("""worst = (t.groupby(["category", "vendor"]).agg(var_pct=("var_pct", "mean"),
         excess_lakh=("excess", lambda s: s.sum() / 1e5)).round(2)
         .sort_values("excess_lakh", ascending=False).head(10))
worst  # top 10 vendor-category pairs to renegotiate"""),
md("## 4. Budget vs actual by project"),
code("""bva = t.groupby("project").amount.sum().to_frame("actual").join(budgets.set_index("project"))
bva["utilisation_%"] = (100 * bva.actual / bva.material_budget).round(1)
bva["variance_cr"] = ((bva.actual - bva.material_budget) / CR).round(2)

fig, ax = plt.subplots(figsize=(8, 4))
x = np.arange(len(bva))
ax.bar(x - 0.2, bva.material_budget / CR, 0.4, label="Budget", color="#a8dadc")
ax.bar(x + 0.2, bva.actual / CR, 0.4, label="Actual",
       color=np.where(bva.actual > bva.material_budget, "#e76f51", "#2a9d8f"))
ax.set_xticks(x); ax.set_xticklabels(bva.index, rotation=20, ha="right")
ax.set_ylabel("Rs Cr"); ax.set_title("Material budget vs actual spend (red = over budget)"); ax.legend(frameon=False)
plt.tight_layout(); plt.savefig("images/budget_vs_actual.png"); plt.show()
bva[["material_budget", "actual", "utilisation_%", "variance_cr"]].assign(
    material_budget=lambda d: (d.material_budget / CR).round(2), actual=lambda d: (d.actual / CR).round(2))"""),
md("## 5. Monthly spend trend"),
code("""m = t.set_index("date").groupby([pd.Grouper(freq="MS"), "category"]).amount.sum().unstack().fillna(0) / CR
top = m.sum().sort_values(ascending=False).index[:4]
fig, ax = plt.subplots(figsize=(10, 4.5))
m[top].plot.area(ax=ax, alpha=0.85, color=["#264653", "#2a9d8f", "#e9c46a", "#f4a261"])
ax.plot(m.index, m.sum(axis=1), color="black", lw=1.5, label="All categories")
ax.set_ylabel("Rs Cr"); ax.set_xlabel(""); ax.set_title("Monthly spend, top 4 categories")
ax.legend(frameon=False, ncol=5, loc="upper left")
plt.tight_layout(); plt.savefig("images/monthly_trend.png"); plt.show()"""),
md("## Key findings"),
code("""top_cat = cat.idxmax()
a = abc.loc["A"]
over = bva[bva.actual > bva.material_budget]
print(f"* {top_cat} is the largest category at Rs {cat.max():.1f} Cr ({100 * cat.max() / cat.sum():.0f}% of spend).")
print(f"* {int(a.vendors)} A-class vendors ({a['share_of_vendors_%']}% of vendors) carry {100 * a.spend_cr / abc.spend_cr.sum():.0f}% of spend: put them on rate contracts.")
print(f"* Rs {t.excess.sum() / 1e5:,.0f} lakh was paid above benchmark; {pv.index[0]} alone accounts for Rs {pv.paid_above_benchmark_lakh.iloc[0]:,.0f} lakh.")
print(f"* {len(over)} of {len(bva)} projects are over material budget: " + ", ".join(f"{p} ({r['utilisation_%']}%)" for p, r in over.iterrows()) + ".")"""),
]
nb.metadata["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
nbf.write(nb, "spend_analysis.ipynb")
