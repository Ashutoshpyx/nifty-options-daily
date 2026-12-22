"""Regression tests for the standalone phone report and strategy hierarchy."""
import copy
from datetime import date
from html.parser import HTMLParser
import unittest

from src import dashboard as view
from src import closing


class VisiblePlan(HTMLParser):
    """Collect only text outside the collapsed supporting evidence."""
    def __init__(self):
        super().__init__()
        self.depth = 0
        self.parts = []

    def handle_starttag(self, tag, attrs):
        if tag == "details":
            self.depth += 1

    def handle_endtag(self, tag):
        if tag == "details":
            self.depth -= 1

    def handle_data(self, data):
        if not self.depth:
            self.parts.append(data)


class PhoneReport(unittest.TestCase):
    def setUp(self):
        self.rows = [["Final decision", "Wait"], ["Market reason", "No premium < HV20"],
                     ["Original watchlist preference", "Iron condor"], ["Outlook", "Bearish"],
                     ["Side quantities if entering", "1 put / 2 call packages"],
                     ["Short-strike range floors", "Put <= 24,665; call >= 26,392. 539 matched windows."]]
        self.plan = (view.PLAN, ["Field", "Value"], self.rows, "Plan notes")
        self.dates = (view.DATES, ["Field", "Value"],
                      [["Watchlist preference", "Iron condor"], ["Reason", "Example"],
                       ["Entry / target / planned exit", "22 Dec 2026 / 06 Jan 2027 / 06 Jan 2027"],
                       ["Short / following expiry", "12 Jan 2027 / 19 Jan 2027"],
                       ["15-day NIFTY range", "24,857 to 26,268 (±706)"]], "Range notes")
        self.watch = (view.WATCH[0], ["Short leg", "Long leg"],
                      [["Sell 1 illustrative lot", "Buy 1 wing"]], "Example strikes")
        self.context = dict(day=date(2026,12,21), e1=date(2026,12,22), generated="21 Dec 22:38 IST",
                            m1=dict(pcr_oi=.56, atm_iv=14., sd_move=191., max_pain=25600.,
                                    put_wall=25500., call_wall=26000.),
                            age_days=0, warnings=[], ts=dict(close=25562.55, chg_pct=-.65),
                            vs=dict(vix=13.61, chg_pct=1.68), closing=[self.plan, self.dates, self.watch])

    def plan_text(self):
        parser = VisiblePlan()
        parser.feed(view.plan_view({p[0]: p for p in self.context["closing"]}))
        self.assertEqual(parser.depth, 0)
        return " ".join(parser.parts)

    def test_wait_shows_reason_and_screen_only(self):
        text = self.plan_text()
        for data in ("Wait", "No premium < HV20", "Watchlist limits", "24,665", "26,392",
                     "12 Jan 2027", "19 Jan 2027", "06 Jan 2027", "±706"):
            self.assertIn(data, text)
        for data in ("Iron condor", "packages", "Sell 1 illustrative lot"):
            self.assertNotIn(data, text)
        self.assertEqual(text.count("06 Jan 2027"), 1)
        page = view.render(self.context, [])
        self.assertIn("Sell 1 illustrative lot", page)
        self.assertIn("No premium &lt; HV20", page)
        self.assertNotIn("No premium < HV20", page)

    def test_selected_orders_remain_distinct_from_watchlist(self):
        for name in ("Iron condor","2:1 ratio calendar"):
            with self.subTest(strategy=name):
                self.rows[0][1] = name
                self.rows[1][1] = "Selection passed"
                self.rows[6:] = [["PE legs", "Sell 2 PE; buy 1 PE"],
                                 ["CE legs", "Sell 4 CE; buy 2 CE"],
                                 ["Position risk", "Upside uncapped"]]
                text = self.plan_text()
                for data in (name, "Sell 4 CE", "buy 1 PE", "Upside uncapped", "packages"):
                    self.assertIn(data, text)
                self.assertNotIn("illustrative", text)

    def test_offline_navigation_and_no_markdown_mutation(self):
        self.context["warnings"]=["Stale <check>"]
        self.context["age_days"]=4
        source = copy.deepcopy(self.context["closing"])
        before = closing.markdown(self.context["day"], source)
        page = view.render(self.context, [])
        for name in ("plan", "risk", "market", "stocks"):
            self.assertEqual(page.count('<a href="#'+name+'"'), 1)
            self.assertEqual(page.count('id="'+name+'"'), 1)
        self.assertIn("Stale &lt;check&gt;", page)
        self.assertIn("Stale data",page)
        self.assertNotIn("<script",page)
        self.assertNotIn('rel="stylesheet"',page)
        self.assertEqual(before,closing.markdown(self.context["day"],self.context["closing"]))

    def test_unequal_rank_history_cannot_be_collapsed(self):
        rows = [["Front","12%", "building history (2/20)"], ["Back","15%", "building history (2/20)"]]
        panel = ("Skew", ["Expiry","IV","RR rank"],rows,"")
        self.assertEqual(view.analysis_panel(panel).count("building history (2/20)"),1)
        rows[0][-1] = "46%"
        result = view.analysis_panel(panel)
        self.assertIn("46%",result)
        self.assertIn("building history (2/20)",result)

    def test_missing_inputs_and_nonstandard_dates_keep_their_labels(self):
        self.rows.pop()
        self.dates[2][2][1] = "Pending"
        self.dates[2][4][1] = "Unavailable"
        text = self.plan_text()
        self.assertIn("Pending",text)
        self.assertIn("Unavailable",text)
        self.assertNotIn("26,392",text)

    def test_alerts_survive_a_collapsed_overlay(self):
        self.context["closing"].append((view.OVERLAY, [],
                                       [["Put/call tilt","Extra puts","Extreme put skew warning"]], ""))
        self.assertIn("Extreme put skew warning", self.plan_text())

    def test_mobile_measurements_preserve_all_scenarios(self):
        headers = ["Spot","-3 vol pts","+0 vol pts","+3 vol pts","+6 vol pts"]
        rows = [["Spot now", "-20", "0", "+30", "+45"]]
        grid = view.measurements(headers,rows,"matrix")
        self.assertEqual(grid.count('class="field"'),5)
        self.assertIn('scope="col"',grid)
        for cell in rows[0]:
            self.assertIn(">"+cell+"</span>", grid)

