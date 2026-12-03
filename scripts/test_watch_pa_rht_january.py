"""Regression tests for the January monitor's source scoping and comparisons."""

import unittest
from unittest.mock import patch

from watch_pa_rht_january import (
    CHART, KFF, Watch, compare, find_meadville_plans, find_payee_rows, pennsylvania_reports,
)


class SourceMonitorTests(unittest.TestCase):
    def test_unavailable_source_retains_prior_fingerprint(self):
        first = {"source": {"signals": ["old record"], "url": "https://example.org"}}
        _, old_state = compare(first, {})
        inaccessible = {"source": {"error": "HTTP 403", "url": "https://example.org"}}
        results, gap = compare(inaccessible, old_state)
        self.assertEqual(results[0]["result"], "Unavailable")
        self.assertEqual(gap["source"]["fingerprint"], old_state["source"]["fingerprint"])
        results, _ = compare(inaccessible, gap)
        self.assertEqual(results[0]["result"], "Still unavailable")
        results, _ = compare(first, gap)
        self.assertEqual(results[0]["result"], "Access restored")
        first["source"]["signals"] = ["new record"]
        results, _ = compare(first, gap)
        self.assertEqual(results[0]["result"], "Changed")

    def test_payee_rows_require_the_rht_table(self):
        html = """<p>Agency: Human Services</p><p>Appropriation: Rural Health Transformation</p>
        <table id="tblPaymentDetails"><thead><tr><th>Payee Name</th><th>Fund Source</th>
        <th>Payment Date</th><th>Amount Paid</th></tr></thead><tbody>
        <tr><td>MEADVILLE MEDICAL CENTER</td><td>Federal</td><td>10/26/2026</td><td>$997,900</td></tr>
        <tr><td>Other recipient</td><td>Federal</td><td>10/26/2026</td><td>$100</td></tr></tbody></table>"""
        self.assertEqual(find_payee_rows(html), ["MEADVILLE MEDICAL CENTER | Federal | 10/26/2026 | $997,900"])
        with self.assertRaises(ValueError):
            find_payee_rows(html.replace("Rural Health Transformation", "Another appropriation"))

    def test_meadville_plan_scope(self):
        html = """<STRONG>Meadville Medical Center - Meadville</STRONG> FacID: 197101-10
        <table>AHU-18 work</TABLE></TD></TR></TABLE>
        <strong>Another facility</strong> unrelated training facility"""
        self.assertEqual(find_meadville_plans(html), [
            "Meadville Medical Center - Meadville FacID: 197101-10 AHU-18 work"
        ])

    @patch("watch_pa_rht_january.read")
    def test_chart_follows_current_edition_and_only_pa_reports(self, read):
        table = (
            b"Abbrv,Year 1 annual report URL,Quarterly Report URL,Application documents URL\n"
            b"OH,https://example.org/oh.xlsx,https://example.org/oh-q.xlsx,\n"
            b"PA,https://example.org/pa.xlsx,https://example.org/pa-q.xlsx,https://example.org/application.pdf\n"
        )
        read.side_effect = [
            f'<iframe src="{CHART}"></iframe>'.encode(),
            b'<meta content="0; URL=ZMuS2/31/">',
            table,
        ]
        url, reports = pennsylvania_reports(CHART)
        self.assertEqual(url, CHART + "31/dataset.csv")
        self.assertEqual(read.call_args_list[0].args, (KFF,))
        self.assertEqual([link for link, _ in reports], ["https://example.org/pa-q.xlsx", "https://example.org/pa.xlsx"])

    @patch("watch_pa_rht_january.datetime")
    def test_late_response_is_not_captured(self, clock):
        from watch_pa_rht_january import CUTOFF
        from datetime import timedelta

        clock.now.return_value = CUTOFF + timedelta(seconds=1)
        watch = Watch()
        signals = watch.record("late", "https://example.org", lambda url: (url, ["report"]))
        self.assertEqual(signals, [])
        self.assertIn("after the January evidence cutoff", watch.observations["late"]["error"])


if __name__ == "__main__":
    unittest.main()
