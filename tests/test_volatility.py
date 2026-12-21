"""Independent numerical checks for EOD overlay assumptions."""
import math
import unittest
from unittest.mock import patch

import numpy as np
import pandas as pd

from src import advanced as X, analysis as A, volatility as vol
from src.config import RISK_FREE, VOL


class OverlayTests(unittest.TestCase):
    def test_premium_and_realised(self):
        self.assertEqual(vol.premium(18., 12.), (6., 1.5))
        self.assertTrue(math.isnan(vol.premium(12., 0.)[1]))
        # Alternating +/-1% log moves have zero mean and sample variance n*.01^2/(n-1).
        c = 100*np.exp(np.r_[0., np.cumsum([.01, -.01]*10)])
        h = pd.DataFrame(dict(n_close=c, n_high=105., n_low=95.),
                         index=pd.bdate_range("2024-01-01", periods=21))
        tech = A.technicals(h)
        for n in (10, 20):
            rv = tech.iloc[-1][f"hv{n}"]
            self.assertAlmostEqual(rv, math.sqrt(252*n/(n-1)))
            self.assertAlmostEqual(vol.premium(18, rv)[1], 18/math.sqrt(252*n/(n-1)))
        expected = 100*math.log(105/95)*math.sqrt(252/(4*math.log(2)))
        self.assertAlmostEqual(vol.parkinson(h), expected)
        h.iloc[-1, 1] = np.nan
        self.assertTrue(math.isnan(vol.parkinson(h)))

    def test_black76_and_gex(self):
        # At zero rates, F=K=100, sigma=.20 and T=1: 100*(2*Phi(.1)-1).
        price = 7.965567455405804
        for cp in ("CE", "PE"):
            self.assertAlmostEqual(A.b76(100, 100, 1, .2, 0., cp), price, places=10)
            self.assertAlmostEqual(A.implied_vol(price, 100, 100, 1, 0., cp), .2)
        # d1=.1. 1000 call units minus 400 puts, no second lot multiplier.
        expected = math.exp(-RISK_FREE)*.3969525474770118/20 * 600*100**2*.01
        ch = pd.DataFrame(dict(ce_oi=[1000], pe_oi=[400], ce_iv=[.2], pe_iv=[.2]), index=[100])
        opts = pd.DataFrame(dict(XpryDt=[1], OpnIntrst=[1400]))
        by, net, flip, coverage, share = vol.gamma_market(
            100, {1: ch}, {1: dict(F=100, Tm=1, lot=65)}, opts)
        self.assertAlmostEqual(net, expected)
        self.assertAlmostEqual(by[100], expected)
        self.assertTrue(math.isnan(flip))
        self.assertEqual((coverage, share), (1, 1))
        self.assertAlmostEqual(vol.gex_at(100., 100., 1., 1., .2, -600), -expected)
        ch.loc[100, "ce_iv"] = np.nan
        self.assertTrue(math.isnan(vol.gamma_market(100, {1: ch}, {1: dict(F=100, Tm=1)}, opts)[1]))

    def test_flip_reprices_both_strikes(self):
        # Equal signed magnitudes cancel where d1(K1) = -d1(K2).
        ch = pd.DataFrame(dict(ce_oi=[0, 10], pe_oi=[10, 0], ce_iv=.2, pe_iv=.2), index=[95, 105])
        opts = pd.DataFrame(dict(XpryDt=[1], OpnIntrst=[20]))
        result = vol.gamma_market(100, {1: ch}, {1: dict(F=100, Tm=.25)}, opts)
        self.assertAlmostEqual(result[2], math.sqrt(95*105)*math.exp(-.005))

    def test_grid_and_roll(self):
        # Model prices here are generated independently from the normal erf.
        def mark(k, days, iv, cp):
            width = iv*math.sqrt(days/365)
            d = math.log(100/k)/width+width/2
            sign = 1 if cp=="CE" else -1
            def cdf(x):
                return (1+math.erf(sign*x/math.sqrt(2)))/2
            return math.exp(-RISK_FREE*days/365)*sign*(100*cdf(d)-k*cdf(d-width))
        chains, infos = {}, {}
        for days in (10, 40):
            ks = [90, 95, 105, 110]
            ch = pd.DataFrame(index=ks)
            for s in ("pe", "ce"):
                ch[s+"_iv"], ch[s+"_oi"], ch[s+"_vol"] = .2, 100, 500
                ch[s+"_px"] = [mark(k, days, .2, s.upper()) for k in ks]
            chains[days] = ch
            infos[days] = dict(spot=100., F=100., lot=65, Tm=days/365, dte=days)
        sel = dict(spot=100, front=10, back=40, ic=dict(pe=dict(k=95, wing=90), ce=dict(k=105, wing=110)),
                   cal=dict(pe=dict(k=95), ce=dict(k=105)))
        for tag in ("ic", "cal"):
            legs = vol.legs_for(sel, tag, chains, infos)
            grid = vol.scenario_grid(legs, 4.)
            self.assertEqual(len(grid), 20)
            current = sum(q*65*ch.at[k, cp.lower()+"_px"] for ch, _, k, cp, q in legs)
            self.assertAlmostEqual(grid[0, 0], current, places=9)
            self.assertAlmostEqual(vol.rolled(legs, 0)[0], X.position_greeks(legs, 65)["gamma"])
            if tag=="cal":
                self.assertEqual([leg[-1] for leg in legs], [-2, 1, -2, 1])
                shock = sum(65*(mark(k, 40, .23, cp)-2*mark(k, 10, .26, cp))
                            for k, cp in [(95,"PE"), (105,"CE")])
                self.assertAlmostEqual(grid[0, 6], shock, places=9)
                self.assertGreater(vol.rolled(legs, 10)[0], 0)
            else:
                self.assertEqual(vol.rolled(legs, 10)[:2], (0, 0))
        with patch.dict(sel, units=(2, 1)):
            self.assertEqual([x[-1] for x in vol.legs_for(sel,"cal",chains,infos,True)], [-4,2,-2,1])
        infos[40]["lot"] = 75
        self.assertFalse(vol.legs_for(sel,"cal",chains,infos))

    def test_minimum_rank_and_width(self):
        hist = pd.DataFrame(dict(rr=range(19)))
        self.assertEqual(vol.rank(hist.iloc[:-1], {"rr":9}, "rr")[1], "building history (19/20)")
        self.assertEqual(vol.rank(hist, {"rr":9}, "rr")[0], 55)
        self.assertLess(vol.width_multiplier(.8, 15, 14, 18), 1)
        self.assertGreater(vol.width_multiplier(1.1, 15, 18, 13), 1)
        self.assertTrue(math.isnan(vol.width_multiplier(np.nan, 15, 18, 13)))

    def test_completed_windows_and_spike_peak(self):
        # Exactly one complete 15-calendar-day window after the 252nd fixing.
        idx = pd.date_range("2024-01-01", periods=267)
        h = pd.DataFrame(dict(vix=10., n_close=100.+np.arange(len(idx))%2), index=idx)
        h.iloc[255, 0] = 12.5
        with patch.dict(VOL, min_windows=1, similar_pct=100):
            def reading(frame):
                return vol.vix_history(frame, A.vix_summary(frame, frame.index[-1]))
            self.assertEqual(reading(h)["spikes"], {20:1., 30:0.})
            self.assertEqual(reading(h.iloc[:-1])["n"], 0)
            h.iloc[256, 0] = np.nan
            self.assertEqual(reading(h)["n"], 0)


    def test_advisory_conflict_and_extreme_skew(self):
        sel = dict(spot=100, move=5, ic=True, cal=True, chosen="Iron condor")
        row = dict(vol_front_atm=12, vol_hv20=15, vol_gap_cal_pe=2,
                   vol_gap_cal_ce=2, vol_front_rr=-4,
                   vol_front_ic_pe_skew=1, vol_front_cal_pe_skew=1)
        stats = dict(spikes={20:.1}, ratio=1)
        def readings(outlook="Mildly bullish"):
            return vol.advice(sel, row, pd.DataFrame(), stats, 15, outlook, 1.)[2]
        self.assertIn("DISAGREES", readings()[1][1])
        self.assertIn("Heavier put", readings()[2][1])
        self.assertIn("extreme put skew", readings("Bullish")[2][2])
        self.assertEqual(sel["chosen"], "Iron condor")
        row["vol_front_atm"] = 19
        self.assertIn("2:1 ratio calendar", readings()[1][1])
        sel["chosen"] = "Wait"
        self.assertTrue(readings()[1][1].startswith("Wait"))

    def test_25_delta_interpolation_only(self):
        ch = pd.DataFrame(dict(pe_iv=[.20,.16], pe_vol=[100,100], pe_oi=[100,100],
                               pe_px=[1.,2.], pe_delta=[-.2,-.3]), index=[92,95])
        self.assertAlmostEqual(vol.wing_iv(ch, {"F":100}, "pe"), 18)
        ch.loc[92,"pe_vol"] = 0
        self.assertTrue(np.isnan(vol.wing_iv(ch, {"F":100}, "pe")))

