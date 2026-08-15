"""
Schedules simulated material receipts against per-site daily processing-
hour capacity, comparing two strategies:

  1. FIFO baseline: process receipts in arrival order, greedily assigning
     each to the earliest day (>= arrival_day) with available capacity at
     its site, ignoring due date / priority.
  2. Priority + Earliest-Due-Date (EDD): sort by priority tier (STAT >
     Priority > Routine), then by due date within tier, before doing the
     same greedy day assignment.

Both strategies use the identical greedy day-assignment mechanic, so the
only thing that differs is *scheduling order* — this isolates the effect
of the ordering policy rather than comparing two different algorithms.

On-time rate is measured directly (assigned_day <= due_day), not assumed.
"""
import pandas as pd

PRIORITY_ORDER = {"STAT": 0, "Priority": 1, "Routine": 2}
HORIZON_DAYS = 30


def schedule(df_in_order, site_capacity):
    """Greedy day assignment. Caller must pass rows in the desired
    scheduling priority order; this function only does capacity-aware
    placement, not ordering."""
    remaining_capacity = {
        (site, day): cap
        for site, cap in site_capacity.items()
        for day in range(HORIZON_DAYS)
    }
    assigned_days = {}
    unscheduled = []

    for _, row in df_in_order.iterrows():
        site = row["site"]
        arrival = int(row["arrival_day"])
        hours = row["processing_hours"]
        placed = False
        for day in range(arrival, HORIZON_DAYS):
            if remaining_capacity[(site, day)] >= hours:
                remaining_capacity[(site, day)] -= hours
                assigned_days[row["receipt_id"]] = day
                placed = True
                break
        if not placed:
            unscheduled.append(row["receipt_id"])

    return assigned_days, unscheduled


def evaluate(df, assigned_days, unscheduled, label):
    df = df.copy()
    df["assigned_day"] = df["receipt_id"].map(assigned_days)
    df["scheduled"] = ~df["receipt_id"].isin(unscheduled)
    df["on_time"] = df["scheduled"] & (df["assigned_day"] <= df["due_day"])

    n = len(df)
    n_scheduled = int(df["scheduled"].sum())
    n_on_time = int(df["on_time"].sum())

    print(f"--- {label} ---")
    print(f"Receipts scheduled: {n_scheduled}/{n}")
    print(f"On-time (assigned_day <= due_day): {n_on_time}/{n} = {n_on_time / n:.1%}")
    by_priority = df.groupby("priority")["on_time"].mean()
    print("On-time rate by priority tier:")
    print(by_priority.round(3))
    print()
    return df, n_on_time / n


def main():
    receipts = pd.read_csv("receipts.csv")
    cap = pd.read_csv("site_capacity.csv")
    site_capacity = dict(zip(cap["site"], cap["capacity_per_day"]))

    # Strategy 1: FIFO by arrival day (ties broken by receipt_id)
    fifo_order = receipts.sort_values(["arrival_day", "receipt_id"])
    fifo_assigned, fifo_unscheduled = schedule(fifo_order, site_capacity)
    fifo_df, fifo_rate = evaluate(receipts, fifo_assigned, fifo_unscheduled, "FIFO baseline")

    # Strategy 2: Priority tier, then earliest due date, then arrival day
    receipts["_priority_rank"] = receipts["priority"].map(PRIORITY_ORDER)
    edd_order = receipts.sort_values(["_priority_rank", "due_day", "arrival_day"])
    edd_assigned, edd_unscheduled = schedule(edd_order, site_capacity)
    edd_df, edd_rate = evaluate(receipts, edd_assigned, edd_unscheduled, "Priority + EDD")

    pct_improvement = 100 * (edd_rate - fifo_rate) / fifo_rate
    print(f"On-time rate: FIFO={fifo_rate:.1%}, Priority+EDD={edd_rate:.1%}")
    print(f"Relative improvement: {pct_improvement:.1f}%")

    fifo_df.to_csv("fifo_schedule.csv", index=False)
    edd_df.to_csv("priority_edd_schedule.csv", index=False)

    with open("scheduling_results.txt", "w") as f:
        f.write(f"FIFO baseline on-time rate: {fifo_rate:.3f} ({int(fifo_rate*len(receipts))}/{len(receipts)})\n")
        f.write(f"Priority+EDD on-time rate: {edd_rate:.3f} ({int(edd_rate*len(receipts))}/{len(receipts)})\n")
        f.write(f"Relative improvement: {pct_improvement:.1f}%\n")
        f.write(f"FIFO unscheduled (capacity exhausted before due horizon): {len(fifo_unscheduled)}\n")
        f.write(f"Priority+EDD unscheduled: {len(edd_unscheduled)}\n")


if __name__ == "__main__":
    main()
