"""Market details and charts for the standalone NIFTY dashboard."""
import html

import numpy as np

from . import dashboard
from .dashboard import table


def E(x): return html.escape(str(x))
def n0(x): return "-" if x != x else f"{x:,.0f}"
def n1(x): return "-" if x != x else f"{x:,.1f}"
def n2(x): return "-" if x != x else f"{x:,.2f}"
def pc(x): return "-" if x != x else f"{x:.0f}%"
def lk(x): return f"{x / 1e5:,.1f}"
def cls(x): return "up" if x > 0 else "dn" if x < 0 else "mu"
def sp(c_, t): return f'<span class="{c_}">{t}</span>'
def lab(t, tip):
    return f'{t} <span class="meaning">({E(tip)})</span>' 


def chip(state, kind="check"):
    if kind == "check":
        return sp("up", "✓") if state == 1 else sp("dn", "✗") if state == -1 else sp("mu", "–")
    return sp("up", "▲") if state == 1 else sp("dn", "▼") if state == -1 else sp("mu", "●")


def panel(title, body, wide=False):
    return dashboard.fold(title, body, extra="wide" if wide else "")


def kv(rows):
    return '<table class="kv">' + "".join(f"<tr><td>{a}</td><td>{b}</td></tr>" for a, b in rows) + "</table>"


# ---------------------------------------------------------------- svg
def svg_lines(series, w=460, h=180, hlines=(), xlabels=("", ""), yfmt="{:,.0f}"):
    L, R, T, B = 52, 12, 20, 20
    xs = np.concatenate([np.asarray(s["x"], float) for s in series])
    ys = np.concatenate([np.asarray(s["y"], float) for s in series] + [np.array([v for v, *_ in hlines], float)])
    ys = ys[~np.isnan(ys)]
    lo, hi = ys.min(), ys.max()
    pad = (hi - lo) * 0.06 or 1
    lo, hi = lo - pad, hi + pad
    x0, x1 = xs.min(), xs.max()
    X = lambda x: L + (x - x0) / ((x1 - x0) or 1) * (w - L - R)
    Y = lambda y: T + (1 - (y - lo) / ((hi - lo) or 1)) * (h - T - B)
    o = [f'<svg viewBox="0 0 {w} {h}" class="ch">']
    for i in range(5):
        v = lo + (hi - lo) * i / 4
        o.append(f'<line x1="{L}" x2="{w - R}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="#1c1c1c"/>'
                 f'<text x="{L - 4}" y="{Y(v) + 3:.1f}" text-anchor="end">{yfmt.format(v)}</text>')
    for v, name, col in hlines:
        o.append(f'<line x1="{L}" x2="{w - R}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="{col}" stroke-dasharray="3 3"/>'
                 f'<text x="{w - R - 2}" y="{Y(v) - 2:.1f}" text-anchor="end" style="fill:{col}">{E(name)}</text>')
    lx = L + 4
    for s in series:
        pts = " ".join(f"{X(a):.1f},{Y(b):.1f}" for a, b in zip(s["x"], s["y"]) if b == b)
        o.append(f'<polyline fill="none" stroke="{s["c"]}" stroke-width="{s.get("sw", 1.3)}" points="{pts}"/>')
        o.append(f'<text x="{lx}" y="12" style="fill:{s["c"]}">{E(s["n"])}</text>')
        lx += 10 * (len(s["n"]) + 2)
    o.append(f'<text x="{L}" y="{h - 3}">{E(xlabels[0])}</text><text x="{w - R}" y="{h - 3}" text-anchor="end">{E(xlabels[1])}</text></svg>')
    return "".join(o)


def svg_oi(ch, m, w=510, h=230):
    s = ch[(ch.index > m["spot"] * 0.94) & (ch.index < m["spot"] * 1.06)]
    L, R = 40, 6
    n = len(s)
    slot = (w - L - R) / n
    bw = slot * 0.42
    top_h, gap, bot_h = 130, 14, 60
    mx = max(s.ce_oi.max(), s.pe_oi.max()) or 1
    md = max(s.ce_doi.abs().max(), s.pe_doi.abs().max()) or 1
    o = [f'<svg viewBox="0 0 {w} {h}" class="ch">']
    base = 14 + top_h
    for i, (k, r) in enumerate(s.iterrows()):
        x = L + i * slot
        hp, hc = r.pe_oi / mx * top_h, r.ce_oi / mx * top_h
        o.append(f'<rect x="{x:.1f}" y="{base - hp:.1f}" width="{bw:.1f}" height="{hp:.1f}" fill="#00d26a" opacity=".8"/>'
                 f'<rect x="{x + bw:.1f}" y="{base - hc:.1f}" width="{bw:.1f}" height="{hc:.1f}" fill="#ff4d4d" opacity=".8"/>')
        mid = base + gap + bot_h / 2
        for off, d, col in ((0, r.pe_doi, "#00d26a"), (bw, r.ce_doi, "#ff4d4d")):
            dh = d / md * bot_h / 2
            o.append(f'<rect x="{x + off:.1f}" y="{min(mid, mid - dh):.1f}" width="{bw:.1f}" height="{abs(dh):.1f}" fill="{col}" opacity=".7"/>')
        if i % max(1, n // 8) == 0:
            o.append(f'<text x="{x + bw:.1f}" y="{h - 2}" text-anchor="middle">{k:.0f}</text>')
    xs = lambda v: L + (np.searchsorted(s.index.values, v) + 0.5) * slot
    for j, (v, name, col) in enumerate(((m["spot"], "SPOT", "#ffb000"), (m["max_pain"], "MAX PAIN", "#c58cff"))):
        o.append(f'<line x1="{xs(v):.1f}" x2="{xs(v):.1f}" y1="12" y2="{h - 12}" stroke="{col}" stroke-dasharray="3 3"/>'
                 f'<text x="{xs(v) + 3:.1f}" y="{22 + 11 * j}" style="fill:{col}">{name} {v:.0f}</text>')
    o.append(f'<text x="2" y="24">OI {mx / 1e5:.0f}L</text><text x="2" y="{base + gap + 8}">chg</text></svg>')
    return "".join(o)


def svg_hist(end, sd_pct, be_lo, be_hi, spot, w=430, h=150):
    cnt, edges = np.histogram(end * 100, bins=44)
    L, R, T, B = 6, 6, 14, 16
    X = lambda x: L + (x - edges[0]) / (edges[-1] - edges[0]) * (w - L - R)
    Yh = lambda c_: T + (1 - c_ / cnt.max()) * (h - T - B)
    o = [f'<svg viewBox="0 0 {w} {h}" class="ch">']
    if be_lo:
        a, b = (be_lo / spot - 1) * 100, (be_hi / spot - 1) * 100
        o.append(f'<rect x="{X(a):.1f}" y="{T}" width="{X(b) - X(a):.1f}" height="{h - T - B}" fill="#00d26a" opacity=".13"/>')
    for i, c_ in enumerate(cnt):
        o.append(f'<rect x="{X(edges[i]):.1f}" y="{Yh(c_):.1f}" width="{(w - L - R) / len(cnt) - 1:.1f}" height="{h - B - Yh(c_):.1f}" fill="#5d6570"/>')
    for v in (sd_pct * 100, -sd_pct * 100):
        o.append(f'<line x1="{X(v):.1f}" x2="{X(v):.1f}" y1="{T}" y2="{h - B}" stroke="#4db8ff" stroke-dasharray="3 3"/>')
    o.append(f'<text x="{L}" y="11" style="fill:#4db8ff">blue = options 1 SD ({sd_pct * 100:.2f}%)</text>'
             f'<text x="{L}" y="{h - 3}">{edges[0]:.1f}%</text><text x="{w - R}" y="{h - 3}" text-anchor="end">{edges[-1]:.1f}%</text></svg>')
    return "".join(o)


# ---------------------------------------------------------------- page
def closing_panels(panels):
    result = []
    for title, headers, rows, note in panels:
        if title == "15-day decision":
            body = kv([(E(k), sp("am", E(v)) if k == "Watchlist preference" else E(v)) for k, v in rows])
        else:
            body = table([E(h) for h in headers], [[E(v) for v in row] for row in rows]) if rows else ""
        result.append(panel(E(title), body + '<p class="note">' + E(note) + '</p>', True))
    return result


def render(c):
    ts, vs, m1, pv = c["ts"], c["vs"], c["m1"], c["pv"]
    day = c["day"]
    P = []

    # Keep the watchlist and all closing readings in the Plan and Risk views.
    # The supplementary panels below use a different, nearer expiry.
    note = lambda msg: '<p class="note">' + msg + '</p>'
    # ---------- scores
    chg = "<ul>" + "".join(f"<li>{E(x)}</li>" for x in c["changes"]) + "</ul>"
    P.append(panel("Changes since the last report", chg))

    def checks(items):
        return table(["Check", "Value", "Rule", "Result"], [[i["label"], E(i["value"]), sp("mu", E(i["rule"])), chip(i["state"])] for i in items])
    P.append(panel(f"Condor checks {c['ic'][0]}/{c['ic'][1]} · {c['ic'][2].title()}", checks(c["ic"][3])))
    P.append(panel(f"2:1 calendar checks {c['cal'][0]}/{c['cal'][1]} · {c['cal'][2].title()}", checks(c["cal"][3])))
    rows = [[i["label"], E(i["value"]), chip(i["state"], "bias")] for i in c["bias_items"]] + \
           [[sp("am", i["label"]), E(i["value"]), chip(i["state"], "bias")] for i in c["sm_items"]]
    votes = table(["Input", "Reading", "Direction"], rows)


    # ---------- ladder
    spot = m1["spot"]
    groups = {}
    for v_, name_, kind_ in c["ladder"]:
        if abs(v_ - spot) <= spot * 0.03:
            groups.setdefault(round(v_), []).append((name_, kind_))
    prio = ["res", "sup", "trade", "mp", "pin", "band", "hist", "tech"]
    lv = [(k_, " · ".join(dict.fromkeys(n_ for n_, _ in it_)), min((kk for _, kk in it_), key=prio.index)) for k_, it_ in groups.items()]
    lv.append((spot, "SPOT (current index level)", "spot"))
    lv.sort(key=lambda t: -t[0])
    kc = {"res": "dn", "sup": "up", "band": "cy", "hist": "mg", "mp": "am", "pin": "am", "tech": "", "trade": "cy", "spot": "am"}
    rows, rc = [], []
    for k, (v, name, kind) in enumerate(lv):
        near = sum(1 for u in lv if u is not lv[k] and u[2] != "spot" and abs(u[0] - v) <= 40) if kind != "spot" else 0
        star = sp("am", "★") if near else ""
        rows.append([f"{v:,.0f}", sp(kc.get(kind, ""), E(name)), f"{v - spot:+.0f}", f"{100 * (v / spot - 1):+.2f}%", star])
        rc.append("spot" if kind == "spot" else "")
    P.append(panel("Levels around spot", note("Distances are relative to the close. A star groups levels within 40 points.")
                   + table(["Level", "Reference", "Pts", "%", "Group"], rows, "lad", rowcls=rc)))

    # ---------- weekly expiry
    rich = c["rich"]
    rich_t = "" if rich != rich else (sp("up", "above historical move") if rich > 1.1 else sp("dn", "below historical move") if rich < 0.9 else sp("mu", "near historical move"))
    wk = kv([
        (lab("Expiry / days / est. sessions", "Calendar days and estimated weekdays left"), f"{c['e1']:%d %b} / {m1['dte']} / {c['n_sess']}"),
        (lab("ATM straddle", "Call + put at the ATM strike"), f"₹{m1['straddle']:.0f}  (₹{m1['straddle'] * m1['lot']:,.0f}/lot)"),
        ("Straddle breakevens", f"{m1['atm'] - m1['straddle']:,.2f} - {m1['atm'] + m1['straddle']:,.2f}"),
        (lab("Straddle decay / day", "How many points the straddle loses per day"), f"{c['str_theta']:.1f} pts ({100 * c['str_theta'] / m1['straddle']:.0f}%)  ₹{c['str_theta'] * m1['lot']:,.0f}/lot"),
        (lab("1 SD move", "Option-implied one standard deviation move to expiry"), f"±{m1['sd_move']:.0f} pts (±{c['sd_pct'] * 100:.2f}%)  {spot - m1['sd_move']:,.0f} - {spot + m1['sd_move']:,.0f}"),
        (lab("Implied / historical move", "Options' 1SD divided by what Nifty typically moved over the same number of sessions"), f"{n2(rich)}x {rich_t}"),
        (lab("Past 3y: touched / closed outside 1SD", "Share of past windows where high/low reached, or close ended beyond, the 1SD band"), f"{pc(c['touch'])} / {pc(c['outside'])}"),
        (lab("Skew (put IV - call IV)", "Positive: downside protection costs more"), n1(m1["skew"])),
        (lab("Gamma-OI strikes", "Model gamma x total OI. Shows where option activity is concentrated. Not a price-pin forecast and not dealer gamma exposure"), ", ".join(f"{p:.0f}" for p in c["pins"]) or "-"),
    ])
    if c["exc"]:
        wk += table(["History %", "Up", "Level", "Down", "Level"],
                    [[f"{q}%", f"+{u:.0f}", f"{spot + u:,.0f}", f"-{d:.0f}", f"{spot - d:,.0f}"] for q, u, d in c["exc"]])
    wk += table(["Expiry", "DTE (days to expiry)", "IV", "Straddle", "1SD", "PCR", "Max pain", "Skew"],
                [[f"{e:%d%b}{'*' if mets_m['monthly'] else ''}", mets_m["dte"], n1(mets_m["atm_iv"]), f"{mets_m['straddle']:.0f}", f"±{mets_m['sd_move']:.0f}",
                  n2(mets_m["pcr_oi"]), f"{mets_m['max_pain']:.0f}", n1(mets_m["skew"])] for e, mets_m in ((e, c["mets"][e]) for e in c["exps"])])
    P.append(panel("Straddle and expiry comparison", wk + note("The star marks a monthly expiry. Daily decay assumes unchanged forward and IV.")))

    # ---------- vol
    vc = c["vcond"]
    vol = kv([
        ("India VIX", f"{vs['vix']:.2f} (30-day volatility implied by options, expressed per year)"),
        ("1d / 5d change", f"{sp(cls(-vs['chg_pct']), f'{vs['chg_pct']:+.1f}%')} / {sp(cls(-vs['chg5_pct']), f'{vs['chg5_pct']:+.1f}%')}"),
        (lab("Percentile / IV rank (1y)", "Where VIX sits versus the last year"), f"{vs['pctile']:.0f} / {vs['ivrank']:.0f}   range {vs['lo']:.1f}-{vs['hi']:.1f}"),
        ("VIX vs 20d avg", f"{vs['vix']:.2f} vs {vs['avg20']:.2f}"),
        (lab("Actual vol 10d / 20d", "How much Nifty really moved, annualised"), f"{ts['hv10']:.1f} / {ts['hv20']:.1f}"),
        (lab("VIX minus trailing vol (rank)", "Backward-looking: VIX minus the last 20 days of actual movement, and its rank over a year. Not a true forward risk premium"), f"{vs['vix'] - ts['hv20']:+.1f}  ({pc(c['vrp_pct'])})"),
        ("Implied move / day, week", f"±{vs['daily_move_pct']:.2f}% / ±{vs['weekly_move_pct']:.2f}%  (±{spot * vs['daily_move_pct'] / 100:.0f} / ±{spot * vs['weekly_move_pct'] / 100:.0f} pts)"),
        ("Weekly ATM IV vs VIX", f"{m1['atm_iv']:.1f} vs {vs['vix']:.1f}  ({m1['atm_iv'] - vs['vix']:+.1f})"),
        ("5d Nifty / VIX", f"{sp(cls(c['d_n']), f'{c['d_n']:+.1f}%')} / {sp(cls(-c['d_v']), f'{c['d_v']:+.1f}%')}"),
    ])
    if vc:
        vol += (f'<div class="note">{vc["n"]} past days with similar VIX: higher after {vc["horizon"]}d {vc["up_share"]:.0f}% of the time, '
                f'avg {vc["mean_chg"]:+.1f}%; Nifty avg move {vc["avg_abs_nifty"]:.1f}%</div>')
    P.append(panel("VIX and implied moves", vol))

    # ---------- tech
    pv_l = ts["pivots"]
    tech = kv([
        ("Trend", f"{sp('am', ts['trend'])}  ADX {ts['adx']:.0f} (+{ts['pdi']:.0f}/-{ts['mdi']:.0f})  weekly {'above' if ts['weekly_above_ema20'] else 'below'} 20w EMA"),
        ("EMA 20/50/100/200", f"{ts['ema20']:,.0f} / {ts['ema50']:,.0f} / {ts['ema100']:,.0f} / {ts['ema200']:,.0f}"),
        ("RSI / MACD hist (momentum relative to its recent trend)", f"{ts['rsi']:.0f} / {ts['macd_hist']:+.1f}"),
        ("ATR(14) (typical daily range over 14 sessions)", f"{ts['atr']:.0f} pts ({ts['atr_pct']:.2f}%)  today {ts['range_vs_atr']:.1f}x"),
        ("Bollinger %B / width (position inside the price band and how wide it is)", f"{ts['bb_pctb']:.2f} / {ts['bb_width']:.1f}%  {sp('am', 'SQUEEZE') if ts['bb_width_pct'] < 20 else ''}"),
        ("20d hi / lo", f"{ts['hi20']:,.0f} / {ts['lo20']:,.0f}"),
        ("52w hi / lo", f"{ts['hi52']:,.0f} ({100 * (ts['close'] / ts['hi52'] - 1):+.1f}%) / {ts['lo52']:,.0f} ({100 * (ts['close'] / ts['lo52'] - 1):+.1f}%)"),
        ("Close in day range", f"{ts['close_pos'] * 100:.0f}%"),
    ])
    tech += table(["S3", "S2", "S1", "PIVOT", "R1", "R2", "R3"],
                  [[f"{pv_l[k]:,.0f}" for k in ("S3", "S2", "S1", "P", "R1", "R2", "R3")]])
    P.append(panel("Trend and positioning", tech + votes + note(
        f"Direction {c['total']:+d}. Price and OI {c['b_pts']:+d}. Institutional flows {c['sm_pts']:+d}. "
        "Some inputs depend on the same prices."), True))

    # ---------- charts
    P.append(panel("Open interest and daily change", svg_oi(c["ch1"], m1), True))
    h = c["hist"].iloc[-120:]
    t = c["tech"].iloc[-120:]
    xo = lambda idx: [d.toordinal() for d in idx]
    P.append(panel("NIFTY and EMAs · 120 sessions", svg_lines(
        [dict(n="CLOSE", x=xo(h.index), y=h.n_close.values, c="#e8e8e8", sw=1.5), dict(n="EMA20", x=xo(t.index), y=t.ema20.values, c="#4db8ff"),
         dict(n="EMA50", x=xo(t.index), y=t.ema50.values, c="#ffb000"), dict(n="EMA200", x=xo(t.index), y=t.ema200.values, c="#ff4d4d")],
        xlabels=(f"{h.index[0]:%d %b}", f"{h.index[-1]:%d %b}"))))
    v = c["hist"]["vix"].dropna().iloc[-252:]
    P.append(panel("India VIX · 1 year", svg_lines(
        [dict(n="VIX", x=xo(v.index), y=v.values, c="#c58cff", sw=1.5)],
        hlines=[(v.quantile(.2), "20p", "#555"), (v.quantile(.5), "50p", "#777"), (v.quantile(.8), "80p", "#555")],
        xlabels=(f"{v.index[0]:%d %b %y}", f"{v.index[-1]:%d %b}"), yfmt="{:.1f}")))
    ivs = []
    for e, col in zip(c["exps"][:3], ["#4db8ff", "#ffb000", "#00d26a"]):
        s = c["chains"][e]
        s = s[(s.index > spot * 0.96) & (s.index < spot * 1.04)]
        ivs.append(dict(n=f"{e:%d%b}", x=s.index.values, y=s.iv.values * 100, c=col))
    P.append(panel("IV smile by expiry", svg_lines(ivs, hlines=[(vs["vix"], "VIX", "#555")], xlabels=("lower strikes", "higher strikes"), yfmt="{:.1f}")))
    if c["w"]:
        P.append(panel(f"Returns over {c['w']['n']} session(s)",
                       note("Each bar counts past closing moves of that size. Blue lines mark the near-expiry implied move.") +
                       svg_hist(c["w"]["end"], c["sd_pct"], None, None, spot)))

    # ---------- option chain
    ch, m = c["ch1"], m1
    sub = ch[(ch.index >= m["atm"] - 9 * 50) & (ch.index <= m["atm"] + 9 * 50)]
    # Mobile pairs each call reading with the corresponding put at one strike.
    records, row_styles = [], []
    for k, r in sub.iterrows():
        records.append([f"{k:,.0f}", lk(r.ce_oi), lk(r.pe_oi),
                        f"{r.ce_doi / 1e5:+.1f}", f"{r.pe_doi / 1e5:+.1f}",
                        n1(r.ce_iv * 100), n1(r.pe_iv * 100),
                        n1(r.ce_px), n1(r.pe_px)])
        row_styles.append("atm" if k == m["atm"] else "")
    body = table(["Strike", "Call OI", "Put OI", "Call change", "Put change",
                  "Call IV %", "Put IV %", "Call close", "Put close"], records, "chain", rowcls=row_styles)
    P.append(panel(f"Option chain {c['e1']:%d %b}", note("OI and its change in lakh units. ATM is highlighted.") + body, True))

    # ---------- OI flow
    pf = c["pf"]
    flow = table(["Expiry", "OI", "Vol", "Near-5%", "Change"],
                 [[f"{e:%d%b}", n2(pf[e]["pcr_oi"]), n2(pf[e]["pcr_vol"]), n2(pf[e]["pcr_near"]), n2(pf[e]["pcr_change"])] for e in c["exps"]])
    flow += f'<div class="note">PCR: OI = standing, Vol = today, Near-5% = within 5% of spot, Change = today\'s new positions. All expiries OI PCR {c["tot_pcr"]:.2f}</div>'
    ll = lambda lst: ", ".join(f"{k:.0f} ({lk(v)})" for k, v in lst) or "-"
    flow += kv([("Support (put OI)", ll(m["support"])), ("Resistance (call OI)", ll(m["resist"])),
                ("Put OI added (new open positions)", ll(m["fresh_put_writing"])), ("Call OI added (new open positions)", ll(m["fresh_call_writing"])),
                ("Put unwinding", ll(m["put_unwinding"])), ("Call unwinding", ll(m["call_unwinding"])),
                ("Net OI chg puts below / calls above", f"{m['net_put_doi'] / 1e5:+.1f}L / {m['net_call_doi'] / 1e5:+.1f}L")])
    P.append(panel("Put/call ratios and OI walls", flow))
    act = ""
    if c["bu_rows"]:
        act = table(["Strike", "OI chg", "Price", "Activity", "View"],
                    [[f"{r['strike']:.0f}{r['kind']}", f"{r['doi'] / 1e5:+.1f}L", f"{r['px']:.1f} ({r['dpx']:+.1f})", r["label"],
                      sp("up" if r["view"] == "bullish" else "dn", r["view"])] for r in c["bu_rows"]])
        act += f'<div class="note">Option activity by OI size: {sp("up", pc(c["bu_share"]["bull"]) + " bullish")} / {sp("dn", pc(c["bu_share"]["bear"]) + " bearish")}</div>'
    b3 = c["build3"]
    if b3:
        act += f'<div class="note">BUILD-UP SINCE {c["old_date"]}</div>' + kv([
            ("Calls added", ll(b3["calls_added"])), ("Puts added", ll(b3["puts_added"])), ("Calls cut", ll(b3["calls_cut"])), ("Puts cut", ll(b3["puts_cut"]))])
    P.append(panel("Changes by strike", (act or "Unavailable") + note(
        "Activity is inferred from the change in price and open interest. The initiator is unknown.")))

    # ---------- FII
    fut = c["fut"]
    fb = note("FII index futures include multiple indices.")
    if fut:
        fb += kv([(f"Nifty futures {fut['expiry']:%d %b}", f"{fut['close']:,.1f} ({sp(cls(fut['chg_pct']), f'{fut['chg_pct']:+.2f}%')})  OI {fut['doi_pct']:+.1f}%  {sp('am', fut['label'].upper())}"),
                  ("Premium", f"{fut['basis']:+.0f} pts  ({fut['basis_ann']:.1f}% a year)")])
    if c["part"]:
        rows = []
        for who in ("FII", "DII", "Pro", "Client"):
            if who in c["part"]:
                p = c["part"][who]
                d = pv.get("d_fut_net") if (who == "FII" and pv) else None
                rows.append([who, n0(p["fut_long"]), n0(p["fut_short"]), sp(cls(p["fut_net"]), f"{p['fut_net']:+,.0f}"), f"{p['fut_long_pct']:.0f}%",
                             sp(cls(d), f"{d:+,.0f}") if d == d and d is not None else "-",
                             f"{n0(p['call_long'])}/{n0(p['call_short'])}", f"{n0(p['put_long'])}/{n0(p['put_short'])}"])
        fb += table(["Who", "Futures long", "Futures short", "Net", "%L", "Net chg", "Calls L/S", "Puts L/S"], rows, hl=0)
    cl = c["clog"]
    if len(cl):
        last = cl.tail(6).iloc[::-1]
        fb += table(["Cash Rs cr", "FII", "DII"], [[i, sp(cls(r.fii_net), f"{r.fii_net:+,.0f}"),
                    sp(cls(r.dii_net), f"{r.dii_net:+,.0f}") if "dii_net" in r.index and r.dii_net == r.dii_net else "-"] for i, r in last.iterrows()])
        totals = [f"{n}d {v:+,.0f}" if v is not None else f"{n}d unavailable" for n, v in c["cash_totals"].items()]
        fb += '<div class="note">FII net ' + " / ".join(totals) + '</div>' 
    P.append(panel("Futures and FII / DII flows", fb or '<span class="mu">n/a</span>'))

    # ---------- history + events
    lg = c["log8"]
    P.append(panel("Recent reports", table(
        ["Date", "Nifty", "VIX", "PCR", "Put/Call wall", "Max pain", "IC", "CAL", "DIR", "FII %L"],
        [[i, n0(r.spot), f"{r.vix:.1f}", n2(r.pcr_oi), f"{n0(r.put_wall)}/{n0(r.call_wall)}", n0(r.max_pain), f"{r.ic_score:.0f}", f"{r.cal_score:.0f}",
          sp(cls(r.bias_score + (r.smart_score if r.smart_score == r.smart_score else 0)), f"{r.bias_score + (r.smart_score if r.smart_score == r.smart_score else 0):+.0f}"),
          n0(r.fii_fut_long_pct) if "fii_fut_long_pct" in r.index else "-"] for i, r in lg.iloc[::-1].iterrows()]), True))
    if c["events"]:
        P.append(panel("Upcoming events", "<ul>" + "".join(f"<li>{E(x)}</li>" for x in c["events"]) + "</ul>"))

    return dashboard.render(c, P)
