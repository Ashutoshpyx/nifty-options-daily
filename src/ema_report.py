"""Join the stock scanner to a dated NIFTY closing report."""
import datetime as dt

import pandas as pd

from . import ema_scanner as scan
from .data import atomic_write


SHEETS = ("BUY", "BUY - OVERSOLD", "SELL", "SELL - EXTENDED")
RULES = "weighted-rsi-v1"


def collect(day):
    """Download the original scanner's unadjusted daily bars in batches."""
    eligible = []
    statuses = {}
    symbols = scan.YAHOO_TICKERS
    for start in range(0, len(symbols), 25):
        batch = symbols[start:start + 25]
        try:
            quotes = scan.yf.download(batch, start="2012-01-01", end=day + dt.timedelta(days=1),
                                      interval="1d", group_by="ticker", auto_adjust=False,
                                      progress=False, threads=4, timeout=15)
        except Exception as err:
            print(f"EMA download failed for batch {start}: {err}")
            quotes = pd.DataFrame()
        for ticker in batch:
            statuses[ticker] = "Missing bars"
            if quotes.empty:
                continue
            if isinstance(quotes.columns, pd.MultiIndex):
                if ticker not in quotes.columns.get_level_values(0):
                    continue
                raw = quotes[ticker]
            elif len(batch) == 1:
                raw = quotes
            else:
                continue
            bars = scan.normalize_ohlcv_df(raw, ticker)
            if bars is None:
                continue
            bars = bars.dropna(subset=["high", "low"]).sort_values("date").drop_duplicates("date")
            bars = bars[bars.date.dt.date <= day]
            if bars.empty or bars.date.iloc[-1].date() != day:
                statuses[ticker] = "Missing session bar"
            elif len(bars) < scan.MIN_BARS:
                statuses[ticker] = "Fewer than 400 bars"
            else:
                bars = bars.copy()
                bars["date"] = pd.to_datetime(bars.date.dt.date)
                eligible.append(bars)
                statuses[ticker] = "Scanned"
    if not eligible:
        raise ValueError("No stocks with a session bar and 400 daily bars")
    signals = scan.apply_strategy_all(pd.concat(eligible, ignore_index=True))
    buy, sell, ext, oversold = scan.get_latest_signal_lists(signals)
    coverage = pd.DataFrame({"session": day.isoformat(), "ticker": list(statuses),
                             "status": list(statuses.values()), "rules": RULES})
    return [buy, oversold, sell, ext], coverage


def panels(day, lists, coverage):
    if set(coverage["session"].astype(str)) != {day.isoformat()}:
        raise ValueError("Scanner workbook session differs from the NIFTY report")
    total = len(coverage)
    scanned = int(coverage.status.eq("Scanned").sum())
    weighted = "rules" in coverage and coverage["rules"].eq(RULES).all()
    rsi_note = (" A and WATCH lists are ranked within grade by flexible RSI score; "
                "monthly 35%, weekly 40%, daily pullback 25%. Weekly and monthly "
                "RSI use the strictly previous calendar period. Reversal lists keep "
                "their original depth ranking." if weighted else
                " Archived scan uses the previous rules; RSI scores unavailable.")
    result = [("EMA Band + HalfTrend stock scan", [], [],
               f"{day:%d %b %Y} | Scanned {scanned} of {total} symbols in the supplied watchlist. "
               "WATCH means price is in the EMA band. A means the pullback and HalfTrend turn qualified. "
               "Stop is the HalfTrend line. Risk % is the signed distance from close to stop." + rsi_note)]
    for title, frame in zip(SHEETS, lists):
        columns = ["ticker", "close", "ht_line", "risk_pct_to_stop"]
        labels = ["Stock", "Close", "Stop", "Risk %"]
        if "grade" in frame:
            columns.insert(1, "grade")
            labels.insert(1, "Grade")
        if "rsi_score" in frame:
            columns.insert(2, "rsi_score")
            labels.insert(2, "RSI score /100")
        for col, label in [("setup_rsi_daily", "Setup RSI"), ("rsi_daily", "Daily RSI"),
                           ("rsi_weekly", "Weekly RSI"), ("rsi_monthly", "Monthly RSI"),
                           ("pct_below_ema400", "% below EMA400"), ("pct_above_ema100", "% above EMA100")]:
            if col in frame:
                columns.append(col)
                labels.append(label)
        rows = [[str(v).removesuffix(".NS") if col == "ticker" else str(v) if col == "grade"
                 else "unavailable" if pd.isna(v) else f"{v:,.2f}" for col, v in zip(columns, row)]
                for row in frame[columns].itertuples(index=False, name=None)]
        result.append(("EMA scan | " + title, labels, rows,
                       f"{len(rows)} matches among {scanned} scanned stocks."))
    return result


def session_panels(day, root, *, live, refresh=False):
    workbook = root / "reports" / "ema" / f"ema-{day}.xlsx"
    frames = None
    if workbook.is_file():
        try:
            frames = pd.read_excel(workbook, sheet_name=None)
        except (ValueError, OSError, KeyError) as err:
            print(f"Could not read {workbook}: {err}")
    current_rules = (frames is not None and "Coverage" in frames
                     and "rules" in frames["Coverage"] and frames["Coverage"]["rules"].eq(RULES).all())
    if live and (refresh or not current_rules):
        try:
            lists, coverage = collect(day)
            output = panels(day, lists, coverage)
            workbook.parent.mkdir(parents=True, exist_ok=True)

            def save(path):
                with path.open("wb") as stream:
                    scan.save_excel(stream, *lists, coverage)

            atomic_write(workbook, save)
            return output
        except Exception as err:
            print(f"EMA scan unavailable for {day}: {err}")
    if frames is not None:
        try:
            return panels(day, [frames[key] for key in SHEETS], frames["Coverage"])
        except (ValueError, OSError, KeyError) as err:
            print(f"Could not read {workbook}: {err}")
    return [("EMA Band + HalfTrend stock scan", [], [],
             f"Unavailable for {day}. No verified scanner results for this session.")]

