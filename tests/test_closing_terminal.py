import datetime as dt
from pathlib import Path
import unittest

import pandas as pd
from src import advanced as X, analysis as A, closing, data as D, render


class ClosingTerminal(unittest.TestCase):
    def test_session_and_strategy_rules(self):
        holidays = {dt.date(2026,11,24),dt.date(2026,12,10)}
        entry, target, exit_day = closing.schedule(dt.date(2026,11,23),holidays,{2026})
        self.assertEqual((entry.day,target.day,exit_day.day),(25,10,9))
        cal = {s: {"iv":17, "far_iv":15.5} for s in ("pe","ce")}
        tech, vs = {"adx":17}, {"pctile":40, "chg5_pct":-3}
        def pick():
            return closing.preference(True,cal,tech,vs,1.1,"mixed")[0]
        self.assertEqual(pick(),"2:1 ratio calendar")
        cal["ce"]["far_iv"] = 16.5
        self.assertEqual(pick(),"Iron condor")
        vs["chg5_pct"] = 12
        self.assertEqual(pick(),"Wait")

    def test_archived_strikes_in_both_formats(self):
        day = dt.date(2026,11,30)
        saved = Path(__file__).resolve().parents[1] / "data/verified_v1"
        raw = pd.read_csv(saved / "snapshots/nifty_fo_2026-11-30.csv.gz")
        hist = pd.read_csv(saved/"history/nifty_vix_daily.csv",parse_dates=["date"],index_col="date").loc[:str(day)]
        opts, _ = D.prepare_nifty(raw)
        tech = A.tech_summary(hist,A.technicals(hist))
        vs = A.vix_summary(hist,pd.Timestamp(day))
        panels = closing.analyse(day,opts,opts.XpryDt.drop_duplicates(),{},{},{},hist,tech,vs,
                                 {"fii_net":6305,"dii_net":-2306},23.8,*X.load_calendar())
        for content in [closing.markdown(day,panels),"".join(render.closing_panels(panels))]:
            for phrase in ("Iron condor","25,294 to 27,007","Sell 2 × 27,500 CE · 22 Dec",
                           "Buy 1 × 27,500 CE · 29 Dec","Buy 1 × 24,800 PE","Sell 1 × 25,000 PE"):
                self.assertIn(phrase,content)
            self.assertNotIn("Median model P&L",content)
