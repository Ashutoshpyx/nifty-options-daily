"""EOD heuristics for the two closing structures. All inputs are as of the report.
IVs in chain frames are fractions. Stored IVs and spreads are percentage points.
"""
import numpy as np
import pandas as pd
from scipy.optimize import brentq
from scipy.stats import norm

from . import advanced as X, analysis as A
from . import trade_plan
from .closing import HOLD_DAYS, traded
from .config import VOL as V, RISK_FREE

NA = "unavailable"
NAN = np.nan
NAMES = {"ic": "Iron condor", "cal": "2:1 ratio calendar"}
SIDES = ("pe", "ce")


def fmt(x, spec=".2f", suffix=""):
    return format(x, spec) + suffix if np.isfinite(x) else NA


def parkinson(hist):
    """Annualised range variance = 252 * mean(log(H/L)^2) / (4 log 2)."""
    h = hist.tail(V["parkinson_days"])
    if len(h) < V["parkinson_days"] or not {"n_high", "n_low"} <= set(h):
        return NAN
    if not ((h.n_high >= h.n_low) & (h.n_low > 0)).all():
        return NAN
    return 100 * np.sqrt(V["year"] * np.mean(np.log(h.n_high / h.n_low)**2) / (4*np.log(2)))


def premium(iv, rv):
    """Vol points and dimensionless multiple. Zero realised vol has no ratio."""
    return iv - rv, iv / rv if rv > 0 else NAN


def wing_iv(ch, info, side):
    """Linear interpolation in absolute Black forward delta between traded OTM quotes."""
    otm = ch.index < info["F"] if side == "pe" else ch.index > info["F"]
    quotes = ch.loc[otm & traded(ch, side)]
    # build_chain uses the OTM side for delta. Do not extrapolate a missing wing.
    x = quotes[side+"_delta"].abs().dropna().sort_values()
    target = V["delta_target"]
    lo, hi = x[x <= target], x[x >= target]
    if lo.empty or hi.empty or hi.iloc[0] - lo.iloc[-1] > V["max_delta_span"]:
        return NAN
    return 100 * np.interp(target, x, quotes.loc[x.index, side+"_iv"])


def daily_metrics(sel, chains, infos, mets, hist, ts):
    """Persist by expiry role and strategy, never by nearest weekly expiry."""
    # technicals() provides sample SD of 10/20 daily log returns times sqrt(252)*100.
    rv = dict(hv10=ts["hv10"], hv20=ts["hv20"], park=parkinson(hist))
    out = {"vol_"+name: val for name, val in rv.items()}
    for role in ("front", "back"):
        e = sel[role]
        ch = chains[e]
        atm = mets[e]["atm_iv"]  # validated mean of call/put IV at closest strike
        p, c = (wing_iv(ch, infos[e], s) for s in SIDES)
        prefix = "vol_"+role+"_"
        # Call minus put RR, mean wing IV minus ATM butterfly.
        out.update({prefix+"atm": atm, prefix+"p25": p, prefix+"c25": c,
                    prefix+"rr": c-p, prefix+"bf": (p+c)/2-atm})
        for name, val in rv.items():
            out[prefix+name] = premium(atm, val)[0]
        for tag in NAMES:
            for side in SIDES:
                key = tag+"_"+side
                k = sel[tag].get(side, {}).get("k", NAN)
                out["vol_strike_"+key] = k
                # A condor short may have no liquid quote at the following expiry.
                iv = 100*ch.at[k, side+"_iv"] if k in ch.index and traded(ch, side).at[k] else NAN
                out[prefix+key] = iv
                out[prefix+key+"_skew"] = iv-atm
                if role == "back":
                    out["vol_gap_"+key] = out["vol_front_"+key]-iv
    return out


def rank(history, row, key):
    """Count today's observation exactly once. Trailing calendar year, ties inclusive."""
    value = row[key]
    if not np.isfinite(value):
        return NAN, NA
    values = pd.to_numeric(history.get(key, pd.Series(dtype=float)), errors="coerce")
    values = values[np.isfinite(values)].round(8)
    n = len(values)+1
    if n < V["rank_min"]:
        return NAN, f"building history ({n}/{V['rank_min']})"
    pct = 100*((values <= round(float(value), 8)).sum()+1)/n
    return pct, f"P{pct:.1f} (n={n})"


def vix_history(hist, vs):
    """Match past ranks, then measure only completed forward calendar windows."""
    v = hist.vix.where(hist.vix > 0)
    # Log-return vol of VIX, annualised. Z-scores use prior like-horizon changes.
    logv = np.log(v)
    vol = logv.diff().tail(V["vov_days"])
    result = dict(ratio=NAN, n=0, spikes={p: NAN for p in V["spike_pct"]},
                  vov=100*np.sqrt(V["year"])*vol.std() if vol.count() == V["vov_days"] else NAN)
    for days in (1, 5):
        r = logv.diff(days)
        prior = r.iloc[:-1].tail(V["z_days"])
        result[days] = ((r.iloc[-1]-prior.mean())/prior.std()
                        if prior.count() == V["z_days"] and prior.std() > 0 else NAN)

    # Mirror vix_summary's inclusive percentile over the last 252 valid fixes.
    # Reindex to the original session axis before looking at future observations.
    ranks = v.dropna().rolling(V["year"]).rank(method="max", pct=True).reindex(v.index)*100
    earliest = v.index[-1] - pd.DateOffset(years=V["history_years"])
    similar = (ranks-vs["pctile"]).abs() <= V["similar_pct"]
    closes = hist.n_close.to_numpy()
    levels = v.to_numpy()
    ratios, peaks = [], []
    for i in np.flatnonzero(similar & (v.index >= earliest)):
        end = v.index[i] + pd.Timedelta(days=HOLD_DAYS)
        if end > v.index[-1]:
            continue
        j = v.index.searchsorted(end, side="right")
        path, future = closes[i:j], levels[i+1:j]
        if (len(future) < V["min_returns"] or not np.isfinite(future).all()
                or not np.isfinite(path).all() or min(path) <= 0):
            continue
        # Include the first return from the conditioning close. Count any EOD spike.
        rv = 100*np.std(np.diff(np.log(path)), ddof=1)*np.sqrt(V["year"])
        ratios.append(rv/levels[i])
        peaks.append(100*(future.max()/levels[i]-1))
    result["n"] = len(peaks)
    if len(peaks) >= V["min_windows"]:
        result["ratio"] = np.median(ratios)
        for p in result["spikes"]:
            result["spikes"][p] = np.mean(np.round(peaks, 10) >= p)
    return result


def legs_for(sel, tag, chains, infos, sized=False):
    """Return signed lots in position_greeks order. Keep the option side's own IV."""
    front, back = sel["front"], sel["back"]
    if not sel[tag] or (tag == "cal" and infos[front]["lot"] != infos[back]["lot"]):
        return []
    legs = []
    for side, units in zip(SIDES, sel.get("units", (1, 1))):
        leg = sel[tag][side]
        k = leg["k"]
        qty = units if sized else 1
        if not isinstance(qty, int) or qty <= 0:
            raise ValueError("Side units must be positive integers")
        long_date = back if tag == "cal" else front
        for e, strike, q in [(front, k, -2 if tag == "cal" else -1),
                             (long_date, leg.get("wing", k), 1)]:
            if strike not in chains[e].index or not traded(chains[e], side).at[strike]:
                return []
            # Use the report close as spot and each expiry's own parity forward.
            info = dict(infos[e], spot=sel["spot"])
            legs.append((chains[e], info, strike, side.upper(), q*qty))
    return legs


def rolled(legs, days):
    """Roll the clock at fixed spot, fixed implied carry and sticky-strike IV."""
    if not legs:
        return NAN, NAN, NAN
    live = []
    for ch, info, k, cp, q in legs:
        left = info["dte"]-days
        if left <= 0:
            # Settled intrinsic has zero gamma off the kink. Exactly ATM it is undefined.
            if left == 0 and info["spot"] == k:
                return NAN, NAN, NAN
            continue
        # F(t) = S*(F0/S)^(remaining days/original days).
        fwd = info["spot"]*(info["F"]/info["spot"])**(left/info["dte"])
        live.append((ch, dict(info, F=fwd, Tm=left/365), k, cp, q))
    # position_greeks includes signed quantities and lot size. Theta is one
    # calendar day's model change at fixed forward, per the original helper.
    g = X.position_greeks(live, legs[0][1]["lot"])
    gamma, theta = g["gamma"], g["theta"]
    return gamma, theta, gamma/theta if theta else NAN


def scenario_grid(legs, sd):
    """Instantaneous signed position marks in INR, not changes from a debit."""
    if not legs:
        return {}
    front = min(i["Tm"] for _, i, *_ in legs)
    def mark(move, shift):
        value = 0.
        for ch, info, k, cp, q in legs:
            # Proportional forward move at unchanged basis. Shock one common
            # front IV, damp longer maturities by sqrt(Tfront/Tleg).
            fwd = info["F"]*(1 + move*sd/info["spot"])
            iv = ch.at[k, cp.lower()+"_iv"] + shift/100*np.sqrt(front/info["Tm"])
            if not (iv > 0 and fwd > 0):
                return NAN
            value += q*info["lot"]*A.b76(fwd, k, info["Tm"], iv, RISK_FREE, cp)
        return value
    return {(m, s): mark(m, s) for m in V["sd_moves"] for s in V["shifts"]}


def gex_at(spot, k, basis, t, iv, signed_oi):
    """Spot gamma x signed OI x S^2 x 1%. OI is underlying units, never lots."""
    f = spot*basis
    width = iv*np.sqrt(t)
    d1 = np.log(f/k)/width + width/2
    # Black-76 forward gamma times (dF/dS)^2, assuming forward proportional to S.
    gamma = np.exp(-RISK_FREE*t)*norm.pdf(d1)*basis**2/(f*width)
    return gamma*signed_oi*spot**2*.01


def gamma_market(spot, chains, infos, opts):
    """Validated report expiries only. OI cannot reveal the actual dealer side."""
    data = []
    for e, ch in chains.items():
        info = infos[e]
        for side, sign in (("ce", 1), ("pe", -1)):
            iv, oi = ch[side+"_iv"], ch[side+"_oi"]
            good = (oi > 0) & (iv > 0) & np.isfinite(iv)
            data.extend((k, info["F"]/spot, info["Tm"], iv.at[k], sign*oi.at[k])
                        for k in ch.index[good])
    total = opts.OpnIntrst.sum()
    eligible = opts.loc[opts.XpryDt.isin(chains), "OpnIntrst"].sum()
    if not data or eligible <= 0 or total <= 0:
        return {}, NAN, NAN, NAN, NAN
    k, basis, t, iv, oi = np.asarray(data).T
    coverage = np.abs(oi).sum()/eligible
    share = np.abs(oi).sum()/total
    if coverage < V["min_oi_coverage"]:
        return {}, NAN, NAN, coverage, share
    values = gex_at(spot, k, basis, t, iv, oi)
    by_k = pd.Series(values, index=k).groupby(level=0).sum().to_dict()
    # A flip is a sign change of the whole repriced book, not a cumulative
    # sum across strikes. Hold IV/OI and basis fixed, choose the nearest root.
    def net(s):
        return gex_at(s, k, basis, t, iv, oi).sum()
    grid = spot*(1+np.linspace(-V["gex_scan"], V["gex_scan"], 2*V["gex_steps"]+1))
    roots = []
    prev = None
    for s in grid:
        val = net(s)
        if val == 0:
            continue
        if prev and np.sign(prev[1]) != np.sign(val):
            roots.append(brentq(net, prev[0], s))
        prev = s, val
    flip = min(roots, key=lambda x: abs(x-spot), default=NAN)
    return by_k, values.sum(), flip, coverage, share


def width_multiplier(ratio, vix, hv20, front):
    """Equal weight on today's trailing RV and conditional forward RV proxy.
    Rich/cheap means front IV above/below this blended benchmark.
    """
    if not np.isfinite([ratio, vix, hv20, front]).all() or min(vix, front) <= 0:
        return NAN
    raw = (hv20 + vix*ratio)/(2*front)
    if abs(raw-1) <= V["keep_band"]:
        return 1.
    return np.clip(raw, V["min_width"], V["max_width"])


def advice(sel, row, history, stats, vix, outlook, gex):
    """Pure advisory rules. Never edit the strikes, outlook or base preference."""
    iv, hv = row["vol_front_atm"], row["vol_hv20"]
    mult = width_multiplier(stats["ratio"], vix, hv, iv)
    if np.isfinite(mult):
        w = sel["move"]*mult
        label = "Widen" if mult > 1 else "Tighten" if mult < 1 else "Keep"
        width = f"{label} {mult:.3f}x / put {sel['spot']-w:,.0f} / call {sel['spot']+w:,.0f}"
        why = f"Front IV {iv:.2f}% vs blended RV {(hv+vix*stats['ratio'])/2:.2f}% (HV20 and matched forward RV)."
    else:
        width, why = NA, "Missing realised volatility or insufficient matched VIX windows."

    # Stop on the base Wait, weak compensation or a high conditional spike rate.
    # A positive GEX proxy and both term gaps are required for the extra shorts.
    risk = stats["spikes"][V["spike_pct"][0]]
    gap = np.minimum(row["vol_gap_cal_pe"], row["vol_gap_cal_ce"])
    choice = "Wait"
    if sel["chosen"] == "Wait":
        reason = "The original Wait gate remains in force."
    elif not np.isfinite([risk, iv, hv, gex]).all():
        reason = "Volatility, spike history or market gamma unavailable."
    elif risk >= V["spike_watch"]:
        reason = f"Elevated conditional spike frequency ({risk:.1%})."
    elif iv-hv <= V["min_premium"]:
        reason = f"Front IV minus HV20 is {iv-hv:+.2f} points, below the premium requirement."
    elif sel["cal"] and gap >= V["calendar_edge"] and gex > 0:
        choice, reason = NAMES["cal"], "Both sides have a front IV premium and positive GEX favours pinning."
    elif sel["ic"]:
        choice, reason = NAMES["ic"], "IV covers HV20, but the calendar lacks two qualifying gaps or positive GEX."
    else:
        reason = "No complete structure meets the overlay filters."
    comparison = "agrees with" if choice == sel["chosen"] else "DISAGREES with"
    lean = f"{choice} ({comparison} preference: {sel['chosen']})"

    # Negative call-minus-put RR indicates richer downside volatility.
    # Extreme downside skew can be a crash warning even when premium is high.
    rr = row["vol_front_rr"]
    pct, _ = rank(history, row, "vol_front_rr")
    extreme = -rr >= V["extreme_put_pts"] or pct <= 100-V["extreme_pct"]
    skew = NA if not np.isfinite(rr) else "supports" if rr < 0 else "does not support"
    gamma = NA if not np.isfinite(gex) else "supports" if gex > 0 else "does not support"
    # A steep selected put can warn even if the 25-delta smile looks ordinary.
    flags = [NAMES[tag] for tag in NAMES
             if row["vol_front_"+tag+"_pe_skew"] >= V["extreme_put_pts"]]
    if extreme or flags:
        skew = "extreme put skew warning (" + ("25-delta" if extreme else ", ".join(flags)) + ")"
    tilt = ("Heavier put-side selling in both" if outlook in ("Bullish", "Mildly bullish")
            else "Heavier call-side selling in both" if outlook in ("Bearish", "Mildly bearish")
            else NA if outlook == "Insufficient data" else "Equal sides")
    detail = f"{outlook}. Extra puts: skew {skew}, market gamma {gamma}."
    if outlook in ("Bearish", "Mildly bearish"):
        call_skew = NA if not np.isfinite(rr) else "supports" if rr > 0 else "does not support"
        if rr >= V["extreme_put_pts"] or pct >= V["extreme_pct"]:
            call_skew = "extreme call skew warning"
        detail = f"{outlook}. Extra calls: skew {call_skew}, market gamma {gamma}."
        if extreme or flags:
            detail += " Extreme put skew also observed."
    if choice == "Wait":
        detail += " Wait takes priority."
    return ("Volatility overlay", ["Decision", "Advisory only", "Why"],
            [["Range width", width, why],
             ["Structure lean", lean, reason], ["Put/call tilt", tilt, detail]],
            "EOD heuristics only. Band edges are reference levels before liquidity checks. "
            "The final plan reports the intended side quantities and qualifying legs.")


def risk_tables(sel, chains, infos, day):
    greeks, vegas, grids = [], [], []
    front, back = sel["front"], sel["back"]
    dates = [("Entry", sel["entry"]), ("Exit", sel["exit"]), ("Expiry", front.date())]
    lot = infos[front]["lot"]
    for tag, name in NAMES.items():
        legs = legs_for(sel, tag, chains, infos, sized=True)
        if not legs:
            greeks.append([name] + [NA]*5)
            vegas.append([name] + [NA]*4)
        else:
            groups = [(f"{legs[0][2]:,.0f} PE", legs[:2]),
                      (f"{legs[2][2]:,.0f} CE", legs[2:]), ("Net", legs)]
            for side, group in groups:
                # Split signed finite differences into short and long contributions.
                short, long = (X.position_greeks(group[i::2], lot)["vega"] for i in (0, 1))
                vegas.append([name, side, fmt(short, "+,.2f"), fmt(long, "+,.2f"),
                              fmt(short+long, "+,.2f")])
                for label, date in dates:
                    g, th, ratio = rolled(group, (date-day).days)
                    greeks.append([name, side, f"{label} {date:%d %b}", fmt(g, "+.6g"),
                                   fmt(th, "+,.2f"), fmt(ratio, "+.5g")])
        unit = legs_for(sel, tag, chains, infos)
        grid = scenario_grid(unit, sel["move"])
        # Independent current mark from settlement or the chain's closing-price fallback.
        mark = sum(q*lot*ch.at[k, cp.lower()+"_px"] for ch, _, k, cp, q in unit) if unit else NAN
        beta = np.sqrt(infos[front]["Tm"]/infos[back]["Tm"])
        rows = [[f"{m:+d} SD ({sel['spot']+m*sel['move']:,.0f})"] +
                [fmt(grid.get((m, s), NAN), "+,.2f") for s in V["shifts"]] for m in V["sd_moves"]]
        grids.append((name+" / Black-76 scenario grid", ["Spot"]+[f"{s:+d} vol pts" for s in V["shifts"]],
                      rows, f"Current signed mark INR {fmt(mark, '+,.2f')} per two-sided package. "
                      "Instantaneous marks, no time decay or costs. 1 SD = original 15-day VIX half-width. "
                      f"Assume sticky strike and fixed forward basis. Back IV shock = front shock x "
                      f"sqrt(Tfront/Tback) = {beta:.3f} times the shock for calendar longs."))
    puts, calls = sel["units"]
    size = f"Side packages: puts {puts}, calls {calls}. {lot} units per lot."
    return [("Position gamma and theta", ["Structure", "Short", "As of", "Gamma", "Theta/day", "Gamma/theta"],
             greeks, f"{size} INR per point squared and INR/day. Static spot, IV and implied carry. "
             "At front settlement, gamma is zero off strike and undefined at strike. Calendar longs remain live. "
             "A zero theta has no ratio."),
            ("Net vega per vol point", ["Structure", "Short", "Sold", "Bought", "Net INR"],
             vegas, f"{size} Full repricing for +1 point at both expiries. Condor sells one and buys one wing. "
             "Calendar sells two front lots and buys one back lot per side package.")] + grids


def market_tables(sel, book, chains):
    by_k, net, flip, coverage, share = book
    spot = sel["spot"]
    regime = ("Pinning / mean-reverting" if net > 0 else "Trending / expanding" if net < 0 else NA)
    relation = NA if not np.isfinite(flip) else "above" if spot > flip else "below" if spot < flip else "at"
    expiries = ", ".join(f"{e:%d %b}" for e in sorted(chains))
    summary = ("Market gamma exposure", ["Net GEX (INR cr)", "Zero-gamma flip", "Spot vs flip", "Regime"],
               [[fmt(net/1e7, "+,.2f"), fmt(flip, ",.2f"), relation, regime]],
               f"Dealer assumption: long calls, short puts. Dealer inventory is unobserved. "
               f"INR crore per 1% spot move. Valid IV covers {fmt(coverage,'.1%')} of OI for {expiries} "
               f"({fmt(share,'.1%')} of all outstanding OI). Nearest sign change within +/-{V['gex_scan']:.0%}, "
               "holding IV and OI fixed. Missing flip means no verified crossing.")
    # Display the entire strike profile in parallel columns, read down each pair.
    pairs = [[f"{k:,.0f}", fmt(g/1e7, "+,.3f")] for k, g in by_k.items()]
    height = (len(pairs)+3)//4
    pairs.extend([["", ""]]*(4*height-len(pairs)))
    rows = [sum(pairs[i::height], []) for i in range(height)]
    return [summary, ("GEX by strike", ["Strike", "INR cr"]*4, rows,
                      "Read down each pair. Sum of valid signed exposures across the stated expiries."
                      if rows else NA)]


def panels(sel, chains, infos, hist, vs, outlook, row, history, opts):
    """Use the original renderer's four-field table format for both outputs."""
    day = hist.index[-1]
    dates = pd.to_datetime(history.index)
    history = history[(dates > day-pd.DateOffset(years=1)) & (dates < day)]
    stats = vix_history(hist, vs)
    book = gamma_market(sel["spot"], chains, infos, opts)
    sel = dict(sel, units=trade_plan.position_sizes(outlook))
    result = [advice(sel, row, history, stats, vs["vix"], outlook, book[1])]
    mult = width_multiplier(stats["ratio"], vs["vix"], row["vol_hv20"], row["vol_front_atm"])
    rr_rank, _ = rank(history, row, "vol_front_rr")
    selected = {}
    result.insert(0, trade_plan.panel(sel, chains, infos, row, stats, vs, outlook, mult, rr_rank,
                                     selected=selected))
    result[1:1] = trade_plan.planned_risk(sel, chains, infos, selected, day.date())
    rv_rows, smile, skew, touch = [], [], [], []

    def ranked(key):
        return rank(history, row, key)[1]

    for role in ("front", "back"):
        label = f"{role.title()} {sel[role]:%d %b}"
        prefix = "vol_"+role+"_"
        atm = row[prefix+"atm"]
        for key, name in [("hv10", "HV10"), ("hv20", "HV20"), ("park", f"Parkinson {V['parkinson_days']}")]:
            rv = row["vol_"+key]
            diff, ratio = premium(atm, rv)
            rv_rows.append([label, fmt(atm, ".2f", "%"), name, fmt(rv, ".2f", "%"),
                            fmt(diff, "+.2f"), fmt(ratio, ".3f", "x"), ranked(prefix+key)])
        smile.append([label, fmt(atm), fmt(row[prefix+"p25"]), fmt(row[prefix+"c25"]),
                      fmt(row[prefix+"rr"], "+.2f"), ranked(prefix+"rr"),
                      fmt(row[prefix+"bf"], "+.2f"), ranked(prefix+"bf")])
    result.append(("Implied vs realised volatility",
                   ["Expiry", "ATM IV", "Measure", "RV", "IV - RV", "IV/RV", "Spread rank (1y)"],
                   rv_rows, "Annualised. Positive spreads mean IV exceeds trailing realised volatility. "
                   "Parkinson uses daily high/low ranges. Ranks compare available observations for the same expiry role."))
    spikes = [[f"VIX up at least {p}% within {HOLD_DAYS} days", fmt(prob, ".1%")]
              for p, prob in stats["spikes"].items()]
    result.append(("VIX spike risk and forward volatility", ["Historical measure", "Reading"],
                   [["Median next 15-day RV / starting VIX", fmt(stats["ratio"], ".3f", "x")]] + spikes +
                   [[f"VIX vol-of-vol ({V['vov_days']} sessions, annualised)", fmt(stats["vov"], ".2f", "%")],
                    ["VIX 1-day / 5-day z-score", fmt(stats[1], "+.2f")+" / "+fmt(stats[5], "+.2f")]],
                   f"{stats['n']} overlapping completed windows within {V['similar_pct']} percentile points "
                   f"of today's {vs['pctile']:.1f} rank. Spikes use the highest subsequent EOD close. "
                   f"Z-scores compare log changes with the preceding {V['z_days']} like-horizon changes."))
    result.append(("25-delta skew and curvature",
                   ["Expiry", "ATM %", "Put %", "Call %", "Risk reversal", "RR rank", "Butterfly", "BF rank"],
                   smile, "RR = call IV minus put IV. Negative means richer puts. Butterfly = average wing IV minus ATM IV. "
                   "Interpolate between liquid OTM quotes in absolute forward delta. Spreads in vol points."))
    for tag, name in NAMES.items():
        for side in SIDES:
            key = tag+"_"+side
            k = row["vol_strike_"+key]
            label = f"{fmt(k, ',.0f')} {side.upper()}"
            gap = row["vol_gap_"+key]
            term = fmt(gap, "+.2f") + (" inverted" if gap > 0 else "")
            values = []
            for role in ("front", "back"):
                base = "vol_"+role+"_"+key
                values += [fmt(row[base])+" / "+fmt(row[base+"_skew"], "+.2f"), ranked(base+"_skew")]
            skew.append([name, label, *values, term, ranked("vol_gap_"+key)])
            implied = past = NAN
            if np.isfinite(k):
                e = sel["front"]
                delta = X.leg_greeks(chains[e], infos[e], k, side.upper())["delta"]
                implied = np.minimum(1., 2*abs(delta))
                # Same direction, distance and window_stats object used in closing.analyse.
                if sel["windows"]:
                    path = sel["windows"]["dn" if side == "pe" else "up"]
                    past = np.mean(path >= abs(k/sel["spot"]-1))
            diff = implied-past
            reading = NA if not np.isfinite(diff) else "Expiry proxy higher" if diff > 0 else "Historical frequency higher" if diff < 0 else "Even"
            touch.append([name, label, fmt(implied, ".1%"), fmt(past, ".1%"),
                          fmt(100*diff, "+.1f"), reading])
    result.extend([
        ("Short-strike skew and term structure",
         ["Structure", "Short", "Front IV / vs ATM", "Rank", "Back IV / vs ATM", "Rank", "Front - back", "Gap rank"],
         skew, "IV in percent, differences in points. Positive gap flags inversion. Side ranks compare IV minus ATM. "
         "The back quote must independently meet the liquidity screen."),
        ("Short-strike touch comparison", ["Structure", "Short", "2 x abs(delta)", "Past touches", "Gap (pp)", "Proxy"],
         touch, "Twice absolute spot delta capped at 100% is an expiry heuristic. Past touches use the planned holding "
         "window. The horizons differ. This gap describes two touch measures and is excluded from strike ranking.")])
    result.extend(risk_tables(sel, chains, infos, day.date()))
    result.extend(market_tables(sel, book, chains))
    return result

