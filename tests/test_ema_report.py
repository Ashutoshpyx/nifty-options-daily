import datetime as dt
from email.message import EmailMessage
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
import pandas as pd

from src import closing, ema_report as ema, notify, render


class TestCombinedReport(unittest.TestCase):
    def test_same_session_lists_workbook_replay_and_email(self):
        day = dt.date(2026, 12, 8)
        dates = pd.date_range(end=day, periods=410, name="Date")
        raw = pd.DataFrame({"Open": 100., "High": 101., "Low": 99., "Close": 100.,
                            "Volume": 1000}, index=dates)
        raw2 = raw.copy()
        raw2.iloc[-1] = np.nan
        raw3 = raw.iloc[-30:]
        prices = pd.concat({"A.NS": raw, "B.NS": raw2, "C.NS": raw3}, axis=1)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with patch.object(ema.scan, "YAHOO_TICKERS", ["A.NS", "B.NS", "C.NS"]), \
                 patch.object(ema.scan.yf, "download", return_value=prices) as download:
                live = ema.session_panels(day, root, live=True)
                self.assertEqual(download.call_count, 1)
                replay = ema.session_panels(day, root, live=False)
                self.assertEqual(live, replay)
                self.assertEqual(download.call_count, 1)
            self.assertIn("Scanned 1 of 3", live[0][-1])
            self.assertIn("A", [r[0] for r in live[1][2]])
            for key in ema.SHEETS:
                self.assertIn("EMA scan | " + key, closing.markdown(day, live))
                self.assertIn("EMA scan | " + key, "".join(render.closing_panels(live)))
            workbook = root / "reports" / "ema" / f"ema-{day}.xlsx"
            with pd.ExcelFile(workbook) as xf:
                self.assertEqual(xf.sheet_names, [*ema.SHEETS, "Coverage"])
                self.assertEqual(xf.parse("Coverage").status.tolist(),
                                 ["Scanned", "Missing session bar", "Fewer than 400 bars"])
            (root / "docs").mkdir()
            (root / "docs/index.html").write_text("<html>Combined report</html>")
            with patch.object(notify, "ROOT", root), patch.dict(os.environ, {
                "GMAIL_ADDRESS": "test@example.org", "GMAIL_APP_PASSWORD": "test"
            }), patch.object(notify.smtplib, "SMTP_SSL") as smtp:
                self.assertTrue(notify._send_email(closing.markdown(day, live), workbook))
                mail = smtp.return_value.__enter__.return_value.send_message.call_args.args[0]
                self.assertIsInstance(mail, EmailMessage)
                self.assertEqual([p.get_filename() for p in mail.iter_attachments()],
                                 ["nifty_report.html", workbook.name])

    def test_wilder_rsi_and_prior_periods(self):
        close = pd.Series([100., 102., 101., 104., 103.])
        rsi = ema.scan.wilder_rsi(close, 3)
        self.assertTrue(rsi.iloc[:3].isna().all())
        self.assertAlmostEqual(rsi.iloc[3], 100-100/(1+5/1))
        self.assertAlmostEqual(rsi.iloc[4], 100-100/(1+10/5))
        dates = pd.Series(pd.bdate_range("2025-01-01", periods=90))
        prices = pd.Series(np.arange(90.)+100)
        for freq in ("W-FRI", "M"):
            full = ema.scan.prior_period_rsi(dates, prices, freq, 2)
            cutoff = 73
            truncated = ema.scan.prior_period_rsi(dates.iloc[:cutoff], prices.iloc[:cutoff], freq, 2)
            pd.testing.assert_series_equal(truncated, full.iloc[:cutoff])
            self.assertEqual(full.dropna().iloc[-1], 100.)

    def test_weighted_rsi_ranks_without_excluding_signals(self):
        score = ema.scan.rsi_score
        self.assertAlmostEqual(score(80.,70.,42.,"buy"), 81.)
        self.assertAlmostEqual(score(20.,30.,58.,"sell"), 81.)
        self.assertAlmostEqual(score(80.,70.,55.,"buy"), 68.5)
        self.assertTrue(np.isnan(score(np.nan,70.,42.,"buy")))
        zones = pd.Series([False, True, False, True, False, True])
        flips = pd.Series([False, False, True, False, True, False])
        np.testing.assert_array_equal(ema.scan.setup_indices(zones,flips,5,5),
                                      [-1,-1,1,1,3,3])
        records = []
        for ticker, grade, points in [("UNAVAILABLE.NS","A",np.nan),
                                       ("LOW.NS","A",35.),("HIGH.NS","A",81.),
                                       ("WATCH.NS","WATCH",99.)]:
            records.append(dict(ticker=ticker,date=pd.Timestamp("2026-12-08"),close=100.,
                                ema_fast=115.,ema_medium=110.,ema_slow=90.,ht_line=92.,
                                rsi_daily=48.,rsi_weekly=70.,rsi_monthly=80.,
                                buy_grade=grade,buy_zone=True,buy_trigger=grade=="A",
                                buy_risk_pct=8.,buy_setup_rsi=42.,buy_rsi_score=points,
                                sell_grade="",sell_zone=False,sell_trigger=False,
                                sell_risk_pct=-8.,sell_setup_rsi=np.nan,sell_rsi_score=np.nan,
                                sell_extended=False,buy_oversold=False,
                                pct_above_ema100=-13.,pct_below_ema400=-11.))
        buy, sell, ext, oversold = ema.scan.get_latest_signal_lists(pd.DataFrame(records))
        self.assertEqual(buy.ticker.tolist(), ["HIGH.NS","LOW.NS","UNAVAILABLE.NS","WATCH.NS"])
        self.assertTrue(sell.empty and ext.empty and oversold.empty)

    def test_unavailable_offline_and_failed_download(self):
        day = dt.date(2026, 12, 8)
        with tempfile.TemporaryDirectory() as tmp, patch.object(
                ema, "collect", side_effect=ValueError("no quotes")) as fetch:
            self.assertIn("Unavailable", ema.session_panels(day, Path(tmp), live=False)[0][-1])
            fetch.assert_not_called()
            self.assertIn("Unavailable", ema.session_panels(day, Path(tmp), live=True)[0][-1])
            self.assertFalse(list(Path(tmp).rglob("*.xlsx")))

