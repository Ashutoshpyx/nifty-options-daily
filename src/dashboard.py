"""Static, phone-first report. The HTML also works as a standalone mail attachment.

All trading decisions, strikes and risk values come from the existing report.
The four views and their disclosures use native HTML and CSS, without scripts,
external fonts or a live market connection. The Markdown data is never modified.
"""
from html import escape
from pathlib import Path
import math
import re

CSS = Path(__file__).with_name("dashboard.css").read_text(encoding="utf-8")
PLAN = "Market-based trade plan"
DATES = "15-day decision"
OI = "15-day support, resistance and OI build-up"
WATCH = ("Iron condor", "Two-sided 2:1 ratio calendar")
OVERLAY = "Volatility overlay"
SCAN = "EMA Band + HalfTrend stock scan"
MARKET_GAMMA = "Market gamma exposure"
VIX = "VIX spike risk and forward volatility"


def esc(value):
    return escape(str(value), quote=True)


def note(text):
    return f'<p class="note">{esc(text)}</p>' if text else ""


def fold(title, content, hint="", *, opened=False, extra=""):
    """A disclosure avoids duplicating hidden panels and works without JS."""
    badge = f'<span class="badge">{esc(hint)}</span>' if hint != "" else ""
    return (f'<details class="fold {extra}"{" open" if opened else ""}>'
            f'<summary><span>{esc(title)}</span>{badge}</summary>'
            f'<div class="inside">{content}</div></details>')


def stats(values, cls=""):
    return f'<dl class="stats {cls}">' + "".join(
        f'<div><dt>{esc(k)}</dt><dd>{esc(v)}</dd></div>' for k, v in values) + '</dl>'


def factrows(rows):
    return '<dl class="facts">' + "".join(
        f'<div><dt>{esc(k)}</dt><dd>{esc(v)}</dd></div>' for k, v in rows) + '</dl>'


def table(header, rows, cls_="", hl=None, rowcls=None):
    """Trusted markup from render.py. Escape raw labels and cells before calling.

    Keep real headings for screen readers. When the table becomes a stack of
    records, each value gets the same column heading as a visible mobile label.
    """
    fmt = "records" if len(header) >= 4 else "compact"
    labels = "".join(f'<th scope="col">{col}</th>' for col in header)
    result = []
    for i, row in enumerate(rows):
        kind = rowcls[i] if rowcls and rowcls[i] else ("hl" if hl == i else "")
        parts = []
        for label, value in zip(header, row, strict=True):
            txt = f'<span class="field" aria-hidden="true">{label}</span>' if label else ""
            parts.append(f'<td>{txt}<span class="value">{value}</span></td>')
        result.append(f'<tr class="{kind}">{"".join(parts)}</tr>')
    return (f'<table class="{fmt} {cls_}"><thead><tr>{labels}</tr></thead>'
            f'<tbody>{"".join(result)}</tbody></table>')


def measurements(headers, rows, cls=""):
    """Common representation for IV, Greeks, historical data and stresses."""
    if len(headers) == 2:
        return factrows(rows)
    return table([esc(s) for s in headers], [[esc(v) for v in row] for row in rows], cls)


def analysis_panel(panel):
    title, headers, rows, info = panel
    # Collapse only a complete column of identical progress notices. A mix
    # of available and unavailable ranks must retain the per-row readings.
    if rows:
        keep, progress = [], {}
        for i, header in enumerate(headers):
            value = rows[0][i]
            if ("rank" in header.lower() and str(value).startswith("building history (")
                    and all(r[i] == value for r in rows)):
                progress.setdefault(value, []).append(header)
            else:
                keep.append(i)
        if progress:
            info = " ".join(", ".join(dict.fromkeys(labels)) + " · " + value + "."
                            for value, labels in progress.items()) + " " + info
            headers = [headers[i] for i in keep]
            rows = [[r[i] for i in keep] for r in rows]
    if title == "GEX by strike" and rows:
        # The source has four columns of strike/value pairs, read top to bottom.
        # Render independent pairs so they can flow into one or two phone columns.
        info = info.replace("Read down each pair. ", "")
        body = '<p class="note">Strike and net GEX in ₹ crore</p><div class="gex">' + "".join(
            measurements(headers[i:i+2], [r[i:i+2] for r in rows if r[i]])
            for i in range(0, len(headers), 2)) + '</div>'
    else:
        scenario = "vol pts" in " ".join(headers)
        body = measurements(headers, rows, "matrix" if scenario else "") if rows else ""
    title = "Support, resistance and OI" if title == OI else title
    return fold(title.removeprefix("Final plan | ").replace("planned-exit stress", "Planned exit stress")
                .replace("position Greeks", "Position Greeks"), body + note(info))


def quotes(c):
    ts, vs = c["ts"], c["vs"]
    def quote(title, value, change):
        color = "up" if change > 0 else "dn" if change < 0 else "mu"
        display = f"{change:+.2f}%" if math.isfinite(change) else "unavailable"
        return (f'<div><dt>{title}</dt><dd>{value:,.2f}'
                f'<span class="change {color}">{display}</span></dd></div>')
    return ('<dl class="quotes">' + quote('NIFTY 50', ts['close'], ts['chg_pct'])
            + quote("India VIX", vs["vix"], vs["chg_pct"]) + '</dl>')


def decision(plan):
    values = dict(plan[2])
    choice = values.get("Final decision", "Unavailable")
    waiting = choice not in ("Iron condor", "2:1 ratio calendar")
    outlook = values.get("Outlook", "Unavailable")
    badge = "dn" if "bearish" in outlook.lower() else "up" if "bullish" in outlook.lower() else "mu"
    state = "waiting" if waiting else "selected"
    intro = (f'<article class="card decision {state}"><div class="duo">'
             f'<span class="eyebrow">15-day plan</span><span class="bias {badge}">{esc(outlook)}</span></div>'
             f'<h2>{esc(choice)}</h2><p class="reason">{esc(values.get("Market reason") or "Unavailable")}</p>')
    if not waiting:
        # Only the final plan supplies active legs and quantities. Watchlist legs
        # always describe example packages, even if the structures have the same name.
        legs = [(side, values.get(key, "Unavailable")) for side, key in (("Put", "PE legs"), ("Call", "CE legs"))]
        intro += '<div class="legs">' + "".join(
            f'<div><strong>{side}</strong><p>{esc(value).replace("; ", "<br>")}</p></div>'
            for side, value in legs) + '</div>'
        intro += note(values.get("Side quantities if entering"))
        key_risk = ("Estimated net premium", "Estimated expiry loss at full width", "Position risk")
        intro += factrows([(k, values[k]) for k in key_risk if k in values])
        more = [(k, v) for k, v in plan[2] if k not in key_risk and k not in {
            "Final decision", "Market reason", "Original watchlist preference", "Outlook",
            "Side quantities if entering", "PE legs", "CE legs", "Short-strike range floors"}]
        if more:
            intro += fold("Premium and historical touches", factrows(more), extra="inset")
    return intro + "</article>"


def band(plan, summary):
    # Separate the raw VIX range from minimum short distances. Splitting only
    # controls typography. If a label changes, retain the full original text.
    text = summary.get("15-day NIFTY range", "Unavailable")
    band_match = re.fullmatch(r"([\d,]+) to ([\d,]+) \(([^)]+)\)", text)
    if band_match:
        low, high, delta = map(esc, band_match.groups())
        body = (f'<div class="duo"><h3>15-day VIX band</h3><span class="distance">{delta} pts</span></div>'
                '<div class="bounds"><b>'+low+'</b><span>Spot</span><b>'+high+'</b></div>'
                '<div class="axis" aria-hidden="true"><i></i></div>')
    else:
        body = '<h3>15-day VIX band</h3>' + note(text)
    floors = dict(plan[2]).get("Short-strike range floors", "Unavailable")
    pair = re.fullmatch(r"Put <= ([\d,]+); call >= ([\d,]+)\. (.+)", floors)
    if pair:
        screen = stats([("Put at or below", pair[1]), ("Call at or above", pair[2])], "price")
    else:
        screen = note(floors)
    waiting = dict(plan[2]).get("Final decision") == "Wait"
    label = "Watchlist limits" if waiting else "Short strike filters"
    return (f'<article class="card range">{body}<div class="divider"></div>'
            f'<h3>{label}</h3>{screen}</article>')


def dates(summary):
    schedule = summary.get("Entry / target / planned exit", "")
    expiry = summary.get("Short / following expiry", "")
    projected, listed = schedule.split(" / "), expiry.split(" / ")
    if len(projected) != 3 or len(listed) != 2:
        return factrows([("Schedule", schedule or "Unavailable"), ("Expiries", expiry or "Unavailable")])
    entry, target, exit_day = projected
    extra = note("Calendar target " + target + ", adjusted for the weekend.") if target != exit_day else ""
    return (stats([("Est. entry", entry), ("Est. exit", exit_day),
                   ("Short expiry", listed[0]), ("Next expiry", listed[1])], "dates")
            + extra + note("Entry and exit are weekday estimates. Check for market closures."))


def watchlist(plan, summary, screens):
    # The preferences may differ. Show the original watchlist only in this
    # reference section, never as a second order or another final verdict.
    p = dict(plan[2])
    values = [("Watchlist preference", summary.get("Watchlist preference", "Unavailable")),
              ("Watchlist reason", summary.get("Reason", "Unavailable"))]
    if p.get("Final decision") == "Wait":
        values.append(("If entry qualifies later", p.get("Side quantities if entering", "Unavailable")))
    body = note("Example legs for one package per side. Follow the 15-day decision above.") + factrows(values)
    kept_note = ""
    for title in WATCH:
        item = screens.get(title)
        if not item:
            continue
        _, headings, rows, info = item
        body += f'<h4>{esc(title)}</h4>'
        if rows:
            body += measurements(headings, rows, "watch")
            if not kept_note:
                kept_note = info.split(" Selling two near")[0]
        else:
            body += note(info.split(" Touch rates")[0])
        if "uncapped upside" in info:
            body += '<p class="caution">The 2:1 calendar leaves uncapped upside exposure.</p>'
    return fold("Watchlist strikes", body + note(kept_note))


def advisory(item):
    """Show the overlay's three distinct inputs with the reason beside each."""
    _, _, rows, info = item
    items = "".join(f'<div><dt>{esc(k)}</dt><dd>{esc(v)}<small>{esc(r)}</small></dd></div>'
                    for k, v, r in rows)
    return fold("Volatility overlay", f'<dl class="advice">{items}</dl>'+note(info), "Advisory")


def plan_view(screens):
    plan = screens[PLAN]
    summary = dict(screens[DATES][2])
    selection = decision(plan)
    # Keep a severe skew warning visible even when supporting details are closed.
    overlay = screens.get(OVERLAY)
    if overlay:
        for k, value, reason in overlay[2]:
            if k == "Put/call tilt" and "extreme" in (value+" "+reason).lower():
                selection += f'<p class="warn">{esc(reason)}</p>'
    main = selection + band(plan, summary)
    timing = '<article class="card timing"><h3>Trading dates</h3>'+dates(summary)+'</article>'
    details = watchlist(plan, summary, screens)
    if overlay:
        details += advisory(overlay)
    if OI in screens:
        details += analysis_panel(screens[OI])
    floor = dict(plan[2]).get("Short-strike range floors", "")
    windows = re.search(r"(\d+ matched windows\.)$", floor)
    details += fold("How to read the plan", note(screens[DATES][3]) + note(windows[1] if windows else "")
                    + note(plan[3]) + note(summary.get("Date assumptions")))
    return (f'<div class="duopane"><div class="stack">{main}</div>'
            f'<div class="stack">{timing}{details}</div></div>')

def risk_view(screens):
    risk = [p for title, p in screens.items() if title.startswith("Final plan |")]
    selected = dict(screens[PLAN][2]).get("Final decision") in ("Iron condor","2:1 ratio calendar")
    html = ""
    if selected:
        html += '<h2 class="group">Selected position</h2>'
        html += "".join(analysis_panel(p) for p in risk)
    else:
        html += note("No trade selected. Scenarios below use watchlist packages.")
    vix = screens.get(VIX)
    if vix and vix[2]:
        spikes = [(k.replace("VIX up at least ", "VIX +").split(" within ")[0] + " or more",v)
                  for k, v in vix[2] if k.startswith("VIX up at least ")]
        rest = [(k, v) for k, v in vix[2] if not k.startswith("VIX up at least ")]
        html += ('<section class="card"><h3>15-day VIX spike risk</h3>' + stats(spikes, "price")
                 + note("Historical frequencies at similar VIX percentiles.")
                 + fold("Forward volatility and z-scores", factrows(rest)+note(vix[3]), extra="inset")
                 + '</section>')
    gamma = screens.get(MARKET_GAMMA)
    if gamma:
        _, headers, rows, info = gamma
        assumption, sep, method = info.partition("INR crore per 1% spot move.")
        html += ('<section class="card"><h3>Market gamma exposure</h3>'
                 + (stats(zip(headers, rows[0], strict=True)) if rows else note("Unavailable"))
                 + note(assumption.strip())
                 + (fold("GEX calculation and coverage", note(sep + method), extra="inset") if sep else "")
                 + '</section>')
    exclude = {PLAN, DATES, OI, *WATCH, OVERLAY, VIX, MARKET_GAMMA, SCAN}
    other = [p for name, p in screens.items() if name not in exclude and
             not name.startswith(("Final plan |", "EMA scan |"))]
    html += '<h2 class="group">Volatility and watchlist risk</h2>'
    return '<div class="stack">' + html + "".join(analysis_panel(p) for p in other) + "</div>"


def market_view(c, screens, parts):
    near = c["m1"]
    metrics = [
        ("PCR OI", f'{near["pcr_oi"]:.2f}'),
        ("ATM IV", f'{near["atm_iv"]:.1f}%'),
        ("1 SD move", f'±{near["sd_move"]:,.0f}'),
        ("Max pain", f'{near["max_pain"]:,.0f}'),
        ("Put wall", f'{near["put_wall"]:,.0f}'),
        ("Call wall", f'{near["call_wall"]:,.0f}'),
    ]
    tiles = "".join(f'<div><small>{label}</small><b>{val if "nan" not in val else "Unavailable"}</b></div>'
                    for label, val in metrics)
    intro = (f'<section class="card"><h3>Near expiry · {c["e1"]:%d %b %Y}</h3>'
             f'<div class="tiles">{tiles}</div>' + note("These readings use the nearest expiry. The 15-day plan uses later contracts.") + "</section>")
    summary = dict(screens[DATES][2])
    readings = [(k, v) for k, v in summary.items()
                if k in {"Closing technicals", "India VIX", "Institutional positioning"}]
    intro += fold("Closing indicators and flows", factrows(readings))
    return '<div class="stack">'+intro+"".join(parts)+'</div>'


def stocks_view(screens):
    """Keep all original scanner rows in their original order. Each stock has
    a single small summary, with the rest of its columns available on tap."""
    scan = screens.get(SCAN)
    if not scan:
        return note("Stock scanning is unavailable in this report.")
    text = scan[3]
    match = re.match(r".*?Scanned (\d+) of (\d+) symbols in the supplied watchlist\. (.*)", text)
    weekly = re.search(r"Weekly signals through (\d{2} \w{3} \d{4})\.", text)
    title = "Weekly EMA + HalfTrend" if weekly else SCAN
    body = f'<h2 class="group">{esc(title)}</h2>'
    if weekly:
        body += note(f"Confirmed through {weekly[1]} · Refreshed daily")
    if match:
        body += (f'<p class="coverage">{match[1]} of {match[2]} stocks scanned</p>'
                 + fold("How to read the scan", note(match[3])))
    else:
        body += note(text)
    for name, (_, headers, rows, info) in screens.items():
        if not name.startswith("EMA scan | "):
            continue
        records = []
        for row in rows:
            data = dict(zip(headers, row, strict=True))
            label = data.pop("Stock")
            grade = data.pop("Grade", "")
            close = data.pop("Close")
            score = data.pop("RSI score /100", None)
            rank = (f'<small>RSI score {esc(score)}</small>' if score is not None else "")
            records.append(f'<details class="stock"><summary><span>{esc(label)}'
                           f'<small>{esc(grade)}</small></span><span>₹{esc(close)}{rank}</span>'
                           f'</summary>{stats(data.items())}</details>')
        body += fold(name.removeprefix("EMA scan | "), "".join(records) or note(info),
                     len(rows), extra="stock-list")
    return '<div class="stack">'+body+'</div>'


def render(c, market_parts):
    day = c["day"]
    screens = {panel[0]: panel for panel in c["closing"]}
    if len(screens) != len(c["closing"]):
        raise ValueError("Duplicate report section")
    views = {
        "plan": ("Plan", plan_view(screens)),
        "risk": ("Risk", risk_view(screens)),
        "market": ("Market", market_view(c, screens, market_parts)),
        "stocks": ("Stocks", stocks_view(screens)),
    }
    # Native page fragments support browser back, direct links and standalone
    # attachments. Without CSS the four sections still read in the same order.
    anchors = "".join(f'<span id="{name}" class="anchor"></span>' for name in views)
    links = "".join(f'<a href="#{name}">{label}</a>' for name, (label, _) in views.items())
    panels = "".join(f'<section class="view {name}" aria-label="{label}">{body}</section>'
                     for name, (label, body) in views.items())
    alerts = list(c["warnings"])
    if c["age_days"] >= 2:
        alerts.insert(0, f'Stale data at build time · {c["age_days"]} days old')
    warnings = "".join(f'<div class="warn">{esc(msg)}</div>' for msg in alerts)
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#0c1119">
<title>NIFTY OPTIONS {day:%d %b %Y}</title><style>{CSS}</style></head>
<body>{anchors}<div class="shell">
<header><div class="mast"><h1><svg aria-hidden="true" viewBox="0 0 26 24" width="24" height="22">
<path d="M4 7v14M13 3v16M22 1v13" stroke="currentColor" stroke-width="1.6"/>
<path d="M4 10v8M13 6v9M22 4v7" stroke="currentColor" stroke-width="5.8"/></svg>
NIFTY <span>Close</span></h1><time datetime="{day.isoformat()}">{day:%a, %d %b %Y}</time></div>
{quotes(c)}</header>
<nav aria-label="Report sections">{links}</nav>
<main>{warnings}{panels}</main>
<footer>End-of-day research · {esc(c["generated"])}<br>Model estimates. Confirm live prices and liquidity.</footer>
</div></body></html>"""

