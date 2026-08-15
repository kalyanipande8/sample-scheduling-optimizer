"""
Generates a synthetic set of simulated patient material receipts:
each has an arrival window, a processing duration, a priority tier, and
a storage-site capacity constraint. Simulated data (fixed seed), not
from any real intake system.
"""
import numpy as np
import pandas as pd

rng = np.random.default_rng(5)

N_RECEIPTS = 260
SITES = ["Site-A", "Site-B", "Site-C"]
# capacity expressed in processing-hours/day per site; deliberately tight
# relative to demand so the schedulers actually have to compete for slots
SITE_CAPACITY_PER_DAY = {"Site-A": 9.0, "Site-B": 7.0, "Site-C": 5.5}
PRIORITY_WEIGHTS = {"Routine": 0.55, "Priority": 0.30, "STAT": 0.15}
HORIZON_DAYS = 30

rows = []
for i in range(N_RECEIPTS):
    site = rng.choice(SITES)
    priority = rng.choice(list(PRIORITY_WEIGHTS.keys()), p=list(PRIORITY_WEIGHTS.values()))
    arrival_day = int(rng.integers(0, HORIZON_DAYS))
    # due day: STAT must be processed same/next day, Priority within 2 days, Routine within 5
    due_offset = {"STAT": 0, "Priority": 2, "Routine": 5}[priority]
    due_day = min(arrival_day + due_offset, HORIZON_DAYS - 1)
    processing_hours = round(float(rng.uniform(0.5, 2.5)), 2)

    rows.append({
        "receipt_id": f"RCPT-{i:04d}",
        "site": site,
        "priority": priority,
        "arrival_day": arrival_day,
        "due_day": due_day,
        "processing_hours": processing_hours,
    })

df = pd.DataFrame(rows)
df.to_csv("receipts.csv", index=False)

cap = pd.DataFrame([{"site": s, "capacity_per_day": c} for s, c in SITE_CAPACITY_PER_DAY.items()])
cap.to_csv("site_capacity.csv", index=False)

print(f"Wrote {len(df)} simulated receipts across {len(SITES)} sites, {HORIZON_DAYS}-day horizon")
