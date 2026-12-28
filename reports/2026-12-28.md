# NIFTY closing report | 28 Dec 2026

## Market-based trade plan

| Reading | At the close |
|---|---|
| Final decision | Wait |
| Market reason | Prefer the protected wings because ADX 25.6 exceeds the range filter, the required calendar legs lack qualifying quotes or matching lots. ADX 25.6 reaches condor trend limit 25. |
| Original watchlist preference | Iron condor |
| Outlook | Mildly bearish |
| Side quantities if entering | 1 put / 2 call packages, 65 units per lot. |
| Short-strike range floors | Put <= 24,480; call >= 26,159. 507 matched windows. |

EOD selection. Estimated round-trip allowance INR 50 per individual option lot. Range floors combine adjusted VIX with the 80% historical excursion quantile, matching VIX within 20%. Past touch frequencies use overlapping completed windows, not a P&L or win-rate estimate. Risk amounts are descriptive. Confirm prices and liquidity at entry.

## 15-day decision

| Reading | At the close |
|---|---|
| Watchlist preference | Iron condor |
| Reason | Prefer the protected wings because ADX 25.6 exceeds the range filter, the smaller near/far IV gap is below one vol point. |
| Entry / target / planned exit | 29 Dec 2026 / 13 Jan 2027 / 13 Jan 2027 |
| Date assumptions | Entry, exit and session counts are weekday estimates. Confirm market closures before trading. Expiries come from listed contracts. |
| Short / following expiry | 19 Jan 2027 / 25 Jan 2027 |
| 15-day NIFTY range | 24,724 to 26,057 (±667) |
| Closing technicals | NIFTY 25,390.65 (+0.44%) · Mixed / changing · RSI 48.9 · ADX 25.6 |
| India VIX | 12.95 · percentile 34 · five-session change -3.3% |
| Institutional positioning | Mixed · FII cash +1,298 and DII cash -442 crore · FII index futures long share 23.7% |

VIX band = closing NIFTY × annualised VIX / 100 × √(15/365), on either side of spot. The index can cross this band during the holding period.

## 15-day support, resistance and OI build-up

| Expiry | OI PCR | Put support | Call resistance | Put OI added | Call OI added |
|---|---|---|---|---|---|
| 19 Jan | 0.99 | 24,500 (1.42L), 25,000 (0.90L), 24,000 (0.79L) | 26,000 (0.97L), 26,500 (0.87L), 27,000 (0.46L) | 24,500 (0.60L), 25,000 (0.30L), 24,000 (0.22L) | 26,000 (0.15L), 26,500 (0.14L), 26,600 (0.13L) |
| 25 Jan | 1.06 | 25,000 (55.37L), 24,000 (26.14L), 24,500 (24.52L) | 25,500 (74.83L), 26,000 (55.45L), 27,000 (33.75L) | 25,300 (10.55L), 25,200 (6.58L), 25,250 (6.40L) | 25,500 (27.11L), 25,400 (11.91L), 25,550 (9.97L) |

Figures in parentheses are underlying units in lakh. PCR uses total put OI divided by total call OI for the listed expiry.

## Iron condor

| Short leg | Long leg | Short distance | Short OI (change) | Volume short / long | Past short touches |
|---|---|---|---|---|---|
| Sell 1 × 24,700 PE · 19 Jan | Buy 1 × 24,500 PE · 19 Jan | 2.7% | 19,110 (+8,255) | 495 / 2,842 | 29% (738 windows) |
| Sell 1 × 26,500 CE · 19 Jan | Buy 1 × 26,700 CE · 19 Jan | 4.4% | 87,230 (+14,235) | 2,848 / 263 | 10% (738 windows) |

Touch rates use overlapping historical windows matched to the estimated weekday count through the planned exit.

## Two-sided 2:1 ratio calendar

| Short leg | Long leg | Short distance | Short OI (change) | Volume short / long | Past short touches | Near / far IV (gap) |
|---|---|---|---|---|---|---|
| Sell 2 × 24,500 PE · 19 Jan | Buy 1 × 24,500 PE · 25 Jan | 3.5% | 142,480 (+59,605) | 2,842 / 44,992 | 20% (738 windows) | 13.85% / 13.79% (+0.06 pts) |
| Sell 2 × 26,500 CE · 19 Jan | Buy 1 × 26,500 CE · 25 Jan | 4.4% | 87,230 (+14,235) | 2,848 / 45,000 | 10% (738 windows) | 11.37% / 11.33% (+0.05 pts) |

Touch rates use overlapping historical windows matched to the estimated weekday count through the planned exit. Selling two near lots and buying one far lot on each side leaves uncapped upside exposure.

## Final plan | planned-exit stress


Unavailable: no complete final plan or valid repricing inputs.

## Volatility overlay

| Decision | Advisory only | Why |
|---|---|---|
| Range width | Tighten 0.885x / put 24,801 / call 25,980 | Front IV 12.28% vs blended RV 10.87% (HV20 and matched forward RV). |
| Structure lean | Iron condor (agrees with preference: Iron condor) | IV covers HV20, but the calendar lacks two qualifying gaps or positive GEX. |
| Put/call tilt | Heavier call-side selling in both | Mildly bearish. Extra calls: skew does not support, market gamma supports. |

EOD heuristics only. Band edges are reference levels before liquidity checks. The final plan reports the intended side quantities and qualifying legs.

## Implied vs realised volatility

| Expiry | ATM IV | Measure | RV | IV - RV | IV/RV | Spread rank (1y) |
|---|---|---|---|---|---|---|
| Front 19 Jan | 12.28% | HV10 | 7.90% | +4.39 | 1.556x | building history (3/20) |
| Front 19 Jan | 12.28% | HV20 | 12.11% | +0.17 | 1.014x | building history (3/20) |
| Front 19 Jan | 12.28% | Parkinson 20 | 10.50% | +1.79 | 1.170x | building history (3/20) |
| Back 25 Jan | 12.30% | HV10 | 7.90% | +4.41 | 1.558x | building history (3/20) |
| Back 25 Jan | 12.30% | HV20 | 12.11% | +0.19 | 1.016x | building history (3/20) |
| Back 25 Jan | 12.30% | Parkinson 20 | 10.50% | +1.81 | 1.172x | building history (3/20) |

Annualised. Positive spreads mean IV exceeds trailing realised volatility. Parkinson uses daily high/low ranges. Ranks compare available observations for the same expiry role.

## VIX spike risk and forward volatility

| Historical measure | Reading |
|---|---|
| Median next 15-day RV / starting VIX | 0.743x |
| VIX up at least 20% within 15 days | 22.6% |
| VIX up at least 30% within 15 days | 7.8% |
| VIX vol-of-vol (20 sessions, annualised) | 41.44% |
| VIX 1-day / 5-day z-score | +0.49 / -0.44 |

115 overlapping completed windows within 15 percentile points of today's 34.1 rank. Spikes use the highest subsequent EOD close. Z-scores compare log changes with the preceding 60 like-horizon changes.

## 25-delta skew and curvature

| Expiry | ATM % | Put % | Call % | Risk reversal | RR rank | Butterfly | BF rank |
|---|---|---|---|---|---|---|---|
| Front 19 Jan | 12.28 | 12.85 | 11.47 | -1.38 | building history (3/20) | -0.12 | building history (3/20) |
| Back 25 Jan | 12.30 | 12.96 | 11.36 | -1.60 | building history (3/20) | -0.14 | building history (3/20) |

RR = call IV minus put IV. Negative means richer puts. Butterfly = average wing IV minus ATM IV. Interpolate between liquid OTM quotes in absolute forward delta. Spreads in vol points.

## Short-strike skew and term structure

| Structure | Short | Front IV / vs ATM | Rank | Back IV / vs ATM | Rank | Front - back | Gap rank |
|---|---|---|---|---|---|---|---|
| Iron condor | 24,700 PE | 13.46 / +1.18 | building history (3/20) | 13.38 / +1.08 | building history (3/20) | +0.08 inverted | building history (3/20) |
| Iron condor | 26,500 CE | 11.37 / -0.91 | building history (3/20) | 11.33 / -0.98 | building history (3/20) | +0.05 inverted | building history (3/20) |
| 2:1 ratio calendar | 24,500 PE | 13.85 / +1.57 | building history (3/20) | 13.79 / +1.48 | building history (3/20) | +0.06 inverted | building history (3/20) |
| 2:1 ratio calendar | 26,500 CE | 11.37 / -0.91 | building history (3/20) | 11.33 / -0.98 | building history (3/20) | +0.05 inverted | building history (3/20) |

IV in percent, differences in points. Positive gap flags inversion. Side ranks compare IV minus ATM. The back quote must independently meet the liquidity screen.

## Short-strike touch comparison

| Structure | Short | 2 x abs(delta) | Past touches | Gap (pp) | Proxy |
|---|---|---|---|---|---|
| Iron condor | 24,700 PE | 33.4% | 29.1% | +4.2 | Expiry proxy higher |
| Iron condor | 26,500 CE | 16.8% | 10.0% | +6.7 | Expiry proxy higher |
| 2:1 ratio calendar | 24,500 PE | 23.8% | 20.3% | +3.5 | Expiry proxy higher |
| 2:1 ratio calendar | 26,500 CE | 16.8% | 10.0% | +6.7 | Expiry proxy higher |

Twice absolute spot delta capped at 100% is an expiry heuristic. Past touches use the planned holding window. The horizons differ. This gap describes two touch measures and is excluded from strike ranking.

## Position gamma and theta

| Structure | Short | As of | Gamma | Theta/day | Gamma/theta |
|---|---|---|---|---|---|
| Iron condor | 24,700 PE | Entry 29 Dec | -0.00456456 | +60.44 | -7.5525e-05 |
| Iron condor | 24,700 PE | Exit 13 Jan | -0.0081215 | +120.77 | -6.7249e-05 |
| Iron condor | 24,700 PE | Expiry 19 Jan | +0 | +0.00 | unavailable |
| Iron condor | 26,500 CE | Entry 29 Dec | -0.00884317 | +92.74 | -9.5359e-05 |
| Iron condor | 26,500 CE | Exit 13 Jan | -0.00179732 | +15.26 | -0.00011777 |
| Iron condor | 26,500 CE | Expiry 19 Jan | +0 | +0.00 | unavailable |
| Iron condor | Net | Entry 29 Dec | -0.0134077 | +153.17 | -8.7533e-05 |
| Iron condor | Net | Exit 13 Jan | -0.00991882 | +136.03 | -7.2917e-05 |
| Iron condor | Net | Expiry 19 Jan | +0 | +0.00 | unavailable |
| 2:1 ratio calendar | 24,500 PE | Entry 29 Dec | -0.0151686 | +256.78 | -5.9072e-05 |
| 2:1 ratio calendar | 24,500 PE | Exit 13 Jan | -0.000665821 | -12.22 | +5.4479e-05 |
| 2:1 ratio calendar | 24,500 PE | Expiry 19 Jan | +0.00643648 | -92.46 | -6.9611e-05 |
| 2:1 ratio calendar | 26,500 CE | Entry 29 Dec | -0.0224536 | +253.02 | -8.8743e-05 |
| 2:1 ratio calendar | 26,500 CE | Exit 13 Jan | +0.0098462 | -115.78 | -8.5041e-05 |
| 2:1 ratio calendar | 26,500 CE | Expiry 19 Jan | +0.00237675 | -19.57 | -0.00012144 |
| 2:1 ratio calendar | Net | Entry 29 Dec | -0.0376222 | +509.80 | -7.3798e-05 |
| 2:1 ratio calendar | Net | Exit 13 Jan | +0.00918038 | -128.00 | -7.172e-05 |
| 2:1 ratio calendar | Net | Expiry 19 Jan | +0.00881323 | -112.03 | -7.8665e-05 |

Side packages: puts 1, calls 2. 65 units per lot. INR per point squared and INR/day. Static spot, IV and implied carry. At front settlement, gamma is zero off strike and undefined at strike. Calendar longs remain live. A zero theta has no ratio.

## Net vega per vol point

| Structure | Short | Sold | Bought | Net INR |
|---|---|---|---|---|
| Iron condor | 24,700 PE | -1,045.18 | +843.55 | -201.62 |
| Iron condor | 26,500 CE | -1,350.30 | +975.97 | -374.33 |
| Iron condor | Net | -2,395.48 | +1,819.53 | -575.95 |
| 2:1 ratio calendar | 24,500 PE | -1,687.11 | +1,039.94 | -647.16 |
| 2:1 ratio calendar | 26,500 CE | -2,700.60 | +1,941.52 | -759.08 |
| 2:1 ratio calendar | Net | -4,387.71 | +2,981.46 | -1,406.25 |

Side packages: puts 1, calls 2. 65 units per lot. Full repricing for +1 point at both expiries. Condor sells one and buys one wing. Calendar sells two front lots and buys one back lot per side package.

## Iron condor / Black-76 scenario grid

| Spot | -3 vol pts | +0 vol pts | +3 vol pts | +6 vol pts |
|---|---|---|---|---|
| -2 SD (24,058) | -9,419.65 | -8,744.49 | -8,318.06 | -8,086.10 |
| -1 SD (24,724) | -4,267.32 | -4,701.98 | -5,145.56 | -5,621.68 |
| +0 SD (25,391) | -1,139.45 | -2,288.00 | -3,417.51 | -4,398.83 |
| +1 SD (26,057) | -2,507.30 | -3,529.44 | -4,396.12 | -5,141.80 |
| +2 SD (26,724) | -8,099.53 | -7,595.18 | -7,382.52 | -7,358.55 |

Current signed mark INR -2,288.00 per two-sided package. Instantaneous marks, no time decay or costs. 1 SD = original 15-day VIX half-width. Assume sticky strike and fixed forward basis. Back IV shock = front shock x sqrt(Tfront/Tback) = 0.886 times the shock for calendar longs.

## 2:1 ratio calendar / Black-76 scenario grid

| Spot | -3 vol pts | +0 vol pts | +3 vol pts | +6 vol pts |
|---|---|---|---|---|
| -2 SD (24,058) | -29,848.15 | -33,771.68 | -37,927.60 | -42,341.35 |
| -1 SD (24,724) | -7,007.13 | -11,205.38 | -15,856.67 | -21,175.49 |
| +0 SD (25,391) | -245.75 | -2,694.25 | -7,047.94 | -12,793.23 |
| +1 SD (26,057) | -2,720.41 | -6,995.32 | -12,239.78 | -18,324.95 |
| +2 SD (26,724) | -23,151.62 | -27,573.82 | -32,407.95 | -37,702.56 |

Current signed mark INR -2,694.25 per two-sided package. Instantaneous marks, no time decay or costs. 1 SD = original 15-day VIX half-width. Assume sticky strike and fixed forward basis. Back IV shock = front shock x sqrt(Tfront/Tback) = 0.886 times the shock for calendar longs.

## Market gamma exposure

| Net GEX (INR cr) | Zero-gamma flip | Spot vs flip | Regime |
|---|---|---|---|
| +10,336.06 | 25,368.98 | above | Pinning / mean-reverting |

Dealer assumption: long calls, short puts. Dealer inventory is unobserved. INR crore per 1% spot move. Valid IV covers 99.2% of OI for 29 Dec, 05 Jan, 12 Jan, 19 Jan, 25 Jan (92.0% of all outstanding OI). Nearest sign change within +/-12%, holding IV and OI fixed. Missing flip means no verified crossing.

## GEX by strike

| Strike | INR cr | Strike | INR cr | Strike | INR cr | Strike | INR cr |
|---|---|---|---|---|---|---|---|
| 12,000 | -0.003 | 21,900 | +0.002 | 24,300 | -204.237 | 26,700 | +117.533 |
| 13,000 | -0.002 | 21,950 | +0.018 | 24,350 | -99.585 | 26,750 | +16.575 |
| 14,000 | -0.001 | 22,000 | -5.248 | 24,400 | -255.225 | 26,800 | +122.069 |
| 15,000 | -0.019 | 22,050 | +0.014 | 24,450 | -65.659 | 26,850 | +6.303 |
| 16,000 | -0.034 | 22,100 | -0.016 | 24,500 | -873.203 | 26,900 | +47.895 |
| 16,500 | -0.002 | 22,150 | +0.020 | 24,550 | -123.098 | 26,950 | +7.978 |
| 17,000 | -0.049 | 22,200 | -0.349 | 24,600 | -528.474 | 27,000 | +334.733 |
| 18,000 | -0.036 | 22,250 | +0.015 | 24,650 | -198.118 | 27,050 | +8.470 |
| 19,000 | +0.226 | 22,300 | +0.196 | 24,700 | -784.972 | 27,100 | +69.950 |
| 19,500 | -0.080 | 22,350 | +0.157 | 24,750 | -405.015 | 27,150 | +2.929 |
| 20,000 | -0.480 | 22,400 | -0.132 | 24,800 | -1,486.176 | 27,200 | +98.224 |
| 20,050 | -0.004 | 22,450 | +0.024 | 24,850 | -711.139 | 27,250 | +5.765 |
| 20,100 | -0.008 | 22,500 | -6.903 | 24,900 | -1,894.405 | 27,300 | +24.514 |
| 20,150 | -0.006 | 22,550 | +0.056 | 24,950 | -904.665 | 27,350 | +2.916 |
| 20,200 | -0.005 | 22,600 | -0.315 | 25,000 | -5,286.754 | 27,400 | +16.950 |
| 20,250 | -0.001 | 22,650 | +0.375 | 25,050 | -2,023.540 | 27,450 | +0.563 |
| 20,300 | -0.006 | 22,700 | +0.822 | 25,100 | -4,219.169 | 27,500 | +97.487 |
| 20,350 | -0.003 | 22,750 | +0.436 | 25,150 | -4,182.349 | 27,550 | +0.788 |
| 20,400 | -0.004 | 22,800 | -1.282 | 25,200 | -10,719.456 | 27,600 | +5.728 |
| 20,450 | -0.004 | 22,850 | +0.196 | 25,250 | -5,958.681 | 27,650 | +0.508 |
| 20,500 | -0.170 | 22,900 | +0.018 | 25,300 | -7,273.612 | 27,700 | +7.795 |
| 20,550 | -0.003 | 22,950 | +0.062 | 25,350 | -220.167 | 27,750 | +0.297 |
| 20,600 | -0.008 | 23,000 | -34.192 | 25,400 | +8,197.449 | 27,800 | +2.933 |
| 20,650 | -0.002 | 23,050 | +0.029 | 25,450 | +6,879.491 | 27,850 | +0.236 |
| 20,700 | -0.004 | 23,100 | -0.296 | 25,500 | +12,518.979 | 27,900 | +4.000 |
| 20,750 | -0.001 | 23,150 | +0.060 | 25,550 | +4,503.142 | 27,950 | +0.039 |
| 20,800 | -0.015 | 23,200 | -3.221 | 25,600 | +6,613.460 | 28,000 | +22.229 |
| 20,850 | -0.005 | 23,250 | -0.104 | 25,650 | +3,975.081 | 28,050 | +0.068 |
| 20,900 | -0.009 | 23,300 | -2.436 | 25,700 | +3,530.997 | 28,100 | +0.510 |
| 20,950 | -0.011 | 23,350 | -0.268 | 25,750 | +1,671.741 | 28,150 | +0.587 |
| 21,000 | -4.581 | 23,400 | -2.631 | 25,800 | +2,611.224 | 28,200 | +0.297 |
| 21,050 | -0.002 | 23,450 | -0.002 | 25,850 | +738.478 | 28,250 | +0.028 |
| 21,100 | -0.046 | 23,500 | -44.348 | 25,900 | +1,188.028 | 28,300 | +0.210 |
| 21,150 | -0.057 | 23,550 | -8.761 | 25,950 | +378.418 | 28,350 | +0.182 |
| 21,200 | -0.038 | 23,600 | -25.446 | 26,000 | +2,694.216 | 28,400 | +0.609 |
| 21,250 | +0.015 | 23,650 | -2.294 | 26,050 | +210.417 | 28,450 | +0.014 |
| 21,300 | +0.033 | 23,700 | -24.168 | 26,100 | +617.569 | 28,500 | +5.558 |
| 21,350 | +0.042 | 23,750 | -3.386 | 26,150 | +142.398 | 28,550 | +0.016 |
| 21,400 | +0.033 | 23,800 | -51.885 | 26,200 | +636.101 | 28,600 | +0.091 |
| 21,450 | +0.052 | 23,850 | -4.705 | 26,250 | +154.006 | 28,650 | +0.018 |
| 21,500 | -1.115 | 23,900 | -50.750 | 26,300 | +317.353 | 28,700 | +0.739 |
| 21,550 | +0.052 | 23,950 | -10.974 | 26,350 | +59.995 | 29,000 | -0.005 |
| 21,600 | -0.004 | 24,000 | -405.007 | 26,400 | +212.667 | 30,000 | -0.625 |
| 21,650 | +0.053 | 24,050 | -37.327 | 26,450 | +45.224 | 31,000 | +0.196 |
| 21,700 | +0.033 | 24,100 | -63.400 | 26,500 | +667.042 | 31,500 | +0.219 |
| 21,750 | +0.050 | 24,150 | -24.781 | 26,550 | +45.806 | 33,000 | +0.060 |
| 21,800 | +0.060 | 24,200 | -199.968 | 26,600 | +144.423 | 34,500 | +0.038 |
| 21,850 | +0.044 | 24,250 | -33.526 | 26,650 | +17.573 |  |  |

Read down each pair. Sum of valid signed exposures across the stated expiries.

## EMA Band + HalfTrend stock scan


Unavailable for 2026-12-28. No verified scanner results for this session.

Today's Nifty/VIX taken from the NSE index file (Yahoo was behind).