# Copyright (c) 2026, Custom Ledger Contributors
# License: GNU General Public License v3. See license.txt
"""Insights integration is optional and must degrade cleanly.

The dashboard button opens the embedded Insights dashboard only when it can
actually render; otherwise it opens the native page. These tests never need
Insights or Flow installed (the "available" case is simulated), so they pass in
CI on v15 and v16.
"""

import os
import unittest
from unittest.mock import patch

import frappe

from custom_ledger.core import insights_integration as ii


class TestInsightsDetector(unittest.TestCase):
    def test_false_without_insights_app(self):
        with patch.object(ii.frappe, "get_installed_apps", return_value=["frappe", "custom_ledger"]):
            self.assertFalse(ii.is_insights_available())

    def test_never_raises(self):
        """The probe runs on every form refresh, so any error means "native page"."""
        with patch.object(ii.frappe, "get_installed_apps", side_effect=RuntimeError("boom")):
            self.assertFalse(ii.is_insights_available())

    def test_false_when_site_set_to_classic(self):
        with (
            patch.object(ii.frappe, "get_installed_apps", return_value=["frappe", "insights"]),
            patch.object(ii.frappe.db, "get_single_value", return_value="Classic"),
        ):
            self.assertFalse(ii.is_insights_available())

    def test_false_when_ledger_dashboard_not_shipped(self):
        """Insights installed and selected (the v16 default) but no claimed
        Ledger dashboard: must not route to a dashboard that does not exist."""
        with (
            patch.object(ii.frappe, "get_installed_apps", return_value=["frappe", "insights"]),
            patch.object(ii.frappe.db, "get_single_value", return_value="Insights"),
            patch.object(ii.frappe, "get_meta") as get_meta,
            patch.object(ii.frappe.db, "exists", return_value=False),
        ):
            get_meta.return_value.get_field.return_value = frappe._dict(fieldname=ii.INSIGHTS_CLAIM_FIELD)
            self.assertFalse(ii.is_insights_available())

    def test_true_when_claimed_board_exists(self):
        with (
            patch.object(ii.frappe, "get_installed_apps", return_value=["frappe", "insights"]),
            patch.object(ii.frappe.db, "get_single_value", return_value="Insights"),
            patch.object(ii.frappe, "get_meta") as get_meta,
            patch.object(ii.frappe.db, "exists", return_value=True),
            patch.object(ii.frappe.db, "get_value", return_value="custom-ledger-board"),
        ):
            get_meta.return_value.get_field.return_value = frappe._dict(fieldname=ii.INSIGHTS_CLAIM_FIELD)
            self.assertTrue(ii.is_insights_available())


class TestDashboardRoute(unittest.TestCase):
    def setUp(self):
        frappe.set_user("Administrator")

    def test_native_route_scoped_to_config(self):
        with patch.object(ii, "is_insights_available", return_value=False):
            route = ii.get_dashboard_route("My Ledger")
        self.assertEqual(route, {"url": "/app/ledger-dashboard?config=My%20Ledger", "insights": False})

    def test_insights_route(self):
        with patch.object(ii, "is_insights_available", return_value=True):
            route = ii.get_dashboard_route("My Ledger")
        self.assertEqual(route, {"url": "/app/dashboard-view/Custom%20Ledger", "insights": True})


class TestFlowSkillShipped(unittest.TestCase):
    """The Frappe Flow journey ships as a repo-root skill. Check it's present,
    has valid frontmatter, and names only real Ledger Config fields and values."""

    def _skill_text(self):
        # skills/ lives at the repo root, one level above the app module dir.
        repo_root = os.path.dirname(frappe.get_app_path("custom_ledger"))
        path = os.path.join(repo_root, "skills", "ledger-config", "SKILL.md")
        self.assertTrue(os.path.isfile(path), "ledger-config SKILL.md is missing")
        with open(path, encoding="utf-8") as fh:
            return fh.read()

    def test_skill_frontmatter(self):
        text = self._skill_text()
        self.assertTrue(text.startswith("---"), "SKILL.md must open with a --- frontmatter block")
        _, frontmatter, _ = text.split("---", 2)
        self.assertIn("name: ledger-config", frontmatter)
        self.assertIn("description:", frontmatter)

    def test_skill_uses_real_select_values(self):
        """If a Select option is renamed, the skill must be updated with it."""
        text = self._skill_text()
        meta = frappe.get_meta("Ledger Config")
        for fieldname in ("ledger_type", "value_source_mode", "posting_date_source", "ledger_mutability"):
            for option in (meta.get_field(fieldname).options or "").split("\n"):
                if option:
                    self.assertIn(option, text, f"{fieldname} option {option!r} missing from SKILL.md")
