# NIFTY closing report | 23 Dec 2026

## Market-based trade plan

| Reading | At the close |
|---|---|
| Final decision | Wait |
| Market reason | Front IV 11.94% does not clear HV20 13.80%. |
| Original watchlist preference | Iron condor |
| Outlook | Mildly bearish |
| Side quantities if entering | 1 put / 2 call packages, 65 units per lot. |
| Short-strike range floors | Put <= 24,622; call >= 26,322. 521 matched windows. |

EOD selection. Estimated round-trip allowance INR 50 per individual option lot. Range floors combine adjusted VIX with the 80% historical excursion quantile, matching VIX within 20%. Past touch frequencies use overlapping completed windows, not a P&L or win-rate estimate. Risk amounts are descriptive. Confirm prices and liquidity at entry.

## 15-day decision

| Reading | At the close |
|---|---|
| Watchlist preference | Iron condor |
| Reason | Prefer the protected wings because ADX 28.5 exceeds the range filter, PCR 0.73 is outside the balanced range, the smaller near/far IV gap is below one vol point. |
| Entry / target / planned exit | 24 Dec 2026 / 08 Jan 2027 / 08 Jan 2027 |
| Date assumptions | Entry, exit and session counts are weekday estimates. Confirm market closures before trading. Expiries come from listed contracts. |
| Short / following expiry | 12 Jan 2027 / 19 Jan 2027 |
| 15-day NIFTY range | 24,850 to 26,202 (±676) |
| Closing technicals | NIFTY 25,526.00 (-0.14%) · Mixed / changing · RSI 52.0 · ADX 28.5 |
| India VIX | 13.07 · percentile 37 · five-session change -8.3% |
| Institutional positioning | Mixed · FII cash +14 and DII cash +160 crore · FII index futures long share 25.6% |

VIX band = closing NIFTY × annualised VIX / 100 × √(15/365), on either side of spot. The index can cross this band during the holding period.

## 15-day support, resistance and OI build-up

| Expiry | OI PCR | Put support | Call resistance | Put OI added | Call OI added |
|---|---|---|---|---|---|
| 12 Jan | 0.73 | 24,000 (2.17L), 24,500 (2.10L), 25,000 (1.83L) | 26,500 (3.20L), 27,000 (2.64L), 26,000 (2.56L) | 24,500 (0.71L), 25,500 (0.43L), 24,000 (0.39L) | 26,500 (2.10L), 26,800 (0.85L), 26,200 (0.74L) |
| 19 Jan | 0.68 | 24,500 (0.41L), 25,500 (0.32L), 24,000 (0.26L) | 26,500 (0.57L), 27,000 (0.46L), 26,000 (0.24L) | 24,500 (0.10L), 25,000 (0.05L), 24,000 (0.05L) | 27,000 (0.11L), 26,500 (0.09L), 25,800 (0.07L) |

Figures in parentheses are underlying units in lakh. PCR uses total put OI divided by total call OI for the listed expiry.

## Iron condor

| Short leg | Long leg | Short distance | Short OI (change) | Volume short / long | Past short touches |
|---|---|---|---|---|---|
| Sell 1 × 24,500 PE · 12 Jan | Buy 1 × 24,300 PE · 12 Jan | 4.0% | 210,145 (+71,305) | 5,828 / 272 | 14% (738 windows) |
| Sell 1 × 26,500 CE · 12 Jan | Buy 1 × 26,700 CE · 12 Jan | 3.8% | 320,255 (+210,145) | 8,814 / 2,109 | 15% (738 windows) |

Touch rates use overlapping historical windows matched to the estimated weekday count through the planned exit.

## Two-sided 2:1 ratio calendar

| Short leg | Long leg | Short distance | Short OI (change) | Volume short / long | Past short touches | Near / far IV (gap) |
|---|---|---|---|---|---|---|
| Sell 2 × 24,500 PE · 12 Jan | Buy 1 × 24,500 PE · 19 Jan | 4.0% | 210,145 (+71,305) | 5,828 / 524 | 14% (738 windows) | 13.57% / 13.95% (-0.39 pts) |
| Sell 2 × 26,500 CE · 12 Jan | Buy 1 × 26,500 CE · 19 Jan | 3.8% | 320,255 (+210,145) | 8,814 / 893 | 15% (738 windows) | 11.24% / 11.65% (-0.40 pts) |

Touch rates use overlapping historical windows matched to the estimated weekday count through the planned exit. Selling two near lots and buying one far lot on each side leaves uncapped upside exposure.

## Final plan | planned-exit stress


Unavailable: no complete final plan or valid repricing inputs.

## Volatility overlay

| Decision | Advisory only | Why |
|---|---|---|
| Range width | Keep 1.000x / put 24,850 / call 26,202 | Front IV 11.94% vs blended RV 11.83% (HV20 and matched forward RV). |
| Structure lean | Wait (DISAGREES with preference: Iron condor) | Front IV minus HV20 is -1.86 points, below the premium requirement. |
| Put/call tilt | Heavier call-side selling in both | Mildly bearish. Extra calls: skew does not support, market gamma supports. Wait takes priority. |

EOD heuristics only. Band edges are reference levels before liquidity checks. The final plan reports the intended side quantities and qualifying legs.

## Implied vs realised volatility

| Expiry | ATM IV | Measure | RV | IV - RV | IV/RV | Spread rank (1y) |
|---|---|---|---|---|---|---|
| Front 12 Jan | 11.94% | HV10 | 8.55% | +3.39 | 1.396x | building history (2/20) |
| Front 12 Jan | 11.94% | HV20 | 13.80% | -1.86 | 0.865x | building history (2/20) |
| Front 12 Jan | 11.94% | Parkinson 20 | 10.62% | +1.32 | 1.125x | building history (2/20) |
| Back 19 Jan | 12.31% | HV10 | 8.55% | +3.76 | 1.439x | building history (2/20) |
| Back 19 Jan | 12.31% | HV20 | 13.80% | -1.49 | 0.892x | building history (2/20) |
| Back 19 Jan | 12.31% | Parkinson 20 | 10.62% | +1.69 | 1.160x | building history (2/20) |

Annualised. Positive spreads mean IV exceeds trailing realised volatility. Parkinson uses daily high/low ranges. Ranks compare available observations for the same expiry role.

## VIX spike risk and forward volatility

| Historical measure | Reading |
|---|---|
| Median next 15-day RV / starting VIX | 0.754x |
| VIX up at least 20% within 15 days | 22.8% |
| VIX up at least 30% within 15 days | 8.8% |
| VIX vol-of-vol (20 sessions, annualised) | 41.96% |
| VIX 1-day / 5-day z-score | -0.85 / -0.96 |

114 overlapping completed windows within 15 percentile points of today's 36.5 rank. Spikes use the highest subsequent EOD close. Z-scores compare log changes with the preceding 60 like-horizon changes.

## 25-delta skew and curvature

| Expiry | ATM % | Put % | Call % | Risk reversal | RR rank | Butterfly | BF rank |
|---|---|---|---|---|---|---|---|
| Front 12 Jan | 11.94 | 12.52 | 11.39 | -1.14 | building history (2/20) | +0.02 | building history (2/20) |
| Back 19 Jan | 12.31 | 13.12 | 11.88 | -1.25 | building history (2/20) | +0.19 | building history (2/20) |

RR = call IV minus put IV. Negative means richer puts. Butterfly = average wing IV minus ATM IV. Interpolate between liquid OTM quotes in absolute forward delta. Spreads in vol points.

## Short-strike skew and term structure

| Structure | Short | Front IV / vs ATM | Rank | Back IV / vs ATM | Rank | Front - back | Gap rank |
|---|---|---|---|---|---|---|---|
| Iron condor | 24,500 PE | 13.57 / +1.63 | building history (2/20) | 13.95 / +1.64 | building history (2/20) | -0.39 | building history (2/20) |
| Iron condor | 26,500 CE | 11.24 / -0.70 | building history (2/20) | 11.65 / -0.66 | building history (2/20) | -0.40 | building history (2/20) |
| 2:1 ratio calendar | 24,500 PE | 13.57 / +1.63 | building history (2/20) | 13.95 / +1.64 | building history (2/20) | -0.39 | building history (2/20) |
| 2:1 ratio calendar | 26,500 CE | 11.24 / -0.70 | building history (2/20) | 11.65 / -0.66 | building history (2/20) | -0.40 | building history (2/20) |

IV in percent, differences in points. Positive gap flags inversion. Side ranks compare IV minus ATM. The back quote must independently meet the liquidity screen.

## Short-strike touch comparison

| Structure | Short | 2 x abs(delta) | Past touches | Gap (pp) | Proxy |
|---|---|---|---|---|---|
| Iron condor | 24,500 PE | 16.0% | 14.5% | +1.5 | Expiry proxy higher |
| Iron condor | 26,500 CE | 19.6% | 14.6% | +5.0 | Expiry proxy higher |
| 2:1 ratio calendar | 24,500 PE | 16.0% | 14.5% | +1.5 | Expiry proxy higher |
| 2:1 ratio calendar | 26,500 CE | 19.6% | 14.6% | +5.0 | Expiry proxy higher |

Twice absolute spot delta capped at 100% is an expiry heuristic. Past touches use the planned holding window. The horizons differ. This gap describes two touch measures and is excluded from strike ranking.

## Position gamma and theta

| Structure | Short | As of | Gamma | Theta/day | Gamma/theta |
|---|---|---|---|---|---|
| Iron condor | 24,500 PE | Entry 24 Dec | -0.00336989 | +43.28 | -7.7861e-05 |
| Iron condor | 24,500 PE | Exit 08 Jan | -0.000714817 | +7.17 | -9.9678e-05 |
| Iron condor | 24,500 PE | Expiry 12 Jan | +0 | +0.00 | unavailable |
| Iron condor | 26,500 CE | Entry 24 Dec | -0.0106456 | +109.36 | -9.7341e-05 |
| Iron condor | 26,500 CE | Exit 08 Jan | -0.00111999 | +7.24 | -0.00015473 |
| Iron condor | 26,500 CE | Expiry 12 Jan | +0 | +0.00 | unavailable |
| Iron condor | Net | Entry 24 Dec | -0.0140155 | +152.64 | -9.1818e-05 |
| Iron condor | Net | Exit 08 Jan | -0.00183481 | +14.41 | -0.00012733 |
| Iron condor | Net | Expiry 12 Jan | +0 | +0.00 | unavailable |
| 2:1 ratio calendar | 24,500 PE | Entry 24 Dec | -0.0107168 | +159.78 | -6.7072e-05 |
| 2:1 ratio calendar | 24,500 PE | Exit 08 Jan | +0.00666634 | -122.64 | -5.4358e-05 |
| 2:1 ratio calendar | 24,500 PE | Expiry 12 Jan | +0.00474219 | -71.16 | -6.6637e-05 |
| 2:1 ratio calendar | 26,500 CE | Entry 24 Dec | -0.0275085 | +271.84 | -0.00010119 |
| 2:1 ratio calendar | 26,500 CE | Exit 08 Jan | +0.0190876 | -233.28 | -8.1821e-05 |
| 2:1 ratio calendar | 26,500 CE | Expiry 12 Jan | +0.0102444 | -106.01 | -9.6636e-05 |
| 2:1 ratio calendar | Net | Entry 24 Dec | -0.0382253 | +431.62 | -8.8563e-05 |
| 2:1 ratio calendar | Net | Exit 08 Jan | +0.0257539 | -355.92 | -7.2358e-05 |
| 2:1 ratio calendar | Net | Expiry 12 Jan | +0.0149866 | -177.17 | -8.4587e-05 |

Side packages: puts 1, calls 2. 65 units per lot. INR per point squared and INR/day. Static spot, IV and implied carry. At front settlement, gamma is zero off strike and undefined at strike. Calendar longs remain live. A zero theta has no ratio.

## Net vega per vol point

| Structure | Short | Sold | Bought | Net INR |
|---|---|---|---|---|
| Iron condor | 24,500 PE | -616.90 | +472.89 | -144.01 |
| Iron condor | 26,500 CE | -1,443.23 | +1,043.78 | -399.45 |
| Iron condor | Net | -2,060.13 | +1,516.66 | -543.47 |
| 2:1 ratio calendar | 24,500 PE | -1,233.80 | +898.17 | -335.63 |
| 2:1 ratio calendar | 26,500 CE | -2,886.46 | +2,227.27 | -659.19 |
| 2:1 ratio calendar | Net | -4,120.26 | +3,125.44 | -994.82 |

Side packages: puts 1, calls 2. 65 units per lot. Full repricing for +1 point at both expiries. Condor sells one and buys one wing. Calendar sells two front lots and buys one back lot per side package.

## Iron condor / Black-76 scenario grid

| Spot | -3 vol pts | +0 vol pts | +3 vol pts | +6 vol pts |
|---|---|---|---|---|
| -2 SD (24,173) | -6,930.07 | -6,671.98 | -6,535.74 | -6,511.20 |
| -1 SD (24,850) | -2,024.79 | -2,724.63 | -3,393.69 | -4,051.81 |
| +0 SD (25,526) | -509.42 | -1,436.50 | -2,461.22 | -3,404.31 |
| +1 SD (26,202) | -3,145.88 | -3,876.87 | -4,450.03 | -4,961.73 |
| +2 SD (26,879) | -9,385.88 | -8,555.37 | -8,059.62 | -7,780.16 |

Current signed mark INR -1,436.50 per two-sided package. Instantaneous marks, no time decay or costs. 1 SD = original 15-day VIX half-width. Assume sticky strike and fixed forward basis. Back IV shock = front shock x sqrt(Tfront/Tback) = 0.861 times the shock for calendar longs.

## 2:1 ratio calendar / Black-76 scenario grid

| Spot | -3 vol pts | +0 vol pts | +3 vol pts | +6 vol pts |
|---|---|---|---|---|
| -2 SD (24,173) | -22,854.58 | -26,810.52 | -30,866.50 | -35,077.10 |
| -1 SD (24,850) | -2,978.54 | -6,322.08 | -10,271.76 | -14,998.73 |
| +0 SD (25,526) | +1,149.18 | -289.25 | -3,759.29 | -8,730.51 |
| +1 SD (26,202) | -2,872.78 | -7,097.23 | -11,859.78 | -17,251.03 |
| +2 SD (26,879) | -28,731.22 | -32,036.02 | -35,958.37 | -40,348.19 |

Current signed mark INR -289.25 per two-sided package. Instantaneous marks, no time decay or costs. 1 SD = original 15-day VIX half-width. Assume sticky strike and fixed forward basis. Back IV shock = front shock x sqrt(Tfront/Tback) = 0.861 times the shock for calendar longs.

## Market gamma exposure

| Net GEX (INR cr) | Zero-gamma flip | Spot vs flip | Regime |
|---|---|---|---|
| +7,386.96 | 25,464.08 | above | Pinning / mean-reverting |

Dealer assumption: long calls, short puts. Dealer inventory is unobserved. INR crore per 1% spot move. Valid IV covers 98.9% of OI for 29 Dec, 05 Jan, 12 Jan, 19 Jan, 25 Jan (90.5% of all outstanding OI). Nearest sign change within +/-12%, holding IV and OI fixed. Missing flip means no verified crossing.

## GEX by strike

| Strike | INR cr | Strike | INR cr | Strike | INR cr | Strike | INR cr |
|---|---|---|---|---|---|---|---|
| 12,000 | -0.005 | 21,900 | -0.008 | 24,300 | -141.530 | 26,700 | +205.749 |
| 13,000 | -0.002 | 21,950 | +0.011 | 24,350 | -20.033 | 26,750 | +21.281 |
| 14,000 | -0.001 | 22,000 | -2.956 | 24,400 | -172.670 | 26,800 | +209.900 |
| 15,000 | -0.039 | 22,050 | -0.001 | 24,450 | -36.615 | 26,850 | +17.216 |
| 16,000 | -0.040 | 22,100 | -0.088 | 24,500 | -628.077 | 26,900 | +79.346 |
| 16,500 | -0.003 | 22,150 | +0.003 | 24,550 | -53.208 | 26,950 | +9.783 |
| 17,000 | -0.089 | 22,200 | -0.426 | 24,600 | -257.012 | 27,000 | +451.580 |
| 18,000 | -0.128 | 22,250 | +0.008 | 24,650 | -90.198 | 27,050 | +17.498 |
| 19,000 | +1.250 | 22,300 | +0.269 | 24,700 | -430.557 | 27,100 | +68.385 |
| 19,500 | -0.095 | 22,350 | +0.193 | 24,750 | -152.276 | 27,150 | +5.195 |
| 20,000 | -1.210 | 22,400 | -0.010 | 24,800 | -904.072 | 27,200 | +94.717 |
| 20,050 | -0.004 | 22,450 | -0.019 | 24,850 | -329.617 | 27,250 | +12.859 |
| 20,100 | -0.007 | 22,500 | -11.745 | 24,900 | -797.238 | 27,300 | +44.648 |
| 20,150 | -0.006 | 22,550 | +0.072 | 24,950 | -363.102 | 27,350 | +3.293 |
| 20,200 | -0.008 | 22,600 | +1.241 | 25,000 | -2,590.107 | 27,400 | +34.158 |
| 20,250 | -0.002 | 22,650 | +0.441 | 25,050 | -509.528 | 27,450 | +1.095 |
| 20,300 | -0.008 | 22,700 | +1.119 | 25,100 | -1,588.720 | 27,500 | +137.922 |
| 20,350 | -0.003 | 22,750 | +0.441 | 25,150 | -496.796 | 27,550 | +1.433 |
| 20,400 | -0.003 | 22,800 | +0.122 | 25,200 | -2,534.839 | 27,600 | +14.555 |
| 20,450 | -0.002 | 22,850 | +0.254 | 25,250 | -1,076.808 | 27,650 | +0.835 |
| 20,500 | -0.252 | 22,900 | +0.299 | 25,300 | -2,933.805 | 27,700 | +12.404 |
| 20,550 | -0.003 | 22,950 | +0.038 | 25,350 | -1,445.987 | 27,750 | +0.728 |
| 20,600 | -0.016 | 23,000 | -23.404 | 25,400 | -1,996.734 | 27,800 | +8.844 |
| 20,650 | -0.005 | 23,050 | +0.130 | 25,450 | -448.481 | 27,850 | +0.395 |
| 20,700 | -0.018 | 23,100 | -0.104 | 25,500 | +567.565 | 27,900 | +6.276 |
| 20,750 | -0.002 | 23,150 | -0.067 | 25,550 | +1,416.261 | 27,950 | +0.096 |
| 20,800 | -0.024 | 23,200 | -2.200 | 25,600 | +2,783.961 | 28,000 | +48.992 |
| 20,850 | -0.005 | 23,250 | +0.246 | 25,650 | +1,358.889 | 28,050 | +0.148 |
| 20,900 | -0.009 | 23,300 | +0.086 | 25,700 | +4,300.094 | 28,100 | +0.641 |
| 20,950 | -0.030 | 23,350 | +0.185 | 25,750 | +1,342.646 | 28,150 | +0.946 |
| 21,000 | -7.086 | 23,400 | -3.274 | 25,800 | +2,470.168 | 28,200 | +0.676 |
| 21,050 | -0.009 | 23,450 | +0.281 | 25,850 | +963.861 | 28,250 | +0.062 |
| 21,100 | -0.066 | 23,500 | -48.673 | 25,900 | +2,271.526 | 28,300 | +0.501 |
| 21,150 | -0.005 | 23,550 | -0.498 | 25,950 | +577.739 | 28,350 | +0.216 |
| 21,200 | -0.040 | 23,600 | -7.395 | 26,000 | +3,747.360 | 28,400 | +0.163 |
| 21,250 | +0.016 | 23,650 | -1.129 | 26,050 | +437.990 | 28,450 | +0.017 |
| 21,300 | +0.037 | 23,700 | -12.868 | 26,100 | +1,001.815 | 28,500 | +7.407 |
| 21,350 | +0.053 | 23,750 | -1.541 | 26,150 | +231.834 | 28,550 | +0.022 |
| 21,400 | +0.040 | 23,800 | -33.633 | 26,200 | +845.767 | 28,600 | +0.080 |
| 21,450 | +0.056 | 23,850 | -2.761 | 26,250 | +129.725 | 28,650 | +0.048 |
| 21,500 | -1.235 | 23,900 | -31.695 | 26,300 | +526.028 | 28,700 | +0.762 |
| 21,550 | +0.056 | 23,950 | -8.539 | 26,350 | +130.506 | 29,000 | +3.733 |
| 21,600 | -0.007 | 24,000 | -332.718 | 26,400 | +335.246 | 30,000 | +0.129 |
| 21,650 | +0.054 | 24,050 | -8.871 | 26,450 | +77.209 | 31,000 | +0.308 |
| 21,700 | +0.007 | 24,100 | -36.841 | 26,500 | +784.108 | 31,500 | +0.254 |
| 21,750 | +0.053 | 24,150 | -12.037 | 26,550 | +30.946 | 33,000 | +0.113 |
| 21,800 | +0.028 | 24,200 | -119.785 | 26,600 | +234.986 | 34,500 | +0.068 |
| 21,850 | +0.049 | 24,250 | -27.389 | 26,650 | +27.269 |  |  |

Read down each pair. Sum of valid signed exposures across the stated expiries.

## EMA Band + HalfTrend stock scan


23 Dec 2026 | Scanned 247 of 249 symbols in the supplied watchlist. WATCH means price is in the EMA band. A means the pullback and HalfTrend turn qualified. Stop is the HalfTrend line. Risk % is the signed distance from close to stop. A and WATCH lists are ranked within grade by flexible RSI score; monthly 35%, weekly 40%, daily pullback 25%. Weekly and monthly RSI use the strictly previous calendar period. Reversal lists keep their original depth ranking.

## EMA scan | BUY

| Stock | Grade | RSI score /100 | Close | Stop | Risk % | Setup RSI | Daily RSI | Weekly RSI | Monthly RSI |
|---|---|---|---|---|---|---|---|---|---|
| HEROMOTOCO | WATCH | 66.05 | 5,250.00 | 5,309.00 | -1.12 | 43.86 | 43.86 | 50.18 | 59.95 |
| UNITDSPR | WATCH | 65.60 | 1,390.70 | 1,411.30 | -1.48 | 40.76 | 40.76 | 52.67 | 55.80 |
| ADANIPOWER | WATCH | 64.65 | 189.26 | 190.07 | -0.43 | 41.54 | 41.54 | 44.77 | 62.13 |
| JINDALSTEL | WATCH | 64.23 | 1,094.00 | 1,108.80 | -1.35 | 44.51 | 44.51 | 48.50 | 56.66 |
| NAM-INDIA | WATCH | 63.17 | 983.05 | 1,009.40 | -2.68 | 43.59 | 43.59 | 45.19 | 57.41 |
| CGPOWER | WATCH | 62.86 | 790.00 | 808.10 | -2.29 | 43.88 | 43.88 | 45.53 | 56.13 |
| BAJAJ-AUTO | WATCH | 61.80 | 10,350.00 | 10,458.00 | -1.04 | 46.68 | 46.68 | 47.51 | 56.85 |
| AUBANK | WATCH | 61.39 | 953.70 | 953.70 | 0.00 | 46.86 | 46.86 | 45.83 | 58.24 |
| HINDALCO | WATCH | 58.39 | 917.75 | 916.85 | 0.10 | 48.96 | 48.96 | 46.64 | 56.23 |
| LLOYDSME | WATCH | 56.11 | 1,590.10 | 1,565.00 | 1.58 | 47.54 | 47.54 | 39.06 | 53.32 |
| OFSS | WATCH | 51.54 | 9,706.50 | 9,473.00 | 2.41 | 51.89 | 51.89 | 41.53 | 52.99 |

11 matches among 247 scanned stocks.

## EMA scan | BUY - OVERSOLD

| Stock | Close | Stop | Risk % | Daily RSI | Weekly RSI | Monthly RSI | % below EMA400 |
|---|---|---|---|---|---|---|---|
| BAJAJHFL | 77.20 | 78.01 | -1.05 | 39.51 | 42.57 | 26.95 | 19.80 |
| JUBLFOOD | 417.45 | 422.55 | -1.22 | 46.51 | 45.61 | 40.58 | 17.00 |

2 matches among 247 scanned stocks.

## EMA scan | SELL

| Stock | Grade | RSI score /100 | Close | Stop | Risk % | Setup RSI | Daily RSI | Weekly RSI | Monthly RSI |
|---|---|---|---|---|---|---|---|---|---|
| HDFCLIFE | A | 61.50 | 587.30 | 592.50 | 0.89 | 55.50 | 50.83 | 56.00 | 45.99 |
| SRF | A | 59.90 | 2,488.90 | 2,641.80 | 6.14 | 55.92 | 39.05 | 56.51 | 49.98 |
| BAJAJFINSV | A | 58.89 | 1,825.90 | 1,836.70 | 0.59 | 53.13 | 47.58 | 51.59 | 51.83 |
| HINDUNILVR | A | 58.77 | 2,189.00 | 2,184.90 | -0.19 | 54.09 | 59.84 | 59.41 | 46.65 |
| APOLLOTYRE | A | 57.36 | 439.60 | 441.05 | 0.33 | 51.90 | 55.71 | 54.55 | 48.40 |
| ASIANPAINT | A | 56.74 | 2,515.00 | 2,548.70 | 1.34 | 50.40 | 45.54 | 50.51 | 49.42 |
| TCS | A | 50.30 | 2,500.00 | 2,540.00 | 1.60 | 45.62 | 46.34 | 55.76 | 44.79 |
| FACT | WATCH | 60.90 | 812.40 | 798.35 | -1.73 | 59.32 | 59.32 | 53.75 | 50.28 |
| ITC | WATCH | 60.50 | 303.90 | 304.10 | 0.07 | 57.58 | 57.58 | 60.75 | 43.44 |
| TRENT | WATCH | 54.38 | 3,203.50 | 3,205.50 | 0.06 | 49.29 | 49.29 | 55.38 | 46.65 |
| SJVN | WATCH | 52.63 | 67.63 | 53.86 | -20.36 | 76.97 | 76.97 | 35.33 | 34.35 |
| BALKRISIND | WATCH | 49.90 | 2,319.40 | 2,362.10 | 1.84 | 47.92 | 47.92 | 57.80 | 51.81 |

12 matches among 247 scanned stocks.

## EMA scan | SELL - EXTENDED


0 matches among 247 scanned stocks.