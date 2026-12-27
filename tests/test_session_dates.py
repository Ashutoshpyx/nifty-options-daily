"""Calendar-independent dates, availability and data integrity tests."""
from argparse import Namespace
import contextlib
import datetime as dt
import io
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch
import zipfile

import pandas as pd
import requests

from src import analysis, build_report, closing, data


class SessionDates(unittest.TestCase):
    def test_roll_month_and_year_without_prior_setup(self):
        # Thursday close -> Friday entry -> Saturday target -> Friday exit.
        self.assertEqual(closing.schedule(dt.date(2026, 12, 17)),
                         (dt.date(2026, 12, 18), dt.date(2027, 1, 2), dt.date(2027, 1, 1)))
        self.assertEqual(closing.schedule(dt.date(2032, 12, 31)),
                         (dt.date(2033, 1, 3), dt.date(2033, 1, 18), dt.date(2033, 1, 18)))

    def test_paired_expiries_from_actual_cross_year_snapshot(self):
        path = Path(__file__).resolve().parents[1] / "data/verified_v1/snapshots"
        opts, futs = data.prepare_nifty(pd.read_csv(path / "nifty_fo_2026-12-08.csv.gz"))
        d = dt.date(2026, 12, 8)
        exps, monthly, _, far = analysis.pick_expiries(opts, d, master_monthly=set(futs.XpryDt))
        self.assertIn(pd.Timestamp("2027-01-25"), monthly)
        self.assertEqual(far, pd.Timestamp("2026-12-29"))
        _, _, exit_day = closing.schedule(d)
        self.assertEqual([e.date() for e in exps if e.date() > exit_day][:2],
                         [dt.date(2026, 12, 29), dt.date(2027, 1, 5)])

    def test_observed_sessions_include_special_trading_and_exclude_missing_days(self):
        # A Saturday session occurred, Monday did not trade, and the file
        # also contains a later observation which must not enter the window.
        dates = ["2026-12-17", "2026-12-18", "2026-12-19", "2026-12-22", "2026-12-23"]
        log = pd.DataFrame({"fii_buy": [40., 5., 7., 9., 90.], "fii_sell": 1.}, index=dates)
        log["fii_net"] = log.fii_buy - log.fii_sell
        self.assertEqual(data.cash_window(log, dates[3], 3, dates), 18.)
        self.assertIsNone(data.cash_window(log.drop(dates[2]), dates[3], 3, dates))
        self.assertIsNone(data.cash_window(log, dates[3], 3, dates[:3]))
        self.assertIsNone(data.cash_window(log, dates[3], 5, dates))
        self.assertIsNone(data.cash_window(log, dates[3], 3, dates[:3] + dates[2:]))

    def test_weekend_and_absent_bhavcopy_publish_nothing(self):
        args = Namespace(bhav_file=None, date=None, force=True)
        for moment, expected_requests in [(dt.datetime(2027, 1, 2), 0), (dt.datetime(2027, 1, 4), 2)]:
            with self.subTest(moment=moment), tempfile.TemporaryDirectory() as tmp:
                session = Mock()
                session.get.return_value.status_code = 404
                output = Path(tmp) / "output"
                with patch.object(build_report, "dt", wraps=dt) as clock, \
                        patch.object(data, "nse_session", return_value=session) as make_session, \
                        patch.object(data, "load_master") as master, \
                        patch.dict(os.environ, GITHUB_OUTPUT=str(output), GITHUB_EVENT_NAME="workflow_dispatch"), \
                        contextlib.redirect_stdout(io.StringIO()) as log:
                    clock.datetime.now.return_value = moment
                    build_report.build_locked(args, "exchange")
                self.assertEqual(make_session.call_count, int(bool(expected_requests)))
                self.assertEqual(session.get.call_count, expected_requests)
                master.assert_not_called()
                self.assertFalse(output.exists())
                if expected_requests:
                    self.assertIn("No report published", log.getvalue())
                    for call in session.get.call_args_list:
                        self.assertIn("20270104_F_0000.csv.zip", call.args[0])

    def test_evening_schedule_rollover_and_manual_run(self):
        ist = dt.timezone(dt.timedelta(hours=5, minutes=30))
        for local, session in [
            ("2026-12-24 19:00", "2026-12-24"),
            ("2026-12-24 21:00", "2026-12-24"),
            ("2026-12-25 00:00", "2026-12-24"),
            ("2026-12-25 01:08", "2026-12-24"),
            ("2026-12-25 02:15", "2026-12-24"),
            ("2026-12-26 03:30", "2026-12-25"),  # no holiday backtracking
            ("2027-01-01 11:59", "2026-12-31"),
            ("2027-01-01 12:00", "2027-01-01"),
        ]:
            now = dt.datetime.fromisoformat(local).replace(tzinfo=ist)
            with self.subTest(local=local):
                self.assertEqual(build_report.default_session_day(now, "schedule"),
                                 dt.date.fromisoformat(session))
                for event in ("workflow_dispatch", None):
                    self.assertEqual(build_report.default_session_day(now, event), now.date())

    def test_scheduled_date_is_chosen_before_weekend_and_fetch(self):
        args = Namespace(bhav_file=None, date=None, force=False)
        # Reproduce the actual Thursday run and a delayed Friday run.
        for moment, expected in [(dt.datetime(2026, 12, 25, 1, 8), dt.date(2026, 12, 24)),
                                 (dt.datetime(2026, 12, 19, 2, 5), dt.date(2026, 12, 18))]:
            with self.subTest(start=moment), patch.dict(os.environ, GITHUB_EVENT_NAME="schedule"), \
                    patch.object(build_report, "dt", wraps=dt) as clock, \
                    patch.object(data, "nse_session") as connect, \
                    patch.object(data, "fetch_fo_bhavcopy", return_value=None) as fetch, \
                    contextlib.redirect_stdout(io.StringIO()) as log:
                clock.datetime.now.return_value = moment
                build_report.build_locked(args, "exchange")
                fetch.assert_called_once_with(expected, connect.return_value)
                self.assertIn("No report published", log.getvalue())

    def test_explicit_missing_session_fails(self):
        session = Mock()
        session.get.return_value.status_code = 404
        with patch.object(data, "nse_session", return_value=session), self.assertRaisesRegex(
                SystemExit, "No NSE F&O bhavcopy"):
            build_report.build_locked(Namespace(bhav_file=None, date="2027-01-04"), "exchange")

    def test_failures_do_not_masquerade_as_an_absent_publication(self):
        for failure in (requests.Timeout(), Mock(status_code=403), Mock(status_code=500),
                        Mock(status_code=200, content=b"not a ZIP" * 300)):
            with self.subTest(failure=failure):
                session = Mock()
                session.get.side_effect = [failure, Mock(status_code=404)]
                with self.assertRaisesRegex(RuntimeError, "bhavcopy"):
                    data.fetch_fo_bhavcopy(dt.date(2027, 1, 4), session)

    def test_second_attempt_can_recover(self):
        body = io.BytesIO()
        with zipfile.ZipFile(body, "w") as archive:
            archive.writestr("nse.csv", "TradDt,Note\n2027-01-04," + "x" * 1100)
        session = Mock()
        session.get.side_effect = [Mock(status_code=404), Mock(status_code=200, content=body.getvalue())]
        raw = data.fetch_fo_bhavcopy(dt.date(2027, 1, 4), session)
        self.assertEqual(raw.TradDt.tolist(), ["2027-01-04"])

