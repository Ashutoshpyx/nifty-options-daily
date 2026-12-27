"""Join the stock scanner to a dated NIFTY closing report."""
import datetime as dt

import pandas as pd

from . import ema_scanner as scan
from .data import atomic_write


SHEETS = ("BUY", "BUY - OVERSOLD", "SELL", "SELL - EXTENDED")
DAILY_RULES = "weighted-rsi-v1"
RULES = "weekly-ema-ht-v1"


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
    return weekly_lists(day, eligible, statuses)


def _label(row):
    """Show changes in either direction, including setups that disappeared."""
    tags = [side.upper() + " " + row[side+"_grade"] for side in ("buy", "sell")
            if row[side+"_grade"]]
    if row.buy_oversold and not row.buy_grade:
        tags.append("Oversold BUY")
    if row.sell_extended and not row.sell_grade:
        tags.append("Extended SELL")
    return " / ".join(tags) or "No setup"


def weekly_lists(day, eligible, statuses):
    """Refresh daily. Never put an unfinished candle in the confirmed lists."""
    today = pd.Timestamp(day)
    forming = today.weekday() < 4
    # Before Friday, use the preceding week. With no Friday market data,
    # its final observed session becomes confirmed once the week rolls over.
    target = today.to_period("W-SUN") - int(forming)
    frames = {bars.ticker.iat[-1]: scan.weekly_bars(bars) for bars in eligible}
    # All symbols must refer to the same observed market close. A missing
    # stock bar may not silently replace the latest week with a stale week.
    end = max((date for w in frames.values() for date in w.date.tail(2)
               if date.to_period("W-SUN") == target), default=None)
    rows, audit = [], []
    for ticker, status in statuses.items():
        item = dict(session=day.isoformat(), ticker=ticker, status=status, rules=RULES,
                    confirmed_through=end.date().isoformat() if end is not None else "")
        audit.append(item)
        if ticker not in frames:
            continue
        bars = frames[ticker]
        closed = bars.iloc[:-1] if forming else bars
        item["weekly_bars"] = len(closed)
        item["latest_close"] = bars.close.iat[-1]
        if len(closed) < scan.MIN_BARS:
            item["status"] = "Fewer than 400 completed weeks"
            continue
        if end is None or closed.date.iat[-1] != end:
            item["status"] = "Missing weekly close"
            continue
        # Evaluate separately so a provisional bar cannot alter the starting
        # point of the trailing 800-week HalfTrend calculation.
        last = scan.weekly_signals(closed).tail(1)
        rows.append(last)
        row = last.iloc[0]
        item.update(status="Scanned", confirmed=_label(row), weekly_close=row.close,
                    ema100=row.ema_fast, ema200=row.ema_medium, ema400=row.ema_slow,
                    halftrend=row.ht_line, direction="Up" if row.ht_trend == 0 else "Down")
        if forming:
            live = scan.weekly_signals(bars).iloc[-1]
            item.update(forming=_label(live), forming_ht=live.ht_line,
                        forming_direction="Up" if live.ht_trend == 0 else "Down",
                        forming_ema100=live.ema_fast, forming_ema200=live.ema_medium,
                        forming_ema400=live.ema_slow)
    if not rows:
        raise ValueError("No symbols with 400 completed weeks and a verified weekly close")
    coverage = pd.DataFrame(audit)
    buy, sell, ext, oversold = scan.get_latest_signal_lists(pd.concat(rows, ignore_index=True))
    lists = [buy, oversold, sell, ext]
    prices = coverage.set_index("ticker").latest_close
    for frame in lists:
        frame["latest_close"] = frame.ticker.map(prices)
    return lists, coverage


def panels(day, lists, coverage):
    if set(coverage["session"].astype(str)) != {day.isoformat()}:
        raise ValueError("Scanner workbook session differs from the NIFTY report")
    total = len(coverage)
    scanned = int(coverage.status.eq("Scanned").sum())
    weekly = "rules" in coverage and coverage["rules"].eq(RULES).all()
    weighted = weekly or ("rules" in coverage and coverage["rules"].eq(DAILY_RULES).all())
    rsi_note = (" A and WATCH lists are ranked within grade by flexible RSI score; "
                "monthly 35%, weekly 40%, daily pullback 25%. Weekly and monthly "
                "RSI use the strictly previous calendar period. Reversal lists keep "
                "their original depth ranking." if weighted else
                " Archived scan uses the previous rules; RSI scores unavailable.")
    headline = f"{day:%d %b %Y} | Scanned {scanned} of {total} symbols in the supplied watchlist. "
    if weekly:
        through = pd.Timestamp(coverage["confirmed_through"].iloc[0])
        if pd.isna(through) or through.date() > day:
            raise ValueError("Invalid weekly close date")
        headline += (f"Weekly signals through {through:%d %b %Y}. Daily refresh. "
                     "EMA 100/200/400, HalfTrend and reversal screens use completed weekly candles. "
                     "A requires a band close then a HalfTrend turn within five weekly bars. "
                     "WATCH means the weekly close is in the band. Close and signed risk use the "
                     "confirmed week. Latest is the current session close. "
                     "The weekly HalfTrend line is a reference level. At least 400 weeks required.")
    else:
        headline += ("Archived daily scan. WATCH means price is in the EMA band. "
                     "A means the pullback and HalfTrend turn qualified. "
                     "Stop is the HalfTrend line. Risk % is the signed distance from close to stop.")
    result = [("EMA Band + HalfTrend stock scan", [], [], headline + rsi_note)]
    for title, frame in zip(SHEETS, lists):
        columns = ["ticker", "close", "ht_line", "risk_pct_to_stop"]
        labels = ["Stock", "Close", "Stop", "Risk %"]
        if weekly:
            labels[2] = "Weekly HalfTrend"
            columns += ["latest_close", "ema_fast", "ema_medium", "ema_slow"]
            labels += ["Latest", "Weekly EMA 100", "Weekly EMA 200", "Weekly EMA 400"]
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
    if weekly and "forming" in coverage:
        # Keep previews out of the confirmed A/WATCH counts, ranks and stops.
        changes = coverage[coverage.status.eq("Scanned") & coverage.forming.notna()
                           & coverage.forming.ne(coverage.confirmed)]
        preview = [[r.ticker.removesuffix(".NS"), f"{r.confirmed} to {r.forming}",
                    f"{r.latest_close:,.2f}", f"{r.forming_ht:,.2f}",
                    f"{r.forming_ema100:,.2f}", f"{r.forming_ema200:,.2f}", f"{r.forming_ema400:,.2f}"]
                   for r in changes.itertuples()]
        result.append(("EMA scan | Forming this week (unconfirmed)",
                       ["Stock", "Grade", "Close", "Forming HalfTrend", "EMA 100", "EMA 200", "EMA 400"],
                       preview, "Changes since the last weekly close. These may disappear before confirmation."))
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
    if frames is not None and (not live or current_rules):
        # Historical workbooks keep their original rules. Never substitute
        # a previous daily scan for a failed live weekly scan.
        try:
            return panels(day, [frames[key] for key in SHEETS], frames["Coverage"])
        except (ValueError, OSError, KeyError) as err:
            print(f"Could not read {workbook}: {err}")
    return [("EMA Band + HalfTrend stock scan", [], [],
             f"Unavailable for {day}. No verified scanner results for this session.")]

