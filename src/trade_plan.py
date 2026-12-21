"""Market-based EOD decision. All protection assumes intact four-leg spreads."""
from dataclasses import dataclass
from itertools import product
import math

import numpy as np

from . import advanced as X
from .analysis import b76
from .closing import traded, preference
from .config import RISK_FREE
from .config import PLAN, VOL


@dataclass(frozen=True)
class Vertical:
    short: float
    wing: float
    credit: float    # rupees including side quantity
    width: float     # gross rupee loss at full width, before total credit
    oi: float        # smaller OI of the two legs


def matched_windows(windows, vix):
    """Complete historical holding-period windows with similar starting VIX."""
    if not windows or not math.isfinite(vix) or vix <= 0:
        return None
    v, up, dn, end = (np.asarray(windows[k], dtype=float) for k in ("vix", "up", "dn", "end"))
    mask = (v > 0) & np.isfinite(v) & np.isfinite(up) & np.isfinite(dn) & np.isfinite(end)
    mask &= np.abs(v/vix - 1) <= PLAN["history_vix_tolerance"]
    if int(mask.sum()) < PLAN["history_min_windows"]:
        return None
    return dict(up=up[mask], dn=dn[mask], end=end[mask])


def side_ranges(sel, sample, mult):
    """Use the wider of adjusted VIX band and same-horizon historical excursion.

    Search one additional adjusted band beyond each side's floor. The existing
    trend buffer stays on the side exposed to the direction of the trend.
    """
    if sample is None or not all(math.isfinite(x) for x in (mult, sel["atr"], sel["move"], sel["spot"])):
        return None
    if min(mult, sel["move"], sel["spot"]) <= 0 or sel["atr"] < 0:
        return None
    move = sel["move"]*mult
    result = {}
    for side, key, trend in (("pe", "dn", "Downtrend"), ("ce", "up", "Uptrend")):
        history = sel["spot"]*np.quantile(sample[key], PLAN["excursion_quantile"])
        buffer = PLAN["trend_atr_buffer"]*sel["atr"] if sel["trend"] == trend else 0.
        floor = max(move, history) + buffer
        result[side] = (floor, floor + move)
    return result


def touches(sample, spot, put, call):
    p = sample["dn"] >= (spot-put)/spot
    c = sample["up"] >= (call-spot)/spot
    end = (sample["end"] <= (put-spot)/spot) | (sample["end"] >= (call-spot)/spot)
    return float(p.mean()), float(c.mean()), float((p | c).mean()), float(end.mean())


def short_pool(chain, side, spot, bounds):
    sign = -1 if side == "pe" else 1
    distance = sign*(chain.index-spot)
    return chain.loc[traded(chain, side) & (distance >= bounds[0]) & (distance <= bounds[1])]


def verticals(chain, side, sel, units, lot, bounds):
    """Enumerate complete traded verticals from the approved short range."""
    sign = -1 if side == "pe" else 1
    liquid = chain.loc[traded(chain, side)]
    pool = short_pool(chain, side, sel["spot"], bounds)
    for k in pool.index:
        for w in PLAN["wings"]:
            wing = k+sign*w
            if wing not in liquid.index:
                continue
            credit = liquid.at[k, side+"_px"]-liquid.at[wing, side+"_px"]
            if 0 < credit < w:
                yield Vertical(k, wing, credit*units*lot, w*units*lot,
                               min(liquid.at[k, side+"_oi"], liquid.at[wing, side+"_oi"]))


def condor_plan(puts, calls, costs, min_return, *, sample=None, spot=None):
    """At expiry only one side can lose its full width. Both credits are retained."""
    best = None
    hit_rates = {}
    for put, call in product(puts, calls):
        credit = put.credit+call.credit-costs
        loss = max(put.width, call.width)-credit
        if credit <= 0 or loss <= 0 or credit/loss < min_return:
            continue
        pair = put.short, call.short
        if sample is not None and pair not in hit_rates:
            hit_rates[pair] = touches(sample, spot, *pair)[2]
        # After the existing relative compensation hurdle, rank by fewer
        # historical touches, then net credit per rupee of expiry risk and OI.
        rank = (-hit_rates.get(pair, 0.), credit/loss, -loss, min(put.oi, call.oi))
        if best is None or rank > best[0]:
            best = rank, put, call, credit, loss
    return best


def calendar_plan(sel, chains, infos, sizes, bounds, sample):
    """Compare matching same-strike near/far calendars on BOTH sides."""
    front, back = sel["front"], sel["back"]
    if back <= front or infos[front]["lot"] != infos[back]["lot"]:
        return {}
    near, far = chains[front], chains[back]
    lot = infos[front]["lot"]
    pools = []
    for side, units in zip(("pe", "ce"), sizes):
        pool = short_pool(near, side, sel["spot"], bounds[side])
        pool = pool.loc[traded(far, side).reindex(pool.index, fill_value=False)]
        candidates = []
        for k in pool.index:
            iv, far_iv = 100*near.at[k, side+"_iv"], 100*far.at[k, side+"_iv"]
            if iv-far_iv < VOL["calendar_edge"]:
                continue
            credit = units*lot*(2*near.at[k, side+"_px"]-far.at[k, side+"_px"])
            candidates.append(dict(k=k, iv=iv, far_iv=far_iv, credit=credit,
                                   oi=min(near.at[k, side+"_oi"], far.at[k, side+"_oi"])))
        pools.append(candidates)
    best = None
    for put, call in product(*pools):
        touch = touches(sample, sel["spot"], put["k"], call["k"])[2]
        rank = (-touch, min(put["iv"]-put["far_iv"], call["iv"]-call["far_iv"]),
                put["credit"]+call["credit"], min(put["oi"], call["oi"]))
        if best is None or rank > best[0]:
            best = rank, put, call
    return dict(pe=best[1], ce=best[2]) if best else {}


def position_sizes(outlook):
    """Whole packages (put, call). Each calendar package always has a 2:1 ratio."""
    normal, heavy = PLAN["normal_units"], PLAN["heavy_units"]
    if not all(type(n) is int for n in (normal, heavy)) or not 0 < normal < heavy:
        raise ValueError("Set positive integer normal_units and a larger heavy_units")
    if outlook in ("Bullish", "Mildly bullish"):
        return heavy, normal
    if outlook in ("Bearish", "Mildly bearish"):
        return normal, heavy
    return normal, normal


def calendar_rows(sel, chains, infos, sizes):
    """Verify all four legs before returning any orders. All marks use EOD prices."""
    front, back = sel["front"], sel["back"]
    lot = infos[front]["lot"]
    if lot != infos[back]["lot"] or back <= front:
        return []
    rows = []
    credit = 0.
    for side, units in zip(("pe", "ce"), sizes):
        strike = sel["cal"].get(side, {}).get("k")
        for expiry in (front, back):
            chain = chains[expiry]
            if strike not in chain.index or not traded(chain, side).at[strike]:
                return []
        near, far = (chains[e].at[strike, side+"_px"] for e in (front, back))
        edge = 100*(chains[front].at[strike, side+"_iv"]-chains[back].at[strike, side+"_iv"])
        if edge + 1e-10 < VOL["calendar_edge"]:
            return []
        # Two front shorts and one back long per side package.
        credit += units*lot*(2*near-far)
        rows.append([side.upper()+" legs", f"Sell {2*units} x {strike:g} {side.upper()} ({front:%d %b %Y}); "
                     f"buy {units} x {strike:g} {side.upper()} ({back:%d %b %Y})."])
    credit -= 3*sum(sizes)*PLAN["round_trip_per_leg_lot"]
    rows.extend([["Estimated net premium", f"INR {abs(credit):,.2f} {'credit' if credit >= 0 else 'debit'} incl. allowance"],
                 ["Position risk", "Two near calls sold per following call bought leave uncapped upside exposure."]])
    return rows


def panel(sel, chains, infos, row, stats, vs, outlook, mult, rr_rank, *, selected=None):
    if selected is not None:
        selected.clear()
    front = sel["front"]
    chain = chains[front]
    lot = infos[front]["lot"]
    sizes = position_sizes(outlook)
    puts, calls = sizes
    allowance = PLAN["round_trip_per_leg_lot"]
    if not math.isfinite(allowance) or allowance < 0:
        raise ValueError("Invalid round-trip execution cost assumption")
    choice = "Wait"
    reasons, detail = [], []
    legs = []
    inputs = (sel["adx"], vs["chg5_pct"], vs["pctile"], sel["pcr"],
              stats["spikes"][20], row["vol_front_atm"], row["vol_hv20"])
    if not all(map(math.isfinite, inputs)) or outlook == "Insufficient data":
        reasons.append("Required market or directional inputs unavailable.")
    else:
        if vs["chg5_pct"] >= PLAN["max_vix_rise"] or stats["spikes"][20] >= VOL["spike_watch"]:
            reasons.append("VIX rise or conditional spike frequency breached the market filter.")
        if row["vol_front_atm"] <= row["vol_hv20"] + VOL["min_premium"]:
            reasons.append(f"Front IV {row['vol_front_atm']:.2f}% does not clear HV20 {row['vol_hv20']:.2f}%.")
    sample = matched_windows(sel["windows"], vs["vix"])
    bounds = side_ranges(sel, sample, mult)
    if bounds is None:
        reasons.append("Matched historical windows, adjusted VIX range or ATR unavailable.")
    else:
        detail.append(["Short-strike range floors",
                       f"Put <= {sel['spot']-bounds['pe'][0]:,.0f}; call >= {sel['spot']+bounds['ce'][0]:,.0f}. "
                       f"{len(sample['up'])} matched windows."])
    if not reasons:
        # Evaluate the *same* preference rules on the newly searched candidates.
        # The original fixed/OI-ranked watchlist panel remains visible.
        cal = calendar_plan(sel, chains, infos, sizes, bounds, sample)
        put_pool = list(verticals(chain, "pe", sel, puts, lot, bounds["pe"]))
        call_pool = list(verticals(chain, "ce", sel, calls, lot, bounds["ce"]))
        skew_warning = (puts > calls and
                        (not math.isfinite(row["vol_front_rr"]) or row["vol_front_rr"] <= -VOL["extreme_put_pts"]
                         or rr_rank <= 100-VOL["extreme_pct"]))
        if puts > calls:
            put_pool = [p for p in put_pool if 100*chain.at[p.short, "pe_iv"]-row["vol_front_atm"] < VOL["extreme_put_pts"]]
        best = condor_plan(put_pool, call_pool, 2*sum(sizes)*allowance, PLAN["min_credit_to_loss"],
                           sample=sample, spot=sel["spot"])
        # Preserve the existing calendar market and institutional gates.
        base, reason = preference(bool(best), cal, dict(adx=sel["adx"]), vs, sel["pcr"], sel["flow"])
        if base == "2:1 ratio calendar":
            choice = base
            detail.extend(calendar_rows(dict(sel, cal=cal), chains, infos, sizes))
            for side, units in zip(("pe", "ce"), sizes):
                k = cal[side]["k"]
                legs += [(front, k, side.upper(), -2*units), (sel["back"], k, side.upper(), units)]
            detail.append(["Matched calendar IV gaps",
                           f"PE {cal['pe']['iv']-cal['pe']['far_iv']:+.2f} / CE "
                           f"{cal['ce']['iv']-cal['ce']['far_iv']:+.2f} vol pts"])
            strikes = cal["pe"]["k"], cal["ce"]["k"]
            reasons.append(reason)
        elif base == "Iron condor" and sel["adx"] < PLAN["max_adx"] and not skew_warning:
            choice = base
            _, put, call, credit, loss = best
            for side, n, leg in (("PE", puts, put), ("CE", calls, call)):
                detail.append([side+" legs", f"Sell {n} x {leg.short:g} {side}; buy {n} x {leg.wing:g} {side} ({front:%d %b %Y})."])
                legs += [(front, leg.short, side, -n), (front, leg.wing, side, n)]
            detail.extend([["Estimated net premium", f"INR {credit:,.2f} credit incl. allowance"],
                           ["Estimated expiry loss at full width", f"INR {loss:,.2f} incl. allowance"],
                           ["Net credit / expiry loss", f"{credit/loss:.1%}"]])
            strikes = put.short, call.short
            reasons.append(reason + " Complete spreads clear the credit-to-risk requirement.")
        else:
            reasons.append(reason)
            if base == "Iron condor" and sel["adx"] >= PLAN["max_adx"]:
                reasons.append(f"ADX {sel['adx']:.1f} reaches condor trend limit {PLAN['max_adx']:g}.")
            if base == "Iron condor" and skew_warning:
                reasons.append("Downside skew is extreme or unavailable for additional put spreads.")
            if not best:
                reasons.append("No complete liquid condor clears the relative credit-to-risk requirement.")
        if legs:
            p, c, either, outside = touches(sample, sel["spot"], *strikes)
            detail.extend([["Matched-window touches", f"Put {p:.1%}; call {c:.1%}; either {either:.1%}"],
                           ["Across either short at holding-period close", f"{outside:.1%}"]])
            if selected is not None:
                selected["legs"] = legs
    size_text = (f"{puts} put / {calls} call packages, {lot} units per lot."
                 if outlook != "Insufficient data" else "unavailable")
    rows = [["Final decision", choice], ["Market reason", " ".join(reasons)],
            ["Original watchlist preference", sel["chosen"]], ["Outlook", outlook],
            ["Side quantities if entering", size_text], *detail]
    return ("Market-based trade plan", ["Reading", "At the close"], rows,
            f"EOD selection. Estimated round-trip allowance INR {allowance:g} per individual option lot. "
            f"Range floors combine adjusted VIX with the {PLAN['excursion_quantile']:.0%} historical excursion quantile, "
            f"matching VIX within {PLAN['history_vix_tolerance']:.0%}. "
            "Past touch frequencies use overlapping completed windows, not a P&L or win-rate estimate. "
            "Risk amounts are descriptive. Confirm prices and liquidity at entry.")


def planned_risk(sel, chains, infos, selected, day):
    """Reprice exactly the signed lot quantities in the final plan at its exit.

    Entry reference is today's EOD mark. No future option prices are observed.
    Shock the front IV in vol points and damp the back shock using the
    square root of the ratio of original times to expiry.
    """
    title = "Final plan | planned-exit stress"
    note = ("Estimated P&L in INR including round-trip allowance for all selected lots. "
            "Sticky-strike IV, fixed annualised forward carry and assumed maturity beta. "
            "A spot move of 1 SD is the original 15-day VIX half-width. "
            "Stress results are hypothetical and do not affect trade eligibility.")
    unavailable = (title, [], [], "Unavailable: no complete final plan or valid repricing inputs.")
    legs = selected.get("legs", [])
    if not legs:
        return [unavailable]
    days = (sel["exit"] - day).days
    spot, move = sel["spot"], sel["move"]
    if days <= 0 or not all(math.isfinite(x) and x > 0 for x in (spot, move)):
        return [unavailable]
    current, rolled = [], []
    mark = 0.0
    cost = 0.0
    front_t = infos[sel["front"]]["Tm"]
    if not math.isfinite(front_t) or front_t <= 0:
        return [unavailable]
    for expiry, strike, side, q in legs:
        ch, info = chains[expiry], infos[expiry]
        iv, px = (ch.at[strike, side.lower()+suffix] for suffix in ("_iv", "_px"))
        t, f, lot = info["Tm"], info["F"], info["lot"]
        left = info["dte"] - days
        if left <= 0 or not all(math.isfinite(x) and x > 0 for x in (iv, px, t, f, lot)):
            return [unavailable]
        exit_t = left/365
        exit_f = spot*(f/spot)**(exit_t/t)
        current.append((ch, dict(info, spot=spot), strike, side, q))
        rolled.append((ch, dict(info, spot=spot, F=exit_f, Tm=exit_t), strike, side, q))
        mark += q*lot*px
        cost += abs(q)*PLAN["round_trip_per_leg_lot"]

    def pnl(m, shift):
        shocked_spot = spot + m*move
        if shocked_spot <= 0:
            return math.nan
        value = 0.
        for (ch, old, k, cp, q), (_, new, _, _, _) in zip(current, rolled):
            iv = ch.at[k, cp.lower()+"_iv"] + shift/100*math.sqrt(front_t/old["Tm"])
            if iv <= 0:
                return math.nan
            f = new["F"]*shocked_spot/spot
            value += q*old["lot"]*b76(f, k, new["Tm"], iv, RISK_FREE, cp)
        return value - mark - cost

    def fmt(value, pattern="+,.2f"):
        return format(value, pattern) if math.isfinite(value) else "unavailable"

    rows = [[f"{m:+d} SD ({spot+m*move:,.0f})"]
            + [fmt(pnl(m, shift)) for shift in VOL["shifts"]] for m in VOL["sd_moves"]]
    # Actual selected lot quantities, including 2:1 calendar and directional tilt.
    lot = infos[sel["front"]]["lot"]
    greek_rows = []
    for label, book in (("Report close", current), (f"Est. exit {sel['exit']:%d %b}", rolled)):
        g = X.position_greeks(book, lot)
        greek_rows.append([label, fmt(g["delta"]), fmt(g["gamma"], "+.6f"),
                           fmt(g["theta"]), fmt(g["vega"])])
    return [(title, ["Spot at exit"]+[f"{s:+d} vol pts" for s in VOL["shifts"]], rows,
             f"Est. exit {sel['exit']:%d %b %Y}. Reference signed EOD mark INR {mark:+,.2f}; allowance INR {cost:,.2f}. " + note),
            ("Final plan | position Greeks", ["As of", "Delta", "Gamma", "Theta/day", "Vega/vol pt"],
             greek_rows, "Actual selected quantities. Exit Greeks assume unchanged spot and strike IV. "
             "Amounts in INR per index point, point squared, day and one vol point respectively.")]
