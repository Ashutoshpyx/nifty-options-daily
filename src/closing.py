"""15-day closing screen and report tables shared by HTML and Markdown."""
import datetime as dt

import numpy as np
import pandas as pd

from . import advanced as X, analysis as A
from .config import QUALITY_F_SPREAD_HARD

HOLD_DAYS = 15
MIN_VOLUME = 50  # traded contracts at every chosen strike
MIN_IV_EDGE = 1.0  # percentage points, required on BOTH sides for calendar preference


def schedule(day):
    """Plan in weekdays, without assuming future closures are known.

    The next weekday is the estimated entry. Keep the 15 calendar day
    horizon, rolling a weekend target back to Friday. These projected
    dates never replace the actual expiries listed in the option chain.
    """
    entry = (pd.Timestamp(day) + pd.offsets.BDay(1)).date()
    target = entry + dt.timedelta(days=HOLD_DAYS)
    exit_day = pd.offsets.BDay().rollback(pd.Timestamp(target)).date()
    return entry, target, exit_day


def traded(chain, side):
    return ((chain[side + "_vol"] >= MIN_VOLUME) & (chain[side + "_oi"] > 0)
            & (chain[side + "_px"] > 0) & chain[side + "_iv"].gt(0))


def candidates(front, back, spot, move, tech, calendar):
    result = {}
    for side, sign, trend in [("pe", -1, "Downtrend"), ("ce", 1, "Uptrend")]:
        dist = sign * (front.index - spot)
        trend_side = tech["trend"] == trend
        offset = 0.25 * tech["atr"] if trend_side else 0
        liquid = traded(front, side)
        allowed = liquid & (dist >= move + offset) & (dist <= 2 * move + offset)
        if calendar:
            allowed &= traded(back, side).reindex(front.index, fill_value=False)
        pool = front.loc[allowed].copy()
        pool["added"] = pool[side + "_doi"] > 0
        pool = pool.sort_values(["added", side + "_oi", side + "_doi"], ascending=False)
        for strike, row in pool.iterrows():
            leg = dict(k=strike, oi=row[side+"_oi"], change=row[side+"_doi"],
                       volume=row[side+"_vol"], iv=100*row[side+"_iv"])
            if calendar:
                leg.update(far_iv=100*back.at[strike, side+"_iv"], far_vol=back.at[strike, side+"_vol"])
            else:
                width = 500 if trend_side else 200
                wing = strike + sign * width
                if wing not in front.index or not liquid.loc[wing]:
                    continue
                leg.update(wing=wing, wing_vol=front.at[wing, side+"_vol"])
            result[side] = leg
            break
    return result if len(result) == 2 else {}


def preference(ic, cal, tech, vs, pcr, flow):
    if vs["chg5_pct"] >= 10:
        return "Wait", "VIX rose at least 10% over five sessions. Both structures have short near-expiry options."
    calm = tech["adx"] < 22 and vs["pctile"] <= 50 and 0.8 <= pcr <= 1.3
    if cal and calm and all(v["iv"] - v["far_iv"] >= MIN_IV_EDGE for v in cal.values()):
        if flow == "incomplete":
            return "Wait", "The ratio-calendar screen qualifies, but institutional data is incomplete."
        if flow == "directional":
            return ("Iron condor" if ic else "Wait"), "Cash flows and index-futures positioning lean in the same direction. The ratio calendar has an extra short on each side."
        return "2:1 ratio calendar", "Low trend strength, balanced PCR and lower-half VIX coincide with at least a one-point near-IV premium on each side."
    if ic:
        checks = []
        if tech["adx"] >= 22:
            checks.append(f"ADX {tech['adx']:.1f} exceeds the range filter")
        if vs["pctile"] > 50:
            checks.append(f"VIX is at percentile {vs['pctile']:.0f}")
        if not 0.8 <= pcr <= 1.3:
            checks.append(f"PCR {pcr:.2f} is outside the balanced range")
        if not cal:
            checks.append("the required calendar legs lack qualifying quotes or matching lots")
        elif min(v["iv"]-v["far_iv"] for v in cal.values()) < MIN_IV_EDGE:
            checks.append("the smaller near/far IV gap is below one vol point")
        return "Iron condor", "Prefer the protected wings because " + ", ".join(checks) + "."
    return "Wait", "A complete condor was unavailable and the ratio-calendar filters did not all qualify."


def fmt(value, pattern):
    return format(value, pattern) if pd.notna(value) and np.isfinite(value) else "unavailable"


def analyse(day, opts, exps, chains, infos, mets, hist, ts, vs, cash, long_pct, *, selection=None):
    entry, target, exit_day = schedule(day)
    dates = sorted(e for e in exps if e.date() > exit_day)[:2]
    if len(dates) < 2:
        raise ValueError("Two listed expiries after the planned exit are required")
    A.validate_expiries(dates, opts["XpryDt"].unique())
    for expiry in dates:
        if expiry not in chains:
            chains[expiry], infos[expiry] = A.build_chain(opts, expiry, day)
            mets[expiry] = A.chain_metrics(chains[expiry], infos[expiry], expiry, False)
        if infos[expiry]["f_spread_pct"] > QUALITY_F_SPREAD_HARD:
            raise ValueError(f"Unreliable put-call forward for {expiry:%d %b}")
    front, back = dates
    spot = ts["close"]
    move = spot * vs["vix"] / 100 * np.sqrt(HOLD_DAYS / 365)
    args = (chains[front], chains[back], spot, move, ts)
    ic = candidates(*args, False)
    cal = candidates(*args, True) if infos[front]["lot"] == infos[back]["lot"] else {}
    fii, dii = (cash.get(key, np.nan) for key in ("fii_net", "dii_net"))
    flow = "mixed"
    if not np.isfinite([fii, dii, long_pct]).all():
        flow = "incomplete"
    elif (fii + dii > 0 and long_pct >= 65) or (fii + dii < 0 and long_pct <= 35):
        flow = "directional"
    chosen, reason = preference(ic, cal, ts, vs, mets[front]["pcr_oi"], flow)
    summary = [
        ("Watchlist preference", chosen), ("Reason", reason),
        ("Entry / target / planned exit", f"{entry:%d %b %Y} / {target:%d %b %Y} / {exit_day:%d %b %Y}"),
        ("Date assumptions", "Entry, exit and session counts are weekday estimates. Confirm market closures before trading. Expiries come from listed contracts."),
        ("Short / following expiry", f"{front:%d %b %Y} / {back:%d %b %Y}"),
        ("15-day NIFTY range", f"{spot-move:,.0f} to {spot+move:,.0f} (±{move:,.0f})"),
        ("Closing technicals", f"NIFTY {spot:,.2f} ({ts['chg_pct']:+.2f}%) · {ts['trend']} · RSI {ts['rsi']:.1f} · ADX {ts['adx']:.1f}"),
        ("India VIX", f"{vs['vix']:.2f} · percentile {vs['pctile']:.0f} · five-session change {vs['chg5_pct']:+.1f}%"),
        ("Institutional positioning", f"{flow.capitalize()} · FII cash {fmt(fii,'+,.0f')} and DII cash {fmt(dii,'+,.0f')} crore · FII index futures long share {fmt(long_pct,'.1f')}%"),
    ]
    levels = []
    for expiry in dates:
        m = mets[expiry]
        def strikes(key):
            return ", ".join(f"{k:,.0f} ({v/1e5:.2f}L)" for k,v in m[key] if v > 0) or "None"
        levels.append([f"{expiry:%d %b}",f"{m['pcr_oi']:.2f}",strikes("support"),strikes("resist"),
                       strikes("fresh_put_writing"),strikes("fresh_call_writing")])
    windows = X.window_stats(hist, X.trading_days_to(entry-dt.timedelta(days=1), exit_day))
    panels = [("15-day decision", ["Reading", "At the close"], summary,
               "VIX band = closing NIFTY × annualised VIX / 100 × √(15/365), on either side of spot. The index can cross this band during the holding period."),
              ("15-day support, resistance and OI build-up",
               ["Expiry","OI PCR","Put support","Call resistance","Put OI added","Call OI added"], levels,
               "Figures in parentheses are underlying units in lakh. PCR uses total put OI divided by total call OI for the listed expiry.")]
    for name, legs in [("Iron condor", ic), ("Two-sided 2:1 ratio calendar", cal)]:
        rows = []
        for side, leg in legs.items():
            k = leg["k"]
            label = side.upper()
            calendar = "far_iv" in leg
            sell = f"Sell {2 if calendar else 1} × {k:,.0f} {label} · {front:%d %b}"
            buy = f"Buy 1 × {leg.get('wing', k):,.0f} {label} · {(back if calendar else front):%d %b}"
            far_vol = leg["far_vol" if calendar else "wing_vol"]
            touch = "Unavailable"
            if windows:
                hits = windows["dn" if side=="pe" else "up"] >= abs(k/spot-1)
                touch = f"{hits.mean():.0%} ({len(hits)} windows)"
            row = [sell, buy, f"{abs(k/spot-1):.1%}", f"{leg['oi']:,.0f} ({leg['change']:+,.0f})",
                   f"{leg['volume']:,.0f} / {far_vol:,.0f}", touch]
            if calendar:
                row.append(f"{leg['iv']:.2f}% / {leg['far_iv']:.2f}% ({leg['iv']-leg['far_iv']:+.2f} pts)")
            rows.append(row)
        headers = ["Short leg","Long leg","Short distance","Short OI (change)","Volume short / long","Past short touches"]
        note = "Touch rates use overlapping historical windows matched to the estimated weekday count through the planned exit."
        if name.startswith("Two"):
            headers.append("Near / far IV (gap)")
            note += " Selling two near lots and buying one far lot on each side leaves uncapped upside exposure."
        if not rows:
            note = "No complete structure qualifies under the strike, expiry and liquidity filters. " + note
        panels.append((name, headers, rows, note))
    # Hand the exact selections and touch windows to the read-only overlay.
    if selection is not None:
        selection.update(entry=entry, exit=exit_day, front=front, back=back, spot=spot,
                         move=move, ic=ic, cal=cal, chosen=chosen, windows=windows,
                         adx=ts["adx"], trend=ts["trend"], atr=ts["atr"], pcr=mets[front]["pcr_oi"], flow=flow)
    return panels


def markdown(day, panels):
    lines = [f"# NIFTY closing report | {day:%d %b %Y}"]
    for title, headers, rows, note in panels:
        lines += ["", "## " + title, ""]
        if rows:
            lines += ["| " + " | ".join(headers) + " |", "|" + "---|" * len(headers)]
            lines += ["| " + " | ".join(r) + " |" for r in rows]
        lines += ["", note]
    return "\n".join(lines)
