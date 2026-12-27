"""Weekly EMA Band and HalfTrend signals, evaluated after each daily close."""
import numpy as np
import pandas as pd
import yfinance as yf

from .config import SCAN

# --------------------------------------------
# SETTINGS (change here, nothing else needed)
# --------------------------------------------
EMA_FAST, EMA_MED, EMA_SLOW = 100, 200, 400
MIN_BARS = 400            # minimum completed weekly candles for EMA 400
RECENT_BARS = 800         # HalfTrend only needs recent bars

ZONE_LOOKBACK = 5         # price was in the EMA band within last 5 weeks
TRIGGER_LOOKBACK = 5      # HalfTrend flipped within last 5 weeks

EXTENDED_PCT = 10.0       # "stretched" = close more than 10% above 100 EMA
OVERSOLD_PCT = 10.0       # "oversold"  = close more than 10% below 400 EMA

HT_AMPLITUDE = 2          # same as your Pine script
HT_ATR_LEN = 100



# --------------------------------------------
# 1) Static NSE symbol list
# --------------------------------------------
NSE_SYMBOLS = [
    "360ONE", "ABB", "ADANIGREEN", "AMBUJACEM", "DMART",
    "BAJAJHLDNG", "BHARATFORG", "BLUESTARCO", "CIPLA", "COROMANDEL",
    "BAJFINANCE", "FORTIS", "GODREJPROP", "HAVELLS", "HINDZINC",
    "IDFCFIRSTB", "IRCTC", "INFY", "JUBLFOOD", "LICHSGFIN",
    "M&M", "MOTILALOFS", "NATIONALUM", "POLICYBZR", "PIDILITIND",
    "PNB", "SHREECEM", "SBIN", "TATACOMM", "TATASTEEL",
    "TRENT", "VEDL", "COCHINSHIP", "ACC", "ADANIPORTS",
    "APOLLOHOSP", "AXISBANK", "BAJAJHFL", "BHEL", "BOSCHLTD",
    "COALINDIA", "CUMMINSIND", "EICHERMOT", "GAIL", "GRASIM",
    "HEROMOTOCO", "POWERINDIA", "IRB", "IRFC", "INDIGO",
    "KEI", "LTM", "MANKIND", "MPHASIS", "NESTLEIND",
    "PIIND", "POLYCAB", "RECLTD", "SHRIRAMFIN", "SAIL",
    "TCS", "TATATECH", "TIINDIA", "VMM", "ITCHOTELS",
    "APLAPOLLO", "ADANIPOWER", "ASHOKLEY", "BSE", "BANKBARODA",
    "BPCL", "BRITANNIA", "DLF", "ETERNAL", "GMRAIRPORT",
    "HCLTECH", "HINDALCO", "HUDCO", "IREDA", "JSWENERGY",
    "KPITTECH", "LT", "MARICO", "MUTHOOTFIN", "OBEROIRLTY",
    "PAGEIND", "PFC", "RVNL", "ENRIN", "SUNPHARMA",
    "TATACONSUM", "TECHM", "UPL", "IDEA", "AUBANK",
    "ATGL", "ASIANPAINT", "BAJAJ-AUTO", "BANKINDIA", "BHARTIARTL",
    "CGPOWER", "COFORGE", "DABUR", "EXIDEIND", "GLENMARK",
    "HDFCAMC", "HAL", "HYUNDAI", "ITC", "IGL",
    "JSWSTEEL", "KALYANKJIL", "LICI", "MARUTI", "NHPC",
    "ONGC", "PATANJALI", "POWERGRID", "RELIANCE", "SIEMENS",
    "SUPREMEIND", "TATAELXSI", "TITAN", "ULTRACEMCO", "VOLTAS",
    "ADANIENSOL", "ABCAPITAL", "ASTRAL", "BDL", "BHARTIHEXA",
    "CANBK", "COLPAL", "DIVISLAB", "NYKAA", "GODFRYPHLP",
    "HDFCBANK", "HINDPETRO", "ICICIBANK", "INDIANB", "INDUSTOWER",
    "JINDALSTEL", "KOTAKBANK", "LODHA", "MFSL", "NMDC",
    "OIL", "PERSISTENT", "PREMIERENE", "SBICARD", "SOLARINDS",
    "SUZLON", "TMPV", "TORNTPHARM", "UNIONBANK", "WAAREEENER",
    "ADANIENT", "ALKEM", "AUROPHARMA", "BAJAJFINSV", "BEL",
    "BIOCON", "CHOLAFIN", "CONCOR", "DIXON", "FEDERALBNK",
    "GODREJCP", "HDFCLIFE", "HINDUNILVR", "ICICIGI", "INDHOTEL",
    "INDUSINDBK", "JIOFIN", "LTF", "LUPIN", "MAXHEALTH",
    "NTPCGREEN", "PAYTM", "PHOENIXLTD", "PRESTIGE", "SBILIFE",
    "SONACOMS", "SWIGGY", "TATAPOWER", "TORNTPOWER", "UNITDSPR",
    "WIPRO", "DRREDDY", "IOC", "NAUKRI", "MRF",
    "MAZDOCK", "NTPC", "OFSS", "SRF", "TVSMOTOR",
    "VBL", "YESBANK", "M&MFIN", "MOTHERSON", "ZYDUSLIFE",
    "3MINDIA", "AIAENG", "AWL", "ABBOTINDIA", "AJANTPHARM",
    "APARINDS", "APOLLOTYRE", "BALKRISIND", "MAHABANK", "BERGEPAINT",
    "CRISIL", "DALBHARAT", "DEEPAKNTR", "ENDURANCE", "ESCORTS",
    "FACT", "GVT&D", "GICRE", "GLAXO", "MEDANTA",
    "GODREJIND", "FLUOROCHEM", "HEXT", "HONAUT",
    "ICICIPRULI", "IDBI", "IOB", "IPCALAB", "JKCEMENT",
    "JSWINFRA", "JSL", "KPRMILL", "LTTS", "LINDEINDIA",
    "LLOYDSME", "NLCINDIA", "NAM-INDIA", "PETRONET", "PGHH",
    "SJVN", "SCHAEFFLER", "SUNDARMFIN", "SYNGENE", "TATAINVEST",
    "NIACL", "THERMAX", "UCOBANK", "UNOMINDA", "UBL"
]

YAHOO_TICKERS = [s + ".NS" for s in NSE_SYMBOLS]


# --------------------------------------------
# 2) Normalize OHLCV from yfinance data
# --------------------------------------------
def normalize_ohlcv_df(raw_df, ticker):
    if raw_df is None or raw_df.empty:
        print(f"[SKIP] No data for {ticker}")
        return None

    df = raw_df.reset_index()

    flat_cols = []
    for c in df.columns:
        if isinstance(c, tuple):
            parts = [str(x) for x in c if x is not None and str(x) != ""]
            name = "_".join(parts) if parts else "col"
            flat_cols.append(name.lower())
        else:
            flat_cols.append(str(c).lower())
    df.columns = flat_cols

    date_col = next((c for c in df.columns if "date" in c), None)
    if date_col is None:
        print(f"[SKIP] No date column for {ticker}, cols={df.columns.tolist()}")
        return None

    def find_col(prefix):
        for c in df.columns:
            if c.split("_")[0] == prefix:
                return c
        return None

    cols = {k: find_col(k) for k in ["open", "high", "low", "close", "volume"]}
    if any(v is None for v in cols.values()):
        print(f"[SKIP] Missing OHLCV for {ticker}, cols={df.columns.tolist()}")
        return None

    out = pd.DataFrame({
        "ticker": ticker,
        "date":   df[date_col],
        "open":   df[cols["open"]],
        "high":   df[cols["high"]],
        "low":    df[cols["low"]],
        "close":  df[cols["close"]],
        "volume": df[cols["volume"]],
    })
    out = out.dropna(subset=["open", "close"])
    if out.empty:
        print(f"[SKIP] Empty after cleaning for {ticker}")
        return None
    return out


# --------------------------------------------
# 4) HalfTrend (port of your Pine script)
#    trend = 0 -> UP (blue), trend = 1 -> DOWN (red)
#    ht    = the HalfTrend line itself (used as stop loss)
# --------------------------------------------
def halftrend(high, low, close, amplitude=HT_AMPLITUDE, atr_len=HT_ATR_LEN):
    h, l, c = pd.Series(high), pd.Series(low), pd.Series(close)

    prev_c = c.shift(1)
    tr = pd.concat([h - l, (h - prev_c).abs(), (l - prev_c).abs()], axis=1).max(axis=1)
    # not used for the line itself, kept so you can add the ATR ribbon later
    _atr2 = (tr.ewm(alpha=1 / atr_len, adjust=False).mean() / 2).to_numpy()

    hi_p = h.rolling(amplitude).max().to_numpy()    # highest high of last N bars
    lo_p = l.rolling(amplitude).min().to_numpy()    # lowest low of last N bars
    hi_ma = h.rolling(amplitude).mean().to_numpy()
    lo_ma = l.rolling(amplitude).mean().to_numpy()
    hv, lv, cv = h.to_numpy(), l.to_numpy(), c.to_numpy()

    n = len(cv)
    trend = np.zeros(n, dtype=int)
    ht = np.full(n, np.nan)

    cur, nxt = 0, 0
    max_low, min_high = lv[0], hv[0]
    up, down = 0.0, 0.0

    for i in range(1, n):
        if np.isnan(hi_p[i]):
            trend[i] = cur
            continue

        prev = cur
        if nxt == 1:
            max_low = max(lo_p[i], max_low)
            if hi_ma[i] < max_low and cv[i] < lv[i - 1]:
                cur, nxt = 1, 0
                min_high = hi_p[i]
        else:
            min_high = min(hi_p[i], min_high)
            if lo_ma[i] > min_high and cv[i] > hv[i - 1]:
                cur, nxt = 0, 1
                max_low = lo_p[i]

        if cur == 0:
            up = down if prev != 0 else max(max_low, up)
            ht[i] = up
        else:
            down = up if prev != 1 else min(min_high, down)
            ht[i] = down

        trend[i] = cur

    return trend, ht


# --------------------------------------------
# 5) Merged strategy for one stock
# --------------------------------------------
def setup_indices(zone_today, flip, zone_n, trigger_n):
    """For every bar, identify the most recent qualifying zone before its flip.

    -1 means no ordered setup. Both the zone and direction flip must be in
    their original lookback windows. Never read beyond the current bar.
    """
    z = zone_today.to_numpy()
    f = flip.to_numpy()
    out = np.full(len(z), -1, dtype=int)
    for i in range(len(z)):
        z_start = max(0, i - zone_n + 1)
        zones = z_start + np.flatnonzero(z[z_start:i+1])
        if not len(zones):
            continue
        f_start = max(zones[0], i - trigger_n + 1)
        flips = f_start + np.flatnonzero(f[f_start:i+1])
        if len(flips):
            out[i] = zones[zones <= flips[-1]][-1]
    return out


def ordered_setup(zone_today, flip, zone_n, trigger_n):
    return setup_indices(zone_today, flip, zone_n, trigger_n) >= 0


def recent_any(flag, n):
    """True if flag was True at any point in the last n bars (incl. today)."""
    return flag.astype(int).rolling(n, min_periods=1).max().astype(bool)


def wilder_rsi(close, period):
    """Wilder RSI with a simple-average seed followed by Wilder smoothing.

    A missing observation breaks the sequence; never use a future bar.
    """
    delta = close.diff().to_numpy(dtype=float)
    out = np.full(len(close), np.nan)
    gains = losses = 0.0
    count = 0
    for i, change in enumerate(delta):
        if not np.isfinite(change):
            gains = losses = 0.0
            count = 0
            continue
        gain, loss = max(change, 0.), max(-change, 0.)
        if count < period:
            gains += gain
            losses += loss
            count += 1
            if count < period:
                continue
            gains /= period
            losses /= period
        else:
            gains = (gains*(period-1) + gain)/period
            losses = (losses*(period-1) + loss)/period
        out[i] = 50. if gains == losses == 0 else 100. if losses == 0 else 100-100/(1+gains/losses)
    return pd.Series(out, index=close.index)


def prior_period_rsi(dates, close, freq, period):
    """Map each daily bar to the RSI of its strictly previous calendar period.

    Group daily closes by calendar week ending Friday or calendar month.
    The current period is excluded even on its last observed session, so an
    early-week/month bar cannot read an eventual period-end closing price.
    """
    buckets = pd.to_datetime(dates).dt.to_period(freq)
    history = close.groupby(buckets).last()
    history = history.reindex(pd.period_range(history.index.min(), history.index.max(), freq=freq))
    rsi = wilder_rsi(history, period)
    return (buckets-1).map(rsi)


def rsi_score(monthly, weekly, daily, side):
    """Flexible 0-100 ranking. Missing RSI produces a missing score.

    Trend contribution is proportional to RSI for BUY, 100-RSI for SELL.
    The daily contribution peaks within the preferred pullback/bounce band;
    it falls linearly to zero outside that band, without excluding the stock.
    """
    if side not in ("buy", "sell"):
        raise ValueError("Expected buy or sell")
    if side == "sell":
        monthly, weekly = 100-monthly, 100-weekly
    low, high = SCAN["long_daily_rsi" if side == "buy" else "short_daily_rsi"]
    distance = np.maximum(np.maximum(low-daily, daily-high), 0.)
    daily_points = 100*np.maximum(0., 1-distance/SCAN["daily_rsi_falloff"])
    return (SCAN["rsi_monthly_weight"]*monthly + SCAN["rsi_weekly_weight"]*weekly
            + SCAN["rsi_daily_weight"]*daily_points)


def weekly_bars(df_symbol):
    """One Monday-Sunday OHLC bar per observed trading week, dated by its last session.

    Keep daily RSI on the actual last day of each candle. Higher timeframes
    use the preceding completed week/month as in the original ranking.
    Compute these on daily data so monthly cutoffs inside a week are correct.
    """
    d = df_symbol.sort_values("date").drop_duplicates("date").reset_index(drop=True).copy()
    d["date"] = pd.to_datetime(d["date"])
    period = SCAN["rsi_period"]
    d["rsi_daily"] = wilder_rsi(d["close"], period)
    d["rsi_weekly"] = prior_period_rsi(d["date"], d["close"], "W-SUN", period)
    d["rsi_monthly"] = prior_period_rsi(d["date"], d["close"], "M", period)
    group = d.groupby(d.date.dt.to_period("W-SUN"), sort=True)
    # tail(1) preserves unavailable RSI on the actual last session.
    w = group.tail(1).copy()
    w["open"] = group["open"].first().to_numpy()
    w["high"] = group["high"].max().to_numpy()
    w["low"] = group["low"].min().to_numpy()
    w["volume"] = group["volume"].sum(min_count=1).to_numpy()
    return w.reset_index(drop=True)


def apply_strategy_group(df_symbol):
    return weekly_signals(weekly_bars(df_symbol))


def weekly_signals(candles):
    """EMA lengths, HalfTrend and both setup windows count weekly bars."""
    df = candles.copy().reset_index(drop=True)

    # ---- EMAs ----
    df["ema_fast"] = df["close"].ewm(span=EMA_FAST, adjust=False).mean()
    df["ema_medium"] = df["close"].ewm(span=EMA_MED, adjust=False).mean()
    df["ema_slow"] = df["close"].ewm(span=EMA_SLOW, adjust=False).mean()

    bull_stack = (df["ema_fast"] >= df["ema_medium"]) & (df["ema_medium"] >= df["ema_slow"])
    bear_stack = (df["ema_fast"] <= df["ema_medium"]) & (df["ema_medium"] <= df["ema_slow"])
    in_buy_band = (df["close"] >= df["ema_slow"]) & (df["close"] <= df["ema_medium"])
    in_sell_band = (df["close"] >= df["ema_medium"]) & (df["close"] <= df["ema_slow"])

    zone_buy_today = bull_stack & in_buy_band
    zone_sell_today = bear_stack & in_sell_band

    # Trend still intact TODAY (price has not broken the 400 EMA against us)
    buy_trend_ok = bull_stack & (df["close"] >= df["ema_slow"])
    sell_trend_ok = bear_stack & (df["close"] <= df["ema_slow"])

    # ---- HalfTrend on recent bars only ----
    df["ht_trend"] = np.nan
    df["ht_line"] = np.nan

    r = df.tail(RECENT_BARS)
    t, line = halftrend(r["high"].to_numpy(), r["low"].to_numpy(), r["close"].to_numpy())
    df.loc[r.index, "ht_trend"] = t
    df.loc[r.index, "ht_line"] = line

    ht_up = df["ht_trend"] == 0
    ht_down = df["ht_trend"] == 1
    ht_up_flip = ht_up & (df["ht_trend"].shift(1) == 1)
    ht_down_flip = ht_down & (df["ht_trend"].shift(1) == 0)

    # ---- BUY: dip first, HalfTrend turn up second ----
    df["buy_zone"] = recent_any(zone_buy_today, ZONE_LOOKBACK)
    buy_setup = setup_indices(zone_buy_today, ht_up_flip, ZONE_LOOKBACK, TRIGGER_LOOKBACK)
    df["buy_trigger"] = (buy_setup >= 0) & ht_up & buy_trend_ok

    # ---- SELL: bounce first, HalfTrend turn down second ----
    df["sell_zone"] = recent_any(zone_sell_today, ZONE_LOOKBACK)
    sell_setup = setup_indices(zone_sell_today, ht_down_flip, ZONE_LOOKBACK, TRIGGER_LOOKBACK)
    df["sell_trigger"] = (sell_setup >= 0) & ht_down & sell_trend_ok

    # ---- Grades ----
    def grade(zone, trigger, zone_today):
        return np.where(zone & trigger, "A",
               np.where(zone_today & ~trigger, "WATCH", ""))

    df["buy_grade"] = grade(df["buy_zone"], df["buy_trigger"], zone_buy_today)
    df["sell_grade"] = grade(df["sell_zone"], df["sell_trigger"], zone_sell_today)

    # Score the daily RSI at the qualifying zone before the HalfTrend flip.
    # A WATCH candidate uses the current weekly close's RSI; rankings never override the
    # original EMA and HalfTrend eligibility rules.
    for side, setups in (("buy", buy_setup), ("sell", sell_setup)):
        confirmed = df[side+"_grade"].eq("A").to_numpy()
        watch = df[side+"_grade"].eq("WATCH").to_numpy()
        setup_rsi = np.full(len(df), np.nan)
        setup_rsi[confirmed] = df["rsi_daily"].to_numpy()[setups[confirmed]]
        setup_rsi[watch] = df.loc[watch, "rsi_daily"].to_numpy()
        df[side+"_setup_rsi"] = setup_rsi
        df[side+"_rsi_score"] = rsi_score(df["rsi_monthly"], df["rsi_weekly"], setup_rsi, side)

    # ---- Extended SELL: > EXTENDED_PCT above 100 EMA and HalfTrend bearish ----
    df["pct_above_ema100"] = (df["close"] / df["ema_fast"] - 1) * 100
    df["sell_extended"] = (df["pct_above_ema100"] > EXTENDED_PCT) & ht_down

    # ---- Oversold BUY: > OVERSOLD_PCT below 400 EMA and HalfTrend turned bullish ----
    df["pct_below_ema400"] = (1 - df["close"] / df["ema_slow"]) * 100
    df["buy_oversold"] = (
        (df["pct_below_ema400"] > OVERSOLD_PCT)
        & recent_any(ht_up_flip, TRIGGER_LOOKBACK) & ht_up
    )

    # Not enough history -> no signals
    warmup = df.index < MIN_BARS - 1
    df.loc[warmup, ["buy_grade", "sell_grade"]] = ""
    df.loc[warmup, ["sell_extended", "buy_oversold"]] = False

    # Risk view: stop = HalfTrend line
    df["buy_risk_pct"] = (df["close"] - df["ht_line"]) / df["close"] * 100
    df["sell_risk_pct"] = (df["ht_line"] - df["close"]) / df["close"] * 100
    return df


def apply_strategy_all(df_daily):
    frames = [apply_strategy_group(g) for _, g in df_daily.groupby("ticker")]
    return pd.concat(frames, ignore_index=True)


# --------------------------------------------
# 6) Latest BUY, SELL and SELL-EXTENDED lists
# --------------------------------------------
GRADE_ORDER = {"A": 0, "WATCH": 1}


def get_latest_signal_lists(df_signals):
    last_date = df_signals["date"].max()
    d = df_signals[df_signals["date"] == last_date]

    base = ["ticker", "date", "close", "ema_fast", "ema_medium", "ema_slow", "ht_line", "rsi_daily", "rsi_weekly", "rsi_monthly"]

    def build(side):
        x = d[d[f"{side}_grade"] != ""].copy()
        x["rank"] = x[f"{side}_grade"].map(GRADE_ORDER)
        cols = base + [f"{side}_grade", f"{side}_zone", f"{side}_trigger",
                       f"{side}_risk_pct", f"{side}_setup_rsi", f"{side}_rsi_score"]
        x = x.sort_values(["rank", f"{side}_rsi_score", "ticker"],
                          ascending=[True, False, True], na_position="last")[cols].reset_index(drop=True)
        return x.rename(columns={f"{side}_grade": "grade",
                                 f"{side}_zone": "zone",
                                 f"{side}_trigger": "trigger",
                                 f"{side}_risk_pct": "risk_pct_to_stop",
                                 f"{side}_setup_rsi": "setup_rsi_daily",
                                 f"{side}_rsi_score": "rsi_score"})

    buy_list = build("buy")
    sell_list = build("sell")

    # Extended list: skip anything already in the main SELL list
    ext = d[d["sell_extended"]].copy()
    ext = ext[~ext["ticker"].isin(sell_list["ticker"])]
    ext_cols = base + ["pct_above_ema100", "sell_risk_pct"]
    ext = (ext.sort_values("pct_above_ema100", ascending=False)[ext_cols]
              .reset_index(drop=True)
              .rename(columns={"sell_risk_pct": "risk_pct_to_stop"}))

    # Oversold list: skip anything already in the main BUY list
    osd = d[d["buy_oversold"]].copy()
    osd = osd[~osd["ticker"].isin(buy_list["ticker"])]
    osd_cols = base + ["pct_below_ema400", "buy_risk_pct"]
    osd = (osd.sort_values("pct_below_ema400", ascending=False)[osd_cols]
              .reset_index(drop=True)
              .rename(columns={"buy_risk_pct": "risk_pct_to_stop"}))

    return buy_list, sell_list, ext, osd


# --------------------------------------------
# 7) Excel file
# --------------------------------------------
def save_excel(path, buy_list, buy_osd, sell_list, sell_ext, coverage):
    with pd.ExcelWriter(path, engine="openpyxl") as xw:
        buy_list.to_excel(xw, sheet_name="BUY", index=False)
        buy_osd.to_excel(xw, sheet_name="BUY - OVERSOLD", index=False)
        sell_list.to_excel(xw, sheet_name="SELL", index=False)
        sell_ext.to_excel(xw, sheet_name="SELL - EXTENDED", index=False)
        coverage.to_excel(xw, sheet_name="Coverage", index=False)
        for sheet in xw.sheets.values():
            sheet.freeze_panes = "A2"
            sheet.auto_filter.ref = sheet.dimensions
            for column in sheet.columns:
                width = max(len(str(c.value)) if c.value is not None else 0 for c in column)
                sheet.column_dimensions[column[0].column_letter].width = width + 3


