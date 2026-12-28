# NIFTY options terminal with 15-day closing analysis

The dashboard opens with the market-based trade plan, followed by the 15-day watchlist decision, trading dates, VIX range, expiry-specific OI levels and four-leg strike tables. The original terminal panels below cover the near expiry, technical charts, OI changes, historical readings and institutional flows. The near-expiry scorecard uses a different expiry horizon.

After each scheduled NSE trading session, the report compares an iron condor with a two-sided ratio calendar. The calendar sells two near-expiry lots and buys one following-expiry lot at the same strike, on both the put and call sides. Each report gives a watchlist preference, the strikes for both eligible structures, and the market readings behind them.

## Market-based trade plan

The first panel gives **Iron condor**, **2:1 ratio calendar**, or **Wait**.
Both strategies are eligible. Every choice uses the closing date's inputs and
the original 15-day window. Missing required data, a five-session VIX increase
of at least 10%, an elevated matched VIX spike frequency (35% or above), or
front ATM IV at or below HV20 can give Wait. The original watchlist preference
is displayed separately from the final search.

* **Range.** Use completed historical windows of the planned holding-period
  length in trading sessions. Require at least 30 windows whose starting VIX
  is within 20% of today's level. Compute the 80th percentile of each side's
  maximum excursion. The minimum short distance on each side is the wider
  of that historical threshold and the volatility-adjusted VIX half-width,
  plus 0.25 ATR on the trend-exposed side. Search one additional adjusted
  VIX half-width beyond each floor. Missing samples give Wait.
* **Calendar.** Search the liquid matching strikes across both expiries.
  Retain the original preference conditions: ADX below 22, VIX percentile
  at most 50, front PCR between 0.80 and 1.30, front IV premium at least one
  point at both strikes, matching lots and suitable institutional positioning.
  Compare complete two-sided candidates by lower matched-window joint touch
  frequency, then the smaller IV gap across the sides (prefer larger),
  estimated net premium and minimum leg OI. Both near shorts and back
  longs must have qualifying traded quotes.
* **Condor.** If calendar conditions do not qualify, check complete protected
  spreads with ADX below 25. Require a net credit of at least 15% of estimated
  expiry loss, then rank by lower joint touch frequency, higher net credit
  relative to expiry loss, smaller expiry loss on ties and minimum leg OI.
  Extreme downside skew can suppress additional put spreads.
* **Historical touches.** The put, call and either-side touch rates use the
  actual candidate strikes and are calculated on the matched historical
  windows. The finish-outside rate uses their final index close. These are
  overlapping descriptive windows, not independent observations, execution
  simulations or estimated trade win probabilities.
* **Quantities.** Bullish and mildly bullish use two put packages and one call.
  Bearish and mildly bearish use one put and two calls. Neutral uses one each.
  Set normal_units and heavy_units in PLAN in src/config.py. Each calendar
  package always sells two front lots and buys one following-expiry lot at the
  identical strike. Each condor-side package buys one wing per short lot.
* **Risk readings.** The condor shows its estimated full-width expiry loss
  for those quantities. The calendar shows its residual uncapped upside risk.
  No maximum rupee loss or scenario loss limit enters eligibility.
  The assumed round-trip friction is INR 50 per individual option lot.
  The final-plan stress table reprices the exact selected signed lots at the
  planned exit, using Black-76 with the original EOD IV per strike, unchanged
  annualised implied carry and the configured -3, 0, +3, +6 vol-point shocks.
  The back-expiry IV shock is scaled by sqrt(Tfront/Tback) at the report date.
  P&L equals the exit signed mark minus the EOD signed mark and the round-trip
  allowance. Actual entry fills may differ. The companion Greeks show the
  selected position at report close and modeled exit at unchanged spot and IV.
  When the final decision is Wait, the final-plan risk panel is unavailable.
  The overlay below is a separate market reading; its GEX opinion is advisory.

## Run on GitHub

This is the full project. The report needs no NSE holiday API, saved holiday list, or annual calendar update. Both the iron condor and the two-sided 2:1 ratio calendar are included.

1. Extract the ZIP. For a new repository, commit **all the extracted contents** at the root of the default branch, including `.github/workflows/daily_report.yml` and `data/`. Check that you see `src/`, `tests/` and `README.md` next to `.github/` on GitHub.
2. For an existing repository, replace the workflow, `src/`, `tests/`, `requirements.txt`, `pytest.ini` and `README.md` with this version. Merge the bundled archives without overwriting newer `data/`, `reports/` or `docs/`. Include the saved 30 November and 8 December 2026 snapshots for the tests. The old holiday updater and its CSV and coverage files can be removed. No current code uses them.
3. Enable GitHub Actions. Check **Settings > Actions > General > Workflow permissions**. The report job requests `contents: write` to commit dated data and reports. The default branch must allow the workflow to push.
4. For email or artifacts without a website, set the repository variable `PUBLISH_PAGES` to `false` under **Settings > Secrets and variables > Actions > Variables**. To publish a website, enable GitHub Actions under **Settings > Pages** and leave that variable unset.
5. Set `GMAIL_ADDRESS` and `GMAIL_APP_PASSWORD` in repository Actions secrets. `EMAIL_TO` sets the recipient and defaults to the sender. The aliases `GMAIL_USER` and `MAIL_TO` still work. Missing Gmail credentials now fail the email step. Telegram remains optional via `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID`. Keep credentials out of source files.
6. Weekday runs are scheduled for 7 PM and 9 PM IST. For a manual run, open **Actions > NIFTY closing report > Run workflow** on the default branch. **Build and email today** sends the current session’s verified report or builds it if needed. Choosing it again resends the email. **Rebuild and resend today** refreshes market data and repeats configured notifications. **Website only (no email)** republishes the last verified dashboard.
7. Check the date in `reports/latest.md` and `docs/index.html`. A successful publication also provides a run summary and a downloadable artifact. The ZIP contains historical examples. Open `examples/replay-2026-12-08.html` or `examples/replay-2026-12-08.md` to see the updated layout offline.

## Check email delivery

Open the run summary. **Gmail accepted** means the mail server accepted the message. A missing NSE file leaves the last report untouched and sends nothing. The next scheduled run checks again for its intended date.

A new report commit includes `data/email/YYYY-MM-DD.pending`. Gmail acceptance clears that marker in a second commit. If sending fails, the backup can retry the verified report for the same date without downloading it again. If the confirmation commit fails after Gmail accepts the message, check the inbox before retrying because delivery may repeat.

## How dates and data work

- **Is there a report today?** The two evening jobs use the same trading date for the stock scanner and options report. If GitHub starts a scheduled run between midnight and 11:59 AM IST, the job checks the preceding evening's date before the weekend check. A delayed Friday job can therefore complete early Saturday. Manual runs keep the current IST date. There is no search for an earlier open session if the intended date was a holiday. If both download attempts return HTTP 404, the run logs a missing publication and stops without replacing the previous report, committing, deploying or sending a message. The exchange may be closed or the file may be late. The 9 PM run checks independently. A missing file for an explicit `--date` raises an error. Automatic weekend runs skip special Saturday and Sunday sessions.
- **Data checks.** Network failures, denied access, corrupt files, a mismatched date or invalid required market data remain visible as errors. Live reports still require the dated NSE contract master and bhavcopy. NIFTY OHLC and India VIX use Yahoo history with the NSE index close file as fallback. Checks on the option chains, spot and futures remain in place.
- **Entry and exit.** Entry is the next weekday after the signal. The target is 15 calendar days after that estimated entry. A Saturday or Sunday target rolls back to Friday. The report labels dates and forward session counts as estimates. A weekday closure can affect the plan and the historical comparison window. Confirm trading dates before placing orders. The VIX band still uses 15 calendar days.
- **Contract expiries.** Take the first listed expiry strictly after the estimated exit and the following listed expiry. The live report reads the dated master and checks the option rows. Offline replay uses stored option expiry dates and matches monthly dates to NIFTY futures in the snapshot. This includes exchange-shifted expiries and works across year-end.
- **Historical sessions.** The 5- and 20-session FII cash totals use dates with observed NIFTY closes through the report date. A missing or inconsistent cash observation makes the total unavailable.

Optional cash and index-futures positioning use the same session. Missing institutional numbers are marked unavailable. Scheduled runs skip reports already published for that date unless email is pending. Use **Rebuild and resend today** for updated optional figures. The latest report is a dated closing snapshot. Check live liquidity before using strikes.

## Selection rules

- Scale the India VIX reading to a 15-day NIFTY move using spot × VIX/100 × √(15/365). India VIX measures a 30-day volatility horizon. Scaling is an approximation. The band describes an endpoint move.
- Report technical trend, RSI, ADX, EMAs, ATR, both expiries' total OI PCR, largest out-of-the-money OI levels and additions, FII/DII net cash, and FII index futures long share. Positive aggregate institutional cash flow with at least 65% FII futures long, or negative flow with at most 35% long, flags directional positioning.
- Search for shorts one to two implied moves away. Shift the search interval out another quarter ATR on the uptrend call side or downtrend put side. Among candidates with positive OI, settlement price and IV, require at least 50 traded contracts. Prefer positive daily OI change, then greater total OI, then greater OI addition. The same screens apply to short strikes in both setups.
- Condor wings are 200 points wide on each side, expanding to 500 on the trend side. All four legs must qualify. Unequal wings give different risk on the two sides.
- Calendar candidates also require matching contract sizes across expiries and activity and usable IV at the far strike. Preference requires ADX below 22, VIX percentile at most 50, short-expiry PCR from 0.8 to 1.3, and near IV at least one percentage point above far IV on **both** sides. Directional institutional flow favors the protected condor. Missing flow yields Wait when the calendar would otherwise qualify.
- A five-session VIX rise of 10% or more yields **Wait**. Otherwise an eligible condor is preferred when the calendar filters fail. Historical touch frequencies use overlapping past windows as long as the planned trade's number of trading sessions and are descriptive.
- Parameters are research heuristics. The screen excludes P&L from selection and reporting. The 2:1 calendar has residual short option exposure, including uncapped upside risk.

## Replay the included sessions

Use Python 3.12 from the repository root.

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -t .
python -m src.build_report --replay 2026-12-08
```

Offline replay uses the bundled snapshot and dated institutional logs. It writes to `runs/archive/`. Open `runs/archive/docs/index.html` for the replayed HTML. For the live session, run `python -m src.build_report`.

Sources: [NSE India VIX](https://www.nseindia.com/static/products-services/indices-indiavix-index), [NSE derivative reports](https://www.nseindia.com/all-reports-derivatives), [GitHub scheduled workflows](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule).

## Volatility overlay

The new tables follow the closing screen in both HTML and Markdown. All outputs
are EOD heuristics. They cannot place orders or alter `closing.preference()`,
the outlook, the selected strikes, the original VIX band or the liquidity gates.
The two expiry roles are the first listed expiry after the planned exit and
the following listed expiry. They can differ from the weekly terminal dates.
All new settings are in `VOL` in `src/config.py`.

### Reading the decision

1. **Range width.** Compare the front ATM IV with a blended RV reference.
   The reference is the average of HV20 and today's VIX times the historical
   median next-15-day RV/VIX ratio. This gives equal weight to recent returns
   and previous similar volatility conditions. Divide the reference by front
   IV. Keep 1.00 within 3% of parity, otherwise clip to 0.75–1.30. Rich IV
   tightens the band and cheap IV widens it relative to this reference.
   Multiply the original half-width by that factor, then subtract from spot
   for the put and add for the call. These are unrounded search levels
   displayed to the nearest point. A level can fall between strikes.
   Use the original eligible legs to check liquidity, wings and far quotes.
2. **Structure lean.** Wait takes priority if the original screen says Wait,
   key inputs are missing, the historical +20% spike frequency reaches 35%,
   or front IV does not exceed HV20. Otherwise a qualified 2:1 calendar needs
   positive estimated GEX and a front premium of at least one vol point on
   each side. The alternative is a qualifying iron condor, otherwise Wait.
   The comparison explicitly identifies disagreement with the base screen.
3. **Put/call tilt.** A bullish or mildly bullish outlook suggests more put
   packages in either structure. A bearish or mildly bearish outlook favours more call packages. An ordinary negative call-minus-put risk
   reversal indicates a put premium. Positive GEX suggests damping in both
   directions, without predicting direction. A put premium of 3 points at
   25 delta or at either selected front put versus ATM, or a front RR at or
   below its 10th percentile, triggers a downside warning. Treat an extreme
   reading as a reason to reconsider adding puts. Tilt never overrides Wait.

### Reading the supporting tables

- **Implied vs realised volatility.** The ATM measure averages call and put IV
  at the closest strike to the underlying. The existing chain inverts EOD
  premiums with Black-76. HV10 and HV20 are sample standard deviations of
  daily close log returns, annualised by the square root of 252. Parkinson
  volatility uses 20 high/low ranges and misses overnight gaps. The spread
  is IV minus RV in vol points. IV/RV above one means IV exceeds that
  particular historical measure. The three measures can disagree.
- **VIX spike risk and forward volatility.** Within the last three years,
  compare each starting close's trailing 252-valid-close VIX percentile with
  today's rank (within 15 percentile points). Use only completed 15-calendar-day
  windows, with at least seven returns and no missing NIFTY close or VIX in the
  window. The first return starts at the conditioning close. Use the median
  annualised forward sample SD divided by starting VIX and count the share
  whose maximum later VIX close reached +20% or +30% within the window.
  At least 20 windows must qualify. They overlap, so these frequencies are
  descriptive. Intraday spikes are invisible. Vol-of-vol is the annualised
  20-session sample SD of VIX log changes. Z-scores centre the latest one-
  and five-session log changes on their previous 60 corresponding changes
  and divide by that sample SD. Higher readings flag volatility stress.
- **25-delta skew and curvature.** Interpolate in absolute forward delta using
  liquid OTM strikes that bracket 0.25, no more than 0.15 apart in delta.
  RR is call IV minus put IV. Butterfly is average wing IV minus ATM IV.
  A higher butterfly means wings cost more in IV terms relative to ATM.
- **Short-strike skew and term structure.** Read each structure separately.
  Compare its short strike IV with the same expiry's ATM. A positive
  front-minus-back gap flags an inversion. A missing matching quote leaves
  the gap unavailable. A condor can still qualify without that back quote.
- **Short-strike touch comparison.** Twice absolute Black spot delta,
  capped at 100%, is a rough expiry proxy. Compare it with the original
  overlapping high/low touches through the planned exit. A larger positive
  gap suggests relatively expensive protection. Different horizons, skew
  and jumps limit this comparison. It cannot prove overpricing.
- **Position gamma and theta.** These are projections for the selected legs,
  including condor wings and calendar longs. No broker positions are read.
  Position Greeks use the same directional package counts as the final plan,
  applied to the watchlist legs printed in their tables. Condor legs in the final
  plan may differ after the matched-window strike search. The scenario grids
  have their own clearly labelled one-package-per-side basis.
  At entry, exit and short expiry, hold spot, strike IV and implied carry
  constant. Gamma is the change in rupee delta per index point. Theta is
  one calendar day's model change at fixed forward. Gamma/theta is signed,
  in days per point squared, and unavailable at zero theta. At settlement
  the expiring option has zero gamma away from its strike and undefined
  gamma at the strike. Calendar longs still have time remaining. A zero
  settlement gamma gives no assurance of low risk just before expiry.
- **Net vega and Black-76 grids.** Sold and bought columns add to the
  rupee change from a parallel one-vol-point rise for the configured size.
  Each grid instead uses one put and one call package and reports signed
  current values in rupees. Compare a cell with the centre mark to measure
  the instantaneous change. Spot shocks use the original 15-day half-width,
  forwards scale with spot, and strike IVs shift without time passing.
  The back shock is the front shock times sqrt(front time / back time),
  an assumed damping factor. No fills, fees or performance are simulated.
  The extra short call in a ratio calendar leaves uncapped upside exposure.
- **Market gamma and GEX by strike.** Assume dealers own calls and are short
  puts. Real inventory cannot be inferred from OI. Sum signed spot gamma
  times OI times spot squared times 0.01, in INR crore per 1% move. NSE OI
  in these snapshots is already in underlying units. Only validated report
  expiries and side-specific valid IVs enter. The first coverage percentage
  is for those expiries (85% minimum), the second is for the entire file.
  Positive net exposure implies a pinning heuristic, negative implies an
  expansion heuristic. The flip is the nearest sign change found by
  repricing aggregate gamma within 12% either side with fixed OI, IV and
  proportional forwards. A missing crossing stays unavailable.

### Maintaining history offline

From the repository root after installing requirements, run:

```bash
python -m src.backfill_volatility
python -m unittest discover -s tests -t .
python -m src.build_report --replay 2026-12-08
```

The backfill reuses the gated replay for every saved snapshot and atomically
merges only the new `vol_` fields by date into
`data/verified_v1/history/daily_metrics.csv`. It does not publish reports.
It stops before writing on a failed check. The packaged CSV includes the
nine available dates. Each rank uses finite observations for its own field
within the last calendar year through the report date, counting today once
and including ties. With fewer than 20, the table shows
`building history (n/20)`. Missing inputs stay unavailable. P90 means 90%
of observed values were at or below today's value. The original weekly IV
columns are never substituted for the 15-day legs.

Replay reads only prior verified metrics for the overlay and writes to
`runs/archive/docs/YYYY-MM-DD.html` and `runs/archive/reports/YYYY-MM-DD.md`.
The verified archive remains separate. The live workflow continues to
publish in `docs/` and `reports/`. The overlay uses only the existing EOD
chains and daily NIFTY/VIX history, with no new feeds or intraday observations.


## Weekly stock charts with a daily scan

The same NIFTY closing workflow refreshes the stock watchlist after each trading day. The regular 7 PM IST run and 9 PM backup are unchanged. The options analysis runs separately from the stock calculations.

### Reading the Stocks tab

- **Confirmed through** names the last completed weekly candle. The scanner groups Yahoo daily bars by trading week, using the first open, highest high, lowest low, final close and total volume. EMA 100, 200 and 400, HalfTrend, the 200–400 band and both five-bar setup windows all use weekly candles. Stocks require a current session bar and at least 400 completed weeks.
- **BUY A** means the weekly EMAs are stacked upward, a weekly close entered the band and HalfTrend flipped up on or after that close. Both events must fall within the last five weekly candles. The stack must remain bullish with the latest weekly close at or above EMA 400 and HalfTrend still up. SELL A mirrors these conditions. WATCH means a current weekly band close without a confirmed turn. A setup may appear again on successive days.
- **Forming this week** compares the last confirmed label with the current weekly candle after each completed daily session. These changes can disappear before Friday. Friday closes confirm the week. If Friday has no report, the next week's first scan uses the last observed session of the prior week. A missing symbol at the expected weekly close is marked in Coverage.
- **Prices** use the confirmed close for the weekly HalfTrend line and signed risk distance. Latest shows the most recent daily close. Coverage records the confirmed and developing EMA values, HalfTrend levels, directions and labels. The indicators give context only and do not place orders.
- **Ranking** keeps A ahead of WATCH. The 14-period Wilder RSI score uses 35% prior monthly RSI, 40% prior weekly RSI and 25% daily RSI at the last session of the qualifying weekly band candle. Higher timeframes use the period before that observation's respective week or month for each reading. SELL reverses the direction. Daily RSI earns full points at 40–45 for BUY and 55–60 for SELL, declining linearly over 20 points outside the band. Missing scores rank last. Oversold BUY and extended SELL use weekly bars and retain depth ranking.

The dashboard, Markdown report and attached workbook use the same scan. The workflow stores the workbook under reports/ema. Offline replay reads the original dated workbook, including historical daily scans. If a live weekly scan fails, an older daily workbook cannot replace it. The supplied watchlist stays as configured in src/ema_scanner.py. RSI weights are in src/config.py.
