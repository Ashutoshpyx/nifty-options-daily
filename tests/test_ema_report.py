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
        dates = pd.bdate_range(end=day, periods=2100, name="Date")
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


    @staticmethod
    def prices(start="2016-01-04", end="2026-12-08", name="EX.NS"):
        dates = pd.bdate_range(start, end)
        close = 110 + 8*np.sin(np.arange(len(dates))*.09)
        return pd.DataFrame(dict(date=dates, ticker=name, open=close-.5,
                                 high=close+2, low=close-1, close=close, volume=10))

    def test_true_weekly_prices_and_indicators(self):
        prices = self.prices(end="2026-12-04")
        w = ema.scan.weekly_bars(prices)
        self.assertEqual(len(w), len(prices)//5)
        for col, val in [("open",prices.open.iat[0]),("high",prices.high[:5].max()),
                         ("low",prices.low[:5].min()),("close",prices.close.iat[4]),("volume",50)]:
            self.assertEqual(w[col].iat[0], val)
        result = ema.scan.apply_strategy_group(prices)
        for field, span in [("ema_fast",100), ("ema_medium",200), ("ema_slow",400)]:
            np.testing.assert_allclose(result[field], prices.close.iloc[4::5].ewm(span=span,adjust=False).mean())
        trend,line = ema.scan.halftrend(w.high.to_numpy(), w.low.to_numpy(), w.close.to_numpy())
        np.testing.assert_array_equal(result.ht_trend,trend)
        np.testing.assert_allclose(result.ht_line,line,equal_nan=True)
        self.assertAlmostEqual(result.rsi_daily.iat[-1],
                               ema.scan.wilder_rsi(prices.close,14).iat[-1])
        self.assertFalse(result.buy_grade.iloc[:399].any())

    def test_open_week_separate_from_confirmed(self):
        prices = self.prices()
        prices[["open","high","low","close"]] = [100,101,99,100]
        fri = prices.iloc[:-2]
        tuesday = prices.date.iat[-1].date()
        prices.loc[prices.index[-1],["open","high","low","close"]] = [100,190,99,180]
        a,ac = ema.weekly_lists(fri.date.iat[-1].date(), [fri], {"EX.NS":"Scanned"})
        b,bc = ema.weekly_lists(tuesday, [prices], {"EX.NS":"Scanned"})
        self.assertNotIn("forming",ac)
        self.assertEqual(bc.confirmed_through.iat[0],"2026-12-04")
        self.assertEqual(bc.latest_close.iat[0],180)
        self.assertNotEqual(bc.forming.iat[0],bc.confirmed.iat[0])
        for left,right in zip(a,b):
            pd.testing.assert_frame_equal(left.drop(columns="latest_close"),right.drop(columns="latest_close"))
        panels = ema.panels(tuesday,b,bc)
        self.assertIn("unconfirmed",panels[-1][0])
        self.assertEqual(panels[-1][2][0][0],"EX")
        self.assertIn("Weekly EMA 400",panels[1][1])
        from src import dashboard
        html = dashboard.stocks_view({r[0]: r for r in panels})
        self.assertIn("Weekly EMA + HalfTrend",html)
        self.assertIn("Confirmed through 04 Dec 2026",html)

    def test_holiday_and_missing_weekly_close(self):
        day = dt.date(2026,12,7)
        main = self.prices(end=day)
        thu = main[main.date!=pd.Timestamp("2026-12-04")].copy()
        _, c = ema.weekly_lists(day,[thu],{"EX.NS":"Scanned"})
        self.assertEqual(c.confirmed_through.iat[0],"2026-12-03")
        thu["ticker"]="GAP.NS"
        short = main.tail(1800).assign(ticker="SHORT.NS")
        _, c = ema.weekly_lists(day,[main,thu,short],
                                {"EX.NS":"Scanned", "GAP.NS":"Scanned", "SHORT.NS":"Scanned"})
        self.assertEqual(c.status.tolist(),["Scanned","Missing weekly close",
                                            "Fewer than 400 completed weeks"])
        self.assertEqual(c.weekly_bars.iat[-1],360)

    def test_old_daily_archive_is_not_a_live_weekly_signal(self):
        day = dt.date(2026,12,8)
        lists,c = ema.weekly_lists(day,[self.prices()],{"EX.NS":"Scanned"})
        c["rules"] = "weighted-rsi-v1"
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            book = root / "reports" / "ema" / f"ema-{day}.xlsx"
            book.parent.mkdir(parents=True)
            ema.scan.save_excel(book,*lists,c)
            with patch.object(ema,"collect",side_effect=ValueError("offline")) as fetch:
                old = ema.session_panels(day,root,live=False)
                fetch.assert_not_called()
                self.assertNotIn("Weekly signals through",old[0][-1])
                self.assertIn("Unavailable",ema.session_panels(day,root,live=True)[0][-1])
                fetch.assert_called_once()

    def test_unavailable_offline_and_failed_download(self):
        day = dt.date(2026, 12, 8)
        with tempfile.TemporaryDirectory() as tmp, patch.object(
                ema, "collect", side_effect=ValueError("no quotes")) as fetch:
            self.assertIn("Unavailable", ema.session_panels(day, Path(tmp), live=False)[0][-1])
            fetch.assert_not_called()
            self.assertIn("Unavailable", ema.session_panels(day, Path(tmp), live=True)[0][-1])
            self.assertFalse(list(Path(tmp).rglob("*.xlsx")))

