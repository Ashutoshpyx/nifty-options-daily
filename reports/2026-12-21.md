# NIFTY closing report | 21 Dec 2026

## Market-based trade plan

| Reading | At the close |
|---|---|
| Final decision | Wait |
| Market reason | Front IV 12.75% does not clear HV20 15.21%. |
| Original watchlist preference | Iron condor |
| Outlook | Bearish |
| Side quantities if entering | 1 put / 2 call packages, 65 units per lot. |
| Short-strike range floors | Put <= 24,665; call >= 26,392. 539 matched windows. |

EOD selection. Estimated round-trip allowance INR 50 per individual option lot. Range floors combine adjusted VIX with the 80% historical excursion quantile, matching VIX within 20%. Past touch frequencies use overlapping completed windows, not a P&L or win-rate estimate. Risk amounts are descriptive. Confirm prices and liquidity at entry.

## 15-day decision

| Reading | At the close |
|---|---|
| Watchlist preference | Iron condor |
| Reason | Prefer the protected wings because ADX 30.2 exceeds the range filter, the smaller near/far IV gap is below one vol point. |
| Entry / target / planned exit | 22 Dec 2026 / 06 Jan 2027 / 06 Jan 2027 |
| Date assumptions | Entry, exit and session counts are weekday estimates. Confirm market closures before trading. Expiries come from listed contracts. |
| Short / following expiry | 12 Jan 2027 / 19 Jan 2027 |
| 15-day NIFTY range | 24,857 to 26,268 (±706) |
| Closing technicals | NIFTY 25,562.55 (-0.65%) · Mixed / changing · RSI 52.9 · ADX 30.2 |
| India VIX | 13.61 · percentile 47 · five-session change -9.1% |
| Institutional positioning | Directional · FII cash -9,430 and DII cash +7,655 crore · FII index futures long share 23.7% |

VIX band = closing NIFTY × annualised VIX / 100 × √(15/365), on either side of spot. The index can cross this band during the holding period.

## 15-day support, resistance and OI build-up

| Expiry | OI PCR | Put support | Call resistance | Put OI added | Call OI added |
|---|---|---|---|---|---|
| 12 Jan | 0.81 | 24,500 (1.15L), 25,000 (1.10L), 25,500 (0.79L) | 27,000 (1.64L), 26,000 (1.47L), 26,500 (1.06L) | 24,500 (0.45L), 24,000 (0.35L), 24,800 (0.29L) | 27,000 (0.75L), 26,500 (0.51L), 26,000 (0.41L) |
| 19 Jan | 0.92 | 24,500 (0.23L), 25,000 (0.14L), 24,800 (0.10L) | 27,000 (0.25L), 26,500 (0.15L), 26,800 (0.10L) | 24,800 (0.07L), 25,000 (0.05L), 25,500 (0.05L) | 27,000 (0.11L), 26,500 (0.07L), 26,000 (0.05L) |

Figures in parentheses are underlying units in lakh. PCR uses total put OI divided by total call OI for the listed expiry.

## Iron condor

| Short leg | Long leg | Short distance | Short OI (change) | Volume short / long | Past short touches |
|---|---|---|---|---|---|
| Sell 1 × 24,500 PE · 12 Jan | Buy 1 × 24,300 PE · 12 Jan | 4.2% | 114,790 (+45,110) | 2,824 / 229 | 13% (738 windows) |
| Sell 1 × 26,500 CE · 12 Jan | Buy 1 × 26,700 CE · 12 Jan | 3.7% | 106,080 (+51,480) | 3,716 / 915 | 15% (738 windows) |

Touch rates use overlapping historical windows matched to the estimated weekday count through the planned exit.

## Two-sided 2:1 ratio calendar

| Short leg | Long leg | Short distance | Short OI (change) | Volume short / long | Past short touches | Near / far IV (gap) |
|---|---|---|---|---|---|---|
| Sell 2 × 24,500 PE · 12 Jan | Buy 1 × 24,500 PE · 19 Jan | 4.2% | 114,790 (+45,110) | 2,824 / 446 | 13% (738 windows) | 14.24% / 14.19% (+0.05 pts) |
| Sell 2 × 26,500 CE · 12 Jan | Buy 1 × 26,500 CE · 19 Jan | 3.7% | 106,080 (+51,480) | 3,716 / 571 | 15% (738 windows) | 12.08% / 12.31% (-0.22 pts) |

Touch rates use overlapping historical windows matched to the estimated weekday count through the planned exit. Selling two near lots and buying one far lot on each side leaves uncapped upside exposure.

## Final plan | planned-exit stress


Unavailable: no complete final plan or valid repricing inputs.

## Volatility overlay

| Decision | Advisory only | Why |
|---|---|---|
| Range width | Widen 1.035x / put 24,832 / call 26,293 | Front IV 12.75% vs blended RV 13.19% (HV20 and matched forward RV). |
| Structure lean | Wait (DISAGREES with preference: Iron condor) | Front IV minus HV20 is -2.46 points, below the premium requirement. |
| Put/call tilt | Heavier call-side selling in both | Bearish. Extra calls: skew does not support, market gamma supports. Wait takes priority. |

EOD heuristics only. Band edges are reference levels before liquidity checks. The final plan reports the intended side quantities and qualifying legs.

## Implied vs realised volatility

| Expiry | ATM IV | Measure | RV | IV - RV | IV/RV | Spread rank (1y) |
|---|---|---|---|---|---|---|
| Front 12 Jan | 12.75% | HV10 | 8.62% | +4.13 | 1.479x | building history (1/20) |
| Front 12 Jan | 12.75% | HV20 | 15.21% | -2.46 | 0.838x | building history (1/20) |
| Front 12 Jan | 12.75% | Parkinson 20 | 11.77% | +0.98 | 1.083x | building history (1/20) |
| Back 19 Jan | 13.17% | HV10 | 8.62% | +4.55 | 1.528x | building history (1/20) |
| Back 19 Jan | 13.17% | HV20 | 15.21% | -2.03 | 0.866x | building history (1/20) |
| Back 19 Jan | 13.17% | Parkinson 20 | 11.77% | +1.40 | 1.119x | building history (1/20) |

Annualised. Positive spreads mean IV exceeds trailing realised volatility. Parkinson uses daily high/low ranges. Ranks compare available observations for the same expiry role.

## VIX spike risk and forward volatility

| Historical measure | Reading |
|---|---|
| Median next 15-day RV / starting VIX | 0.821x |
| VIX up at least 20% within 15 days | 18.4% |
| VIX up at least 30% within 15 days | 9.2% |
| VIX vol-of-vol (20 sessions, annualised) | 42.69% |
| VIX 1-day / 5-day z-score | +0.26 / -1.00 |

98 overlapping completed windows within 15 percentile points of today's 46.8 rank. Spikes use the highest subsequent EOD close. Z-scores compare log changes with the preceding 60 like-horizon changes.

## 25-delta skew and curvature

| Expiry | ATM % | Put % | Call % | Risk reversal | RR rank | Butterfly | BF rank |
|---|---|---|---|---|---|---|---|
| Front 12 Jan | 12.75 | 13.17 | 12.19 | -0.98 | building history (1/20) | -0.06 | building history (1/20) |
| Back 19 Jan | 13.17 | 13.53 | 12.39 | -1.14 | building history (1/20) | -0.21 | building history (1/20) |

RR = call IV minus put IV. Negative means richer puts. Butterfly = average wing IV minus ATM IV. Interpolate between liquid OTM quotes in absolute forward delta. Spreads in vol points.

## Short-strike skew and term structure

| Structure | Short | Front IV / vs ATM | Rank | Back IV / vs ATM | Rank | Front - back | Gap rank |
|---|---|---|---|---|---|---|---|
| Iron condor | 24,500 PE | 14.24 / +1.49 | building history (1/20) | 14.19 / +1.02 | building history (1/20) | +0.05 inverted | building history (1/20) |
| Iron condor | 26,500 CE | 12.08 / -0.66 | building history (1/20) | 12.31 / -0.87 | building history (1/20) | -0.22 | building history (1/20) |
| 2:1 ratio calendar | 24,500 PE | 14.24 / +1.49 | building history (1/20) | 14.19 / +1.02 | building history (1/20) | +0.05 inverted | building history (1/20) |
| 2:1 ratio calendar | 26,500 CE | 12.08 / -0.66 | building history (1/20) | 12.31 / -0.87 | building history (1/20) | -0.22 | building history (1/20) |

IV in percent, differences in points. Positive gap flags inversion. Side ranks compare IV minus ATM. The back quote must independently meet the liquidity screen.

## Short-strike touch comparison

| Structure | Short | 2 x abs(delta) | Past touches | Gap (pp) | Proxy |
|---|---|---|---|---|---|
| Iron condor | 24,500 PE | 17.0% | 13.3% | +3.7 | Expiry proxy higher |
| Iron condor | 26,500 CE | 30.1% | 15.4% | +14.7 | Expiry proxy higher |
| 2:1 ratio calendar | 24,500 PE | 17.0% | 13.3% | +3.7 | Expiry proxy higher |
| 2:1 ratio calendar | 26,500 CE | 30.1% | 15.4% | +14.7 | Expiry proxy higher |

Twice absolute spot delta capped at 100% is an expiry heuristic. Past touches use the planned holding window. The horizons differ. This gap describes two touch measures and is excluded from strike ranking.

## Position gamma and theta

| Structure | Short | As of | Gamma | Theta/day | Gamma/theta |
|---|---|---|---|---|---|
| Iron condor | 24,500 PE | Entry 22 Dec | -0.00303222 | +45.79 | -6.6222e-05 |
| Iron condor | 24,500 PE | Exit 06 Jan | -0.00189466 | +27.93 | -6.7825e-05 |
| Iron condor | 24,500 PE | Expiry 12 Jan | +0 | +0.00 | unavailable |
| Iron condor | 26,500 CE | Entry 22 Dec | -0.0103091 | +127.56 | -8.0816e-05 |
| Iron condor | 26,500 CE | Exit 06 Jan | -0.00734727 | +82.53 | -8.9029e-05 |
| Iron condor | 26,500 CE | Expiry 12 Jan | +0 | +0.00 | unavailable |
| Iron condor | Net | Entry 22 Dec | -0.0133413 | +173.35 | -7.6961e-05 |
| Iron condor | Net | Exit 06 Jan | -0.00924193 | +110.46 | -8.3667e-05 |
| Iron condor | Net | Expiry 12 Jan | +0 | +0.00 | unavailable |
| 2:1 ratio calendar | 24,500 PE | Entry 22 Dec | -0.0106534 | +190.95 | -5.579e-05 |
| 2:1 ratio calendar | 24,500 PE | Exit 06 Jan | +0.00274985 | -64.38 | -4.2711e-05 |
| 2:1 ratio calendar | 24,500 PE | Expiry 12 Jan | +0.00412741 | -63.65 | -6.4848e-05 |
| 2:1 ratio calendar | 26,500 CE | Entry 22 Dec | -0.0381588 | +475.25 | -8.0292e-05 |
| 2:1 ratio calendar | 26,500 CE | Exit 06 Jan | +0.0102479 | -187.67 | -5.4606e-05 |
| 2:1 ratio calendar | 26,500 CE | Expiry 12 Jan | +0.0156239 | -187.52 | -8.3317e-05 |
| 2:1 ratio calendar | Net | Entry 22 Dec | -0.0488121 | +666.21 | -7.3269e-05 |
| 2:1 ratio calendar | Net | Exit 06 Jan | +0.0129977 | -252.05 | -5.1568e-05 |
| 2:1 ratio calendar | Net | Expiry 12 Jan | +0.0197513 | -251.17 | -7.8637e-05 |

Side packages: puts 1, calls 2. 65 units per lot. INR per point squared and INR/day. Static spot, IV and implied carry. At front settlement, gamma is zero off strike and undefined at strike. Calendar longs remain live. A zero theta has no ratio.

## Net vega per vol point

| Structure | Short | Sold | Bought | Net INR |
|---|---|---|---|---|
| Iron condor | 24,500 PE | -675.22 | +522.46 | -152.77 |
| Iron condor | 26,500 CE | -1,990.81 | +1,545.32 | -445.49 |
| Iron condor | Net | -2,666.03 | +2,067.77 | -598.26 |
| 2:1 ratio calendar | 24,500 PE | -1,350.45 | +911.75 | -438.70 |
| 2:1 ratio calendar | 26,500 CE | -3,981.62 | +2,704.97 | -1,276.65 |
| 2:1 ratio calendar | Net | -5,332.07 | +3,616.72 | -1,715.35 |

Side packages: puts 1, calls 2. 65 units per lot. Full repricing for +1 point at both expiries. Condor sells one and buys one wing. Calendar sells two front lots and buys one back lot per side package.

## Iron condor / Black-76 scenario grid

| Spot | -3 vol pts | +0 vol pts | +3 vol pts | +6 vol pts |
|---|---|---|---|---|
| -2 SD (24,151) | -6,834.22 | -6,658.34 | -6,604.81 | -6,670.80 |
| -1 SD (24,857) | -2,207.58 | -2,999.33 | -3,783.43 | -4,527.40 |
| +0 SD (25,563) | -1,020.31 | -2,154.75 | -3,241.53 | -4,184.32 |
| +1 SD (26,268) | -4,493.23 | -4,976.08 | -5,405.16 | -5,824.27 |
| +2 SD (26,974) | -10,118.27 | -9,270.95 | -8,737.94 | -8,428.55 |

Current signed mark INR -2,154.75 per two-sided package. Instantaneous marks, no time decay or costs. 1 SD = original 15-day VIX half-width. Assume sticky strike and fixed forward basis. Back IV shock = front shock x sqrt(Tfront/Tback) = 0.871 times the shock for calendar longs.

## 2:1 ratio calendar / Black-76 scenario grid

| Spot | -3 vol pts | +0 vol pts | +3 vol pts | +6 vol pts |
|---|---|---|---|---|
| -2 SD (24,151) | -24,170.83 | -28,440.65 | -32,813.59 | -37,456.36 |
| -1 SD (24,857) | -4,099.46 | -7,758.93 | -12,315.75 | -17,798.22 |
| +0 SD (25,563) | +453.78 | -2,327.00 | -6,994.34 | -12,968.29 |
| +1 SD (26,268) | -7,563.43 | -12,534.51 | -17,952.72 | -23,950.25 |
| +2 SD (26,974) | -38,114.12 | -41,262.91 | -45,181.14 | -49,706.22 |

Current signed mark INR -2,327.00 per two-sided package. Instantaneous marks, no time decay or costs. 1 SD = original 15-day VIX half-width. Assume sticky strike and fixed forward basis. Back IV shock = front shock x sqrt(Tfront/Tback) = 0.871 times the shock for calendar longs.

## Market gamma exposure

| Net GEX (INR cr) | Zero-gamma flip | Spot vs flip | Regime |
|---|---|---|---|
| +36,008.87 | 25,484.93 | above | Pinning / mean-reverting |

Dealer assumption: long calls, short puts. Dealer inventory is unobserved. INR crore per 1% spot move. Valid IV covers 99.5% of OI for 22 Dec, 29 Dec, 05 Jan, 12 Jan, 19 Jan, 25 Jan (94.3% of all outstanding OI). Nearest sign change within +/-12%, holding IV and OI fixed. Missing flip means no verified crossing.

## GEX by strike

| Strike | INR cr | Strike | INR cr | Strike | INR cr | Strike | INR cr |
|---|---|---|---|---|---|---|---|
| 12,000 | -0.005 | 22,450 | -0.041 | 24,700 | -333.575 | 26,950 | +28.593 |
| 14,000 | -0.002 | 22,500 | -3.493 | 24,750 | -96.921 | 27,000 | +638.743 |
| 15,000 | -0.043 | 22,550 | -0.030 | 24,800 | -571.747 | 27,050 | +30.055 |
| 16,000 | -0.048 | 22,600 | +0.053 | 24,850 | -169.333 | 27,100 | +91.532 |
| 17,000 | -0.111 | 22,650 | -0.155 | 24,900 | -578.226 | 27,150 | +9.675 |
| 18,000 | -0.441 | 22,700 | -0.050 | 24,950 | -242.764 | 27,200 | +140.387 |
| 19,000 | +1.012 | 22,750 | -0.148 | 25,000 | -2,497.799 | 27,250 | +14.198 |
| 19,500 | -0.162 | 22,800 | +0.897 | 25,050 | -368.017 | 27,300 | +81.156 |
| 20,000 | +1.454 | 22,850 | -1.341 | 25,100 | -1,274.076 | 27,350 | +7.709 |
| 20,400 | -0.002 | 22,900 | -1.152 | 25,150 | -842.687 | 27,400 | +59.790 |
| 20,500 | -0.262 | 22,950 | -0.334 | 25,200 | -3,282.234 | 27,450 | +4.389 |
| 20,700 | +0.000 | 23,000 | -29.251 | 25,250 | -1,774.219 | 27,500 | +261.483 |
| 20,750 | +0.000 | 23,050 | -0.167 | 25,300 | -4,693.044 | 27,550 | +3.735 |
| 20,800 | +0.000 | 23,100 | -0.788 | 25,350 | -3,071.128 | 27,600 | +30.625 |
| 20,850 | +0.000 | 23,150 | -0.382 | 25,400 | -6,530.474 | 27,650 | +1.915 |
| 20,900 | +0.000 | 23,200 | -0.907 | 25,450 | -5,384.264 | 27,700 | +23.977 |
| 20,950 | -0.016 | 23,250 | -0.310 | 25,500 | -9,182.452 | 27,750 | +1.345 |
| 21,000 | -4.103 | 23,300 | -1.543 | 25,550 | -1,109.316 | 27,800 | +18.469 |
| 21,100 | +0.001 | 23,350 | -0.129 | 25,600 | +10,152.122 | 27,850 | +1.091 |
| 21,150 | +0.000 | 23,400 | -2.438 | 25,650 | +8,432.987 | 27,900 | +9.387 |
| 21,200 | -0.024 | 23,450 | -0.064 | 25,700 | +10,837.781 | 27,950 | +0.608 |
| 21,250 | +0.005 | 23,500 | -42.927 | 25,750 | +5,929.311 | 28,000 | +98.614 |
| 21,300 | -0.005 | 23,550 | -0.290 | 25,800 | +10,152.342 | 28,050 | +0.473 |
| 21,350 | +0.012 | 23,600 | -7.838 | 25,850 | +4,770.158 | 28,100 | +3.386 |
| 21,400 | +0.013 | 23,650 | -0.870 | 25,900 | +5,761.061 | 28,150 | +1.143 |
| 21,450 | +0.013 | 23,700 | -3.641 | 25,950 | +2,303.840 | 28,200 | +3.641 |
| 21,500 | -0.755 | 23,750 | -1.688 | 26,000 | +7,080.658 | 28,250 | +0.197 |
| 21,550 | +0.015 | 23,800 | -14.523 | 26,050 | +1,415.766 | 28,300 | +1.278 |
| 21,600 | +0.014 | 23,850 | -1.285 | 26,100 | +2,306.937 | 28,350 | +0.352 |
| 21,650 | +0.014 | 23,900 | -14.226 | 26,150 | +675.819 | 28,400 | +1.467 |
| 21,700 | +0.018 | 23,950 | -1.733 | 26,200 | +1,827.108 | 28,450 | +0.079 |
| 21,750 | +0.013 | 24,000 | -207.815 | 26,250 | +594.397 | 28,500 | +13.146 |
| 21,800 | -0.086 | 24,050 | -1.493 | 26,300 | +1,108.905 | 28,550 | +0.094 |
| 21,850 | -0.011 | 24,100 | -22.428 | 26,350 | +358.743 | 28,600 | +0.542 |
| 21,900 | -0.047 | 24,150 | -4.107 | 26,400 | +650.364 | 28,650 | +0.245 |
| 21,950 | -0.018 | 24,200 | -64.272 | 26,450 | +180.980 | 28,700 | +2.043 |
| 22,000 | -4.751 | 24,250 | -9.024 | 26,500 | +1,604.098 | 29,000 | +4.967 |
| 22,050 | -0.034 | 24,300 | -92.647 | 26,550 | +147.979 | 30,000 | -7.495 |
| 22,100 | -0.117 | 24,350 | -23.907 | 26,600 | +500.021 | 31,000 | +0.361 |
| 22,150 | -0.026 | 24,400 | -89.387 | 26,650 | +149.117 | 31,500 | +0.328 |
| 22,200 | -0.592 | 24,450 | -29.211 | 26,700 | +452.004 | 33,000 | +0.149 |
| 22,250 | -0.029 | 24,500 | -548.306 | 26,750 | +74.630 | 34,500 | +0.088 |
| 22,300 | +0.071 | 24,550 | -45.339 | 26,800 | +351.394 |  |  |
| 22,350 | +0.053 | 24,600 | -226.563 | 26,850 | +35.421 |  |  |
| 22,400 | -0.183 | 24,650 | -62.133 | 26,900 | +139.830 |  |  |

Read down each pair. Sum of valid signed exposures across the stated expiries.

## EMA Band + HalfTrend stock scan


21 Dec 2026 | Scanned 247 of 249 symbols in the supplied watchlist. WATCH means price is in the EMA band. A means the pullback and HalfTrend turn qualified. Stop is the HalfTrend line. Risk % is the signed distance from close to stop. A and WATCH lists are ranked within grade by flexible RSI score; monthly 35%, weekly 40%, daily pullback 25%. Weekly and monthly RSI use the strictly previous calendar period. Reversal lists keep their original depth ranking.

## EMA scan | BUY

| Stock | Grade | RSI score /100 | Close | Stop | Risk % | Setup RSI | Daily RSI | Weekly RSI | Monthly RSI |
|---|---|---|---|---|---|---|---|---|---|
| JINDALSTEL | WATCH | 64.23 | 1,092.30 | 1,116.20 | -2.19 | 43.75 | 43.75 | 48.50 | 56.66 |
| AUBANK | WATCH | 62.23 | 953.90 | 961.90 | -0.84 | 46.19 | 46.19 | 45.83 | 58.24 |
| SHRIRAMFIN | WATCH | 61.29 | 883.90 | 891.30 | -0.84 | 39.95 | 39.95 | 41.55 | 56.37 |
| NAM-INDIA | WATCH | 61.26 | 1,002.00 | 1,009.40 | -0.74 | 46.53 | 46.53 | 45.19 | 57.41 |
| BAJAJ-AUTO | WATCH | 60.76 | 10,380.00 | 10,458.00 | -0.75 | 47.52 | 47.52 | 47.51 | 56.85 |
| ADANIPOWER | WATCH | 60.46 | 186.83 | 191.75 | -2.63 | 36.65 | 36.65 | 44.77 | 62.13 |
| CGPOWER | WATCH | 58.40 | 803.30 | 808.10 | -0.60 | 48.56 | 48.56 | 45.53 | 56.13 |
| OFSS | WATCH | 58.26 | 9,525.00 | 9,473.00 | 0.55 | 46.52 | 46.52 | 41.53 | 52.99 |
| HINDALCO | WATCH | 57.24 | 920.00 | 916.85 | 0.34 | 49.88 | 49.88 | 46.64 | 56.23 |
| ADANIENSOL | WATCH | 56.74 | 1,269.70 | 1,343.20 | -5.79 | 35.17 | 35.17 | 46.12 | 55.21 |
| LLOYDSME | WATCH | 53.39 | 1,530.50 | 1,574.60 | -2.88 | 35.28 | 35.28 | 39.06 | 53.32 |

11 matches among 247 scanned stocks.

## EMA scan | BUY - OVERSOLD

| Stock | Close | Stop | Risk % | Daily RSI | Weekly RSI | Monthly RSI | % below EMA400 |
|---|---|---|---|---|---|---|---|
| BAJAJHFL | 79.01 | 78.01 | 1.27 | 48.21 | 42.57 | 26.95 | 18.08 |
| JUBLFOOD | 430.00 | 422.55 | 1.73 | 54.42 | 45.61 | 40.58 | 14.65 |

2 matches among 247 scanned stocks.

## EMA scan | SELL

| Stock | Grade | RSI score /100 | Close | Stop | Risk % | Setup RSI | Daily RSI | Weekly RSI | Monthly RSI |
|---|---|---|---|---|---|---|---|---|---|
| LTM | A | 65.40 | 4,187.00 | 4,257.10 | 1.67 | 58.27 | 43.23 | 46.19 | 46.06 |
| SYNGENE | A | 62.86 | 428.65 | 444.25 | 3.64 | 56.18 | 46.22 | 55.76 | 42.38 |
| WIPRO | A | 59.60 | 189.60 | 190.17 | 0.30 | 50.74 | 46.18 | 48.92 | 44.30 |
| BAJAJFINSV | A | 58.89 | 1,835.00 | 1,873.60 | 2.10 | 53.13 | 48.82 | 51.59 | 51.83 |
| APOLLOTYRE | A | 57.36 | 432.75 | 450.35 | 4.07 | 51.90 | 51.90 | 54.55 | 48.40 |
| ASIANPAINT | A | 56.74 | 2,550.00 | 2,563.80 | 0.54 | 50.40 | 49.24 | 50.51 | 49.42 |
| ABBOTINDIA | A | 54.09 | 26,760.00 | 27,150.00 | 1.46 | 49.46 | 46.97 | 52.81 | 51.05 |
| TCS | A | 50.30 | 2,513.70 | 2,540.00 | 1.05 | 45.62 | 47.47 | 55.76 | 44.79 |
| HINDUNILVR | WATCH | 59.91 | 2,175.30 | 2,205.90 | 1.41 | 58.99 | 58.99 | 59.41 | 46.65 |
| SRF | WATCH | 59.90 | 2,641.80 | 2,665.00 | 0.88 | 55.92 | 55.92 | 56.51 | 49.98 |
| ITC | WATCH | 59.71 | 301.00 | 304.10 | 1.03 | 54.37 | 54.37 | 60.75 | 43.44 |
| FACT | WATCH | 59.53 | 814.70 | 785.30 | -3.61 | 61.09 | 61.09 | 53.75 | 50.28 |
| TRENT | WATCH | 58.06 | 3,235.00 | 3,205.50 | -0.91 | 52.23 | 52.23 | 55.38 | 46.65 |

13 matches among 247 scanned stocks.

## EMA scan | SELL - EXTENDED


0 matches among 247 scanned stocks.