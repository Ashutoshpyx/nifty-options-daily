"""python -m src.backfill_volatility -- offline, atomic, one row per date."""
from argparse import Namespace
from filelock import FileLock
import pandas as pd

from . import build_report, data as D


def main():
    saved = D.PROJECT / "data/verified_v1"
    path = saved / "history/daily_metrics.csv"
    snapshots = sorted((saved / "snapshots").glob("nifty_fo_????-??-??.csv.gz"))
    if not snapshots:
        raise ValueError("No archived snapshots")
    # Same lock as exchange publication. Abort before replacing the CSV on any failure.
    with FileLock(str(saved / "build.lock"), timeout=300):
        log = pd.read_csv(path, index_col="date", float_precision="round_trip") if path.exists() else pd.DataFrame()
        if log.index.has_duplicates:
            raise ValueError("Duplicate dates in daily metrics")
        for snapshot in snapshots:
            date = snapshot.name[9:19]
            args = Namespace(replay=date, metrics_only=True, bhav_file=None, hist_file=None,
                             cash_file=None, part_file=None, contract_file=None, demo=False,
                             date=None, force=False)
            row = build_report.build(args)
            for field, value in row.items():
                log.loc[date, field] = value
            print(date, "verified", flush=True)
        log.index.name = "date"
        D.atomic_write(path, log.sort_index().to_csv)
        print(f"Updated {len(snapshots)} dates in {path}")


if __name__ == "__main__":
    main()
