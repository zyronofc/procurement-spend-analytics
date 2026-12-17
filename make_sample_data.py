"""Synthetic procurement transactions for 5 infrastructure projects (illustrative only)."""
from pathlib import Path

import numpy as np
import pandas as pd

rng = np.random.default_rng(7)
CATS = {  # category: (benchmark rate, unit, share of spend weight)
    "Steel (TMT)": (64000, "MT", 0.24), "Cement": (420, "bag", 0.18),
    "Bitumen": (52000, "MT", 0.14), "Aggregates": (1450, "cum", 0.12),
    "RCC Pipes": (5800, "m", 0.08), "Sand": (1900, "cum", 0.07),
    "Equipment Hire": (2800, "hour", 0.09), "Electrical": (850, "nos", 0.04),
    "Hardware": (320, "nos", 0.04),
}
PROJECTS = {"PWD Road - Package 1": 28e7, "PWD Road - Package 2": 22e7,
            "MI Canal Lining": 18e7, "MI Check Dam": 12e7, "PWD Bridge Works": 20e7}
BUDGET_SHARE = 0.60  # material budget as share of contract value

vendors = {c: [f"{c.split()[0][:4].upper()}-V{j + 1:02d}" for j in range(rng.integers(3, 9))]
           for c in CATS}
rows = []
for d in pd.date_range("2025-04-01", "2026-09-30", freq="D"):
    for _ in range(rng.poisson(5)):
        cat = rng.choice(list(CATS), p=np.array([v[2] for v in CATS.values()]) / sum(v[2] for v in CATS.values()))
        bench, unit, _ = CATS[cat]
        vlist = vendors[cat]
        vendor = vlist[min(int(rng.exponential(1.6)), len(vlist) - 1)]   # a few vendors dominate
        season = 1 + 0.06 * np.sin((d.month - 1) / 12 * 2 * np.pi)
        rate = bench * season * rng.normal(1.02, 0.06)
        qty = max(1, round(rng.lognormal(np.log(165_000 / bench), 0.7), 1))
        rows.append({
            "date": d.date(), "project": rng.choice(list(PROJECTS), p=np.array(list(PROJECTS.values())) / sum(PROJECTS.values())), "category": cat,
            "vendor": vendor, "unit": unit, "qty": qty, "unit_rate": round(rate, 2),
            "benchmark_rate": round(bench * season, 2), "amount": round(qty * rate, 2),
        })

if __name__ == "__main__":
    out = Path(__file__).parent / "data"
    df = pd.DataFrame(rows)
    df.to_csv(out / "transactions.csv", index=False)
    pd.DataFrame({"project": list(PROJECTS),
                  "contract_value": list(PROJECTS.values()),
                  "material_budget": [v * BUDGET_SHARE for v in PROJECTS.values()]}
                 ).to_csv(out / "project_budgets.csv", index=False)
    print(f"{len(df)} transactions, total Rs {df.amount.sum() / 1e7:,.1f} Cr")
