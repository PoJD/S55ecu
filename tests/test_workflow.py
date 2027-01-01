import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import create_autospec, patch

try:
    from playwright.sync_api import Locator, Page
except ImportError:
    Page = None

from tools import bm3_workflow as workflow


DETAILS = """Technical details:
ROM: 000001
Bootloader: 000000ab-001.002.003
Software: 00000002-001.002.003
Kalibrace: 00000003-001.002.003
"""


def data(value=12, revision="v1", alias="demo"):
    return json.dumps({"map": alias, "revision": revision,
                       "scopes": {"slot1": {"1": 12}, "slot3": {"1": value, "2": 1}}})


class WorkflowTests(unittest.TestCase):
    @unittest.skipIf(Page is None, "optional Playwright API unavailable")
    def test_playwright_read_only_contract(self):
        page = create_autospec(Page, instance=True, spec_set=True)
        body = create_autospec(Locator, instance=True, spec_set=True)
        page.locator.return_value = body
        body.inner_text.return_value = "The security check didn't pass."
        self.assertEqual(workflow.inspect_login(page), "verification_rejected")
        page.locator.assert_called_once_with("body")
        body.inner_text.assert_called_once_with(timeout=3000)
        self.assertEqual(len(page.method_calls), 1)
        self.assertEqual(len(body.method_calls), 1)

    def test_denial_takes_precedence(self):
        text = "Email address Continue with email Please complete the check"
        self.assertEqual(workflow.login_status(text), "verification_required")
        self.assertEqual(workflow.login_status(text + " The security check didn’t pass."),
                         "verification_rejected")

    def test_no_assumption_of_sign_in(self):
        self.assertEqual(workflow.login_status("My Maps"), "unknown")
        self.assertEqual(workflow.login_status("Email address Continue with email"), "email_form")

    def test_parse_without_leaking_unrelated_fields(self):
        report = workflow.compare(DETAILS + "Private: secret", DETAILS.replace("Kalibrace", "Calibration"))
        self.assertTrue(all(report["fields_match"].values()))
        self.assertNotIn("secret", str(report))
        self.assertEqual(workflow.details(DETAILS)["rom"], "000001")

    def test_duplicate_missing_or_malformed_field(self):
        for text in [DETAILS + "Calibration: 00000003-001.002.003",
                     DETAILS.replace("Software", "Other"), DETAILS.replace("ab-", "xx-")]:
            with self.assertRaises(ValueError):
                workflow.details(text)

    def test_slot_diff(self):
        report = workflow.review(data(), data(15))
        self.assertEqual(report["changes"], [
            {"scope": "slot3", "gear": 1, "before_pct": 12, "after_pct": 15}])
        self.assertTrue(report["dry_run"])
        self.assertEqual(workflow.review(data(), data())["changes"], [])

    def test_mismatch_and_invalid_input(self):
        for bad in [data(alias="other"), data(revision="v2"), data(True), data(101),
                    data().replace("slot3", "shared"), data().replace("slot3", "slot1"),
                    data().replace("slot3", "slot5"), data().replace('"2": 1', '"7": 1'),
                    data().replace('"2": 1', '"2": null'), data().replace(', "2": 1', '')]:
            with self.assertRaises(ValueError):
                workflow.review(data(), bad)

    def test_unrelated_change_in_readback(self):
        observed = data(15, "v2").replace('"2": 1', '"2": 2')
        self.assertFalse(workflow.review(data(), data(15), observed)["fields_match"])
        with self.assertRaises(ValueError):
            workflow.review(data(), data(15), data(15, "v2", "other"))

    def run_cli(self, command, *texts):
        with tempfile.TemporaryDirectory() as folder:
            args = ["program", command]
            for i, body in enumerate(texts):
                path = Path(folder) / f"private-{i}"
                path.write_text(body, encoding="utf-8")
                args.append(str(path))
            out = io.StringIO()
            with patch("sys.argv", args), contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
                code = workflow.main()
            self.assertNotIn("private", out.getvalue())
            return code

    def test_exit_codes(self):
        self.assertEqual(self.run_cli("verify", data(), data(15), data(15, "v2")), 0)
        self.assertEqual(self.run_cli("verify", data(), data(15), data(15)), 1)
        self.assertEqual(self.run_cli("verify", data(), data(15), data(16, "v2")), 1)
        self.assertEqual(self.run_cli("plan", data(), data(15)), 0)
        self.assertEqual(self.run_cli("plan", data(), "private"), 2)
        self.assertEqual(self.run_cli("compare", DETAILS, DETAILS.replace("ab-", "ac-")), 1)
        self.assertEqual(self.run_cli("status", "private Verify you are human"), 1)
