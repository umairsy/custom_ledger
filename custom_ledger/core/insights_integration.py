# Copyright (c) 2026, Custom Ledger Contributors
# License: GNU General Public License v3. See license.txt
"""Insights integration — thin, optional, v16+ only.

Frappe v16 can render a standard Dashboard as an embedded Insights dashboard
inside the Desk, when the separate ``insights`` app (v3.50+) is installed and
System Settings → "Dashboards" is "Insights". Insights *claims* a Dashboard by
linking it to an Insights Dashboard v3 through its ``insights_dashboard`` custom
field; the Desk page ``/app/dashboard-view/<name>`` then draws the island.

Custom Ledger must keep working on v15 and on any site without Insights, where
the built-in dashboard page is the dashboard. So this module never imports
``insights``. It only reports whether a claimed Ledger dashboard can actually
render, and hands the Ledger Config form the right URL. When in doubt it answers
"native page": opening an Insights route that has nothing behind it would show
"No dashboard named …", which is worse than the native page.
"""

from __future__ import annotations

import frappe
from frappe.utils import quote

INSIGHTS_APP = "insights"

# The standard Dashboard that carries the Insights version of the Ledger
# dashboard, once it ships (see docs/INSIGHTS_DASHBOARD.md).
LEDGER_DASHBOARD_NAME = "Custom Ledger"

# Custom Field Insights adds to Dashboard to claim it for its island.
INSIGHTS_CLAIM_FIELD = "insights_dashboard"

# Native per-config dashboard page, used everywhere Insights is not available.
NATIVE_DASHBOARD_PAGE = "/app/ledger-dashboard"


def _insights_dashboard_for_ledger() -> str | None:
    """The Insights Dashboard v3 that claims the Ledger dashboard, if one can render.

    Mirrors the Desk's own decision (frappe ``dashboard_view.js`` + insights
    ``desk.island_for``): the app is installed, the site shows Insights
    dashboards, the standard Dashboard exists, and its claim names an Insights
    dashboard that exists. Any missing piece → None.
    """
    if INSIGHTS_APP not in frappe.get_installed_apps():
        return None
    # The "dashboards" setting exists on v16 only; None on v15.
    mode = frappe.db.get_single_value("System Settings", "dashboards")
    if mode in (None, "", "Classic"):
        return None
    if not frappe.get_meta("Dashboard").get_field(INSIGHTS_CLAIM_FIELD):
        return None  # Insights older than v3.50: no Desk islands
    if not frappe.db.exists("Dashboard", LEDGER_DASHBOARD_NAME):
        return None
    board = frappe.db.get_value("Dashboard", LEDGER_DASHBOARD_NAME, INSIGHTS_CLAIM_FIELD)
    if not board or not frappe.db.exists("Insights Dashboard v3", board):
        return None
    return board


@frappe.whitelist()
def is_insights_available() -> bool:
    """True only when the embedded Insights Ledger dashboard can actually render.

    Never raises: it runs on every Ledger Config form refresh.
    """
    try:
        return bool(_insights_dashboard_for_ledger())
    except Exception:
        return False


@frappe.whitelist()
def get_dashboard_route(ledger_config: str) -> dict:
    """Where the Ledger Config "Dashboard" button should navigate.

    The embedded Insights dashboard when it can render, otherwise the native
    per-config dashboard page. Always returns a usable URL.

    The native page is opened scoped to ``ledger_config``. The Insights island
    takes no URL filters, so the Insights board carries its own Ledger Config
    filter that the user picks on the board.
    """
    frappe.has_permission("Ledger Config", doc=ledger_config, throw=True)

    if is_insights_available():
        return {"url": f"/app/dashboard-view/{quote(LEDGER_DASHBOARD_NAME)}", "insights": True}
    return {"url": f"{NATIVE_DASHBOARD_PAGE}?config={quote(ledger_config)}", "insights": False}
