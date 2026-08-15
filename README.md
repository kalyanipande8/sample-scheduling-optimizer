# Sample Scheduling & Inventory Optimizer

Compares two scheduling policies for assigning simulated patient material
receipts to processing days under per-site daily capacity limits: a FIFO
baseline vs. a Priority-tier + Earliest-Due-Date (EDD) policy. Both use
the identical greedy capacity-aware placement mechanic — only the order
in which receipts compete for slots differs — so the comparison isolates
the effect of scheduling policy, not algorithm sophistication.

**Data is synthetic.** `generate_data.py` creates 260 simulated receipts
across 3 sites over a 30-day horizon, each with a priority tier (STAT /
Priority / Routine, weighted 15/30/55%), an arrival day, a due day (same
day for STAT, +2 days for Priority, +5 days for Routine), and a
processing-hours requirement. Site daily capacity is deliberately set
tight relative to demand so the two policies actually have to compete for
slots — an earlier version with generous capacity had both policies hit
100% trivially, which wasn't a meaningful comparison. This is not real
intake or scheduling data from any employer.

## What it does

1. `generate_data.py` — writes `receipts.csv` and `site_capacity.csv`.
2. `schedule.py` — runs both policies, measures on-time rate
   (`assigned_day <= due_day`) for each, and writes per-policy schedules
   plus a summary to `scheduling_results.txt`.

## Results (from an actual run of this code)

- 260 receipts, 259 scheduled by both policies (1 receipt couldn't fit
  within the horizon under either policy).
- **FIFO baseline on-time rate: 98.1%** (255/260); STAT tier on-time only
  85.7% — STAT receipts arriving into an already-busy day lose out to
  earlier-arriving Routine/Priority receipts under pure FIFO.
- **Priority+EDD on-time rate: 99.6%** (259/260); STAT tier on-time 100%.
- **Relative improvement: 1.6%** overall, driven almost entirely by
  fixing the STAT-tier shortfall — this is a modest, believable
  improvement for a well-behaved synthetic scenario, not a large one.

## Run it

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python generate_data.py
python schedule.py
```
