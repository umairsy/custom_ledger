# Insights Dashboard (Frappe v16) — build & ship runbook

**Status:** the routing is in place, but no Insights dashboard ships yet. Until one
ships, every site uses the built-in dashboard page
([`page/ledger_dashboard`](../custom_ledger/custom_ledger/page/ledger_dashboard)).
This runbook describes the one-time build for when it is added.

Frappe v16 can show a standard Desk `Dashboard` as an **Insights dashboard embedded
in the Desk**. This needs the separate `insights` app at **v3.50 or later**. As of
December 2026, v3.50 is still `-dev` on Insights' `develop` branch, so this cannot be
built against a released Insights yet.

## How the v16 embedding works

Checked against frappe `version-16` (`desk/doctype/dashboard/dashboard.py`,
`core/page/dashboard_view/dashboard_view.js`) and insights `develop` (`insights/desk.py`):

- Insights v3.50 adds an `insights_dashboard` Link field to `Dashboard`. A Dashboard
  whose field names an existing **Insights Dashboard v3** is *claimed*:
  `insights.desk.claim` sets `__onload.island`, and `/app/dashboard-view/<name>`
  renders the Insights island instead of the classic widgets.
- `System Settings → Dashboards` (`Insights` by default, or `Classic`) chooses
  which one renders. With `Classic`, the classic widgets render even when the
  dashboard is claimed.
- `Dashboard.has_insights_version()` is true when the app ships
  `custom_ledger/custom_ledger/custom_ledger_dashboard/<name>/<name>.json` with a
  truthy `insights_dashboard` key. This is the same file the standard Dashboard
  exports to in developer mode. It drives the "install / update / switch to
  Insights" prompt on sites that don't have it yet.
- **The island takes no URL filters.** Its only prop is the dashboard name, so
  `?ledger_config=…` cannot scope it. The board must carry its own **Ledger Config**
  filter that the user picks. Summing `delta` across configs is meaningless
  (a weight ledger plus a currency ledger), so make the filter required, or default
  it to one config.

[`core/insights_integration.py`](../custom_ledger/core/insights_integration.py)
follows the same rules. **View → Dashboard** on a Ledger Config opens
`/app/dashboard-view/Custom Ledger` only when all of these hold: Insights is
installed, the site is set to Insights, Insights adds the claim field, the
`Custom Ledger` Dashboard exists, and its claim points to an existing board. In
every other case it opens the native page, scoped to the config. Shipping the
files below switches it over with no code change.

## Build (on a v16 site in developer mode with Insights ≥ 3.50)

1. Seed real `Ledger Entry` data for at least one Type 1 and one Type 2 config.
2. In a new Insights workbook, build one query over `Ledger Entry` with
   `docstatus = 1`. Select `ledger_config`, `posting_datetime`, `posting_date`,
   `source_doctype`, `source_name`, `carrier_name`, `delta`, `dim_1..5`, plus a
   running total `SUM(delta) OVER (PARTITION BY ledger_config ORDER BY posting_datetime)`.
   This works for both Type 1 and Type 2, which is why only these four core
   charts go here. The heatmap and histogram stay on the native page.
3. Build these charts on the query:
   - **KPI cards:** closing (last running total), net change `SUM(delta)`,
     total in (`delta > 0`), total out (`delta < 0`), entry count.
   - **Balance over time:** a line of the running total by day, week or month.
   - **Change by group:** a bar of `SUM(delta)` by `source_name` or a dimension.
   - **Top movers:** a table ordered by `ABS(delta)`.
4. Assemble the dashboard with a **Ledger Config** filter linked to every chart.
5. Check the numbers against the native page for the same config.

## Ship (into the app tree, `main` and `version-16` only)

1. Mark the workbook standard in module **Custom Ledger** (developer mode, as an
   Insights Admin): `Insights Workbook.mark_as_standard(name, module="Custom Ledger")`.
   Insights writes it to `custom_ledger/custom_ledger/insights_workbook/<name>/…`,
   with each query, chart and dashboard under its own doctype folder.
2. Create the standard Desk Dashboard: `dashboard_name = "Custom Ledger"`,
   `is_standard = 1`, `module = "Custom Ledger"`,
   `insights_dashboard = <the workbook's dashboard>`. In developer mode, saving it
   exports `custom_ledger/custom_ledger/custom_ledger_dashboard/custom_ledger/custom_ledger.json`
   with the `insights_dashboard` key. Give it at least one classic chart or card
   if you want a non-empty `Classic` view. Without one, `Classic` sites still use
   the native page through the routing above.
3. `bench --site <site> migrate`, then check:
   - **View → Dashboard** opens the embedded board.
   - With **Dashboards = Classic**, it opens the native page.
   - On a site without Insights, it opens the native page.
4. Run `bench --site <site> run-tests --app custom_ledger` (see
   `tests/test_insights_integration.py`).

## Branch scope

v16 only. Commit to `main` and `version-16`, and **do not** cherry-pick the
workbook or Dashboard files to `version-15`. That branch has no embedding API, and
the native page is its dashboard. The routing module is harmless on v15, because
the `dashboards` setting does not exist there. See [`VERSIONING.md`](VERSIONING.md).
