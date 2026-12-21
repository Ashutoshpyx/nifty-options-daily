"""All the numbers you may want to tweak live here."""

RISK_FREE = 0.065          # used only to turn option prices into implied volatility
STRIKE_STEP = 50           # Nifty strike gap
LOT_FALLBACK = 65          # Nifty lot size since Jan 2026 contracts; used only if the file lacks it

# VIX regimes (upper limit, label)
VIX_BANDS = [(12, "very low"), (15, "low"), (20, "normal"), (25, "high"), (1e9, "very high")]

# Iron condor candidates: short-strike deltas and wing widths (points)
IC_DELTAS = [0.10, 0.15, 0.20]
IC_WINGS = [100, 200]

# Calendar spread strikes, in points away from ATM
CAL_OFFSETS = [-200, -100, 0, 100, 200]

# Vertical (directional) spread width in points
VERT_WIDTH = 100

# Scorecard thresholds
T = dict(
    ic_vix_pct_min=40,        # VIX percentile (1y) at least this for selling premium
    ic_adx_max=25,            # trend strength below this = not strongly trending
    ic_pcr_low=0.8, ic_pcr_high=1.3,
    ic_vix_5d_rise_max=10.0,  # percent rise of VIX in 5 days considered dangerous
    ic_wall_width_min=1.0,    # (call wall - put wall) / 1-SD move to expiry
    cal_vix_pct_max=50,
    cal_adx_max=22,
    cal_term_gap_min=-1.0,    # near IV minus far IV (vol points) must be at least this
    cal_pin_pct=0.5,          # spot within this percent of max pain
    bias_bull=3, bias_bear=-3,
)

# ---- Trade planning (EDIT THESE to your own numbers)
CAPITAL = 1_000_000        # trading capital in rupees, used only for lot-size suggestions
RISK_PCT = 1.0             # max loss you accept on one trade, % of capital
PROFIT_TARGET = 0.5        # example rule: book profit at this share of the credit
STOP_MULT = 1.5            # example rule: exit when loss reaches this multiple of the credit
ADJUST_ATR_MULT = 1.0      # example rule: look at adjusting when Nifty is within this many ATRs of a short strike

# Show the illustrative sizing / exit plan and the "lots" column? Off by default: this is a research tool.
SHOW_PLAN = False

# ---- Data-quality gates (the report stops when these are breached)
FUT_TOL_WARN = 0.3          # % gap between Nifty future and option-implied forward: warn
FUT_TOL_HARD = 1.0          # % gap: stop
QUALITY_F_SPREAD_HARD = 1.0 # % disagreement between put-call forwards on one expiry: stop
MIN_TRADED_PAIRS = 3        # near-money strikes where both call and put traded
SPOT_TOL_HARD = 1.0        # % gap between the option file's Nifty mark and the index close: stop
SPOT_TOL_WARN = 0.3
UNDERLYING_DISPERSION_HARD = 0.1   # % spread of the Nifty mark across contracts in one file: stop

NEAR_MONEY_PCT = 1.0  # paired trades within +/-1% of spot

# Volatility overlay and final-plan filters. Original closing.preference is unchanged.
VOL = dict(
    year=252, history_years=3, rank_min=20, parkinson_days=20,
    similar_pct=15, min_windows=20, min_returns=7,
    spike_pct=(20, 30), vov_days=20, z_days=60,
    min_width=.75, max_width=1.30, keep_band=.03,
    delta_target=.25, max_delta_span=.15, extreme_put_pts=3., extreme_pct=90,
    gex_scan=.12, gex_steps=120, min_oi_coverage=.85,
    sd_moves=(-2, -1, 0, 1, 2), shifts=(-3, 0, 3, 6),
    calendar_edge=1., min_premium=0., spike_watch=.35,
)

# Account-specific EOD planning assumptions. Fees and slippage are estimates.
PLAN = dict(normal_units=1, heavy_units=2, round_trip_per_leg_lot=50.,
            min_credit_to_loss=.15, max_adx=25., max_vix_rise=10.,
            wings=(50, 100, 150, 200, 250, 300, 400, 500),
            # Matched completed holding-period windows: comparable VIX levels.
            history_vix_tolerance=.20, history_min_windows=30, excursion_quantile=.80,
            trend_atr_buffer=.25)


# Stock scanner: use Wilder RSI for each timeframe. The qualifying daily RSI
# belongs to the pullback bar; weekly/monthly values use prior complete periods.
SCAN = dict(rsi_period=14,
            rsi_monthly_weight=.35, rsi_weekly_weight=.40, rsi_daily_weight=.25,
            long_daily_rsi=(40.,45.), short_daily_rsi=(55.,60.),
            # Daily contribution declines linearly to zero 20 RSI points
            # outside the preferred band. Higher-timeframe scores are linear.
            daily_rsi_falloff=20.)
