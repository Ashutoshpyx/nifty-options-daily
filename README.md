# NIFTY options terminal with 15-day closing analysis

The dashboard opens with the 15-day decision, trading dates, VIX range, expiry-specific OI levels and four-leg strike tables. The original terminal panels below cover the near expiry, technical charts, OI changes, historical readings and institutional flows. The near-expiry scorecard uses a different expiry horizon.

After each scheduled NSE trading session, the report compares an iron condor with a two-sided ratio calendar. The calendar sells two near-expiry lots and buys one following-expiry lot at the same strike, on both the put and call sides. Each report gives a watchlist preference, the strikes for both eligible structures, and the market readings behind them.

## Run on GitHub

1. Extract the download. Upload its **contents** to the root of your repository on the default branch. Include the hidden directory `.github/workflows/`. Git from the extracted directory works for hidden folders. The workflow must be at `.github/workflows/daily_report.yml`.
2. Enable Actions. In **Settings → Actions → General → Workflow permissions**, allow read and write permissions. The workflow needs to commit reports and dated market data. If a protected branch disallows the bot's push, use a repository or branch configuration that permits the scheduled job to publish.
3. In **Actions → NIFTY closing report → Run workflow**, choose the default branch. The first live report needs the current session's published data. The schedule requests 7 PM IST on weekdays with a 9 PM backup. GitHub can delay scheduled jobs.
4. Open **reports/latest.md** or the run summary. Download the HTML from the run artifact. Archives use the session date. To publish the HTML as a website, select GitHub Actions under Settings → Pages. For a repository without Pages, set the repository Actions variable PUBLISH_PAGES to false.
5. Optional Gmail delivery uses repository Actions secrets `GMAIL_ADDRESS`, `GMAIL_APP_PASSWORD` and `EMAIL_TO`. Optional Telegram delivery uses `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID`. The workflow sends only after a successful repository push. Use the manual **force** input to regenerate and resend a session. This can repeat a previously successful notification.

## How dates and data work

The signal uses the dated NIFTY close. Entry is the next scheduled trading session. The target is 15 calendar days after entry. If that date is closed, the planned exit moves to the preceding session. The first listed expiry strictly after that exit is the short expiry, and the immediately following listed expiry is the calendar's long expiry. The range always uses 15 calendar days.

The live workflow requests the current IST session's NSE F&O bhavcopy and contract master. NIFTY OHLC and India VIX come from Yahoo history with the NSE index close file as fallback. It requires matching dates, chain checks and closely matching index/derivative underlying levels. A missing essential feed fails the run so the scheduled retry can try again. An NSE holiday skips the report. Special weekend sessions are outside this weekday schedule. The holiday file is refreshed from the NSE FO trading calendar when accessible. Maintain calendar coverage for new years.

Optional cash and index-futures positioning use the same session. Missing institutional numbers are marked unavailable. An already published session is skipped unless forced, including when optional figures arrive later. The latest report is a dated closing snapshot. Check live liquidity before using strikes.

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
python -m src.build_report --replay 2026-11-30
```

Offline replay uses the bundled snapshot and dated institutional logs. It writes to `runs/archive/`. Open `docs/index.html` for a ready-made example. For the live session, run `python -m src.build_report`.

Sources: [NSE India VIX](https://www.nseindia.com/static/products-services/indices-indiavix-index), [NSE derivative reports](https://www.nseindia.com/all-reports-derivatives), [GitHub scheduled workflows](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule).
