# Custom Ledger

[![Frappe v15 | v16](https://img.shields.io/badge/Frappe-v15%20%7C%20v16-blue.svg)](https://frappeframework.com/)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Frappe v16](https://img.shields.io/badge/Frappe-v16-blue.svg)](https://frappeframework.com/)
[![Frappe v15](https://img.shields.io/badge/Frappe-v15-blue.svg)](https://frappeframework.com/)
[![License: GPL v3](https://img.shields.io/badge/License-GPLv3-blue.svg)](LICENSE)

### Configurable ledgers for any DocType — no code required

*Turn changes on any Frappe/ERPNext DocType into a proper ledger, with running balances, an opening/closing report, and an analytics dashboard. You describe what to track in a Ledger Config; Custom Ledger generates everything else.*

[Quick Start](#quick-start) • [User Manual](USER_MANUAL.md) • [Ledger Types](#ledger-types) • [How it works](#how-it-works) • [Integrations](#integrations-optional) • [Support](#support) • [Privacy Policy](#privacy-policy) • [Terms of Use](#terms-of-use)

---

## Demo

![Custom Ledger walkthrough — both ledger types, the report, and the dashboard](docs/media/custom-ledger-demo.gif)

A 80-second walkthrough of both ledger types with their report and dashboard: **Type 1** (a gym member's weight tracked field-by-field) and **Type 2** (a customer's credit balance fed by transactions), including the running-balance report and the analytics dashboard.

▶️ **Full-quality video:** [docs/media/custom-ledger-demo.mp4](docs/media/custom-ledger-demo.mp4)

---

## Why Custom Ledger

ERPNext's Stock Ledger and General Ledger are powerful, but they're hardcoded. If you want the same kind of dated, auditable, running-balance history for anything else — a member's weight, a customer's prepaid credit, a project's budget burn — you normally have to build a Frappe app from scratch.

Custom Ledger closes that gap. Define a **Ledger Config**, and it automatically maintains the entries, the report, the dashboard, and a per-record drill-in button. Add a new kind of ledger by creating a config, never by writing code.

## Features

- **Two ledger types** — track a single field as it changes, or maintain a running balance fed by multiple transaction types.
- **Automatic ledger entries** — submitted, immutable, with value, delta, and running balance per entry.
- **Custom Ledger report** — opening balance, every movement, closing balance, color-coded deltas, narration, and dimensional columns driven by your config.
- **Auto-generated dashboard** — closing balance, net change, totals, record count, a balance-over-time chart, and group breakdowns, all filterable.
- **View Ledger button** — one click from any source record to its pre-filtered ledger.
- **Dimensions** — slice reports and charts by any link fields you nominate (diet plan, trainer, warehouse, item group, etc.).
- **Config-driven throughout** — the report and dashboard adapt to each config automatically; there is no per-ledger code.

## Ledger Types

| Type | What it watches | Example |
| --- | --- | --- |
| **Track changes to a field** | A single numeric field on one DocType; every change logs an entry. | A gym member's weight over time. |
| **Track balance from transactions** | Multiple feeder DocTypes that add to or deduct from a balance held on a separate carrier DocType. | A customer's credit balance, fed by Credit Purchases and Invoices. |

## How it works

<video src="**path/to/video.mp4**" width="640" height="360" controls></video>




1. **Create a Ledger Config.** Pick a ledger type, the DocType(s) to watch, the numeric field, the posting date, and any dimensions.
2. **Custom Ledger captures changes.** For *Track changes to a field*, updating the tracked field creates an entry. For *Track balance from transactions*, submitting a feeder creates an entry and updates the carrier's balance.
3. **Read the ledger.** Open the Custom Ledger report or the dashboard, or click **View Ledger** on any record.

For step-by-step setup of both ledger types, see the [User Manual](USER_MANUAL.md).

## Integrations (optional)

Both integrations are **opt-in and self-detecting** — Custom Ledger installs and runs
without either, and simply offers more when they are present.

- **Insights dashboard (Frappe v16, planned).** The **View → Dashboard** button
  can already route to an [Insights](https://github.com/frappe/insights)
  dashboard embedded in the Desk. That needs Insights v3.50+ and
  *System Settings → Dashboards = Insights*. The dashboard itself will ship once
  Insights v3.50 is released. Until then, and always on v15 or on sites without
  Insights, the built-in dashboard page opens. There is nothing to configure. See
  [docs/INSIGHTS_DASHBOARD.md](docs/INSIGHTS_DASHBOARD.md).
- **AI-guided setup with Frappe Flow.** If the
  [Flow](https://github.com/frappe/flow) app is installed, the shipped
  `ledger-config` skill lets a user **create a Ledger Config by conversation** —
  the assistant asks what to track, offers the valid fields, creates the config
  (respecting its immutable structural fields), and points to the entries and
  dashboard. Flow is AGPL-3.0; Custom Ledger only ships a skill description that
  targets it (no code linkage), so the GPL-3.0 licensing of this app is unaffected.

## Requirements

- Frappe Framework v15 or v16
- Python 3.10–3.14
- ERPNext is optional — only needed for the "create Journal Entry / Stock Entry" actions from a Ledger Entry.

## Installation

### On a local bench

```bash
cd ~/frappe-bench
bench get-app custom_ledger https://github.com/umairsy/custom_ledger
bench --site <your-site> install-app custom_ledger
bench --site <your-site> migrate
```

### On Frappe Cloud

1. Push this repository to your GitHub account.
2. In Frappe Cloud, open your bench → **Apps** → **Add App** → **GitHub**, and select this repository.
3. Deploy. Frappe Cloud reads `pyproject.toml` to verify version compatibility.

## Quick Start

Track a single field as it changes:

1. Open **Ledger Config → New**.
2. Set **Ledger Type** to *Track changes to a field*.
3. Set **Source DocType** (e.g. *Gym Member*) and **Tracked Field** (e.g. *Weight*).
4. Set **Posting Date Field** (e.g. *weight_reading_date*).
5. Save, then update the tracked field on a record — a ledger entry appears automatically.
6. Open the **Custom Ledger** report (or click **View Ledger** on the record) to see opening balance, movements, and closing balance.

Maintain a running balance from transactions:

1. Add a read-only Currency field to the carrier DocType (e.g. *Credit Balance* on *Customer*).
2. Create a Ledger Config with **Ledger Type** = *Track balance from transactions*.
3. Set **Balance Carrier DocType** and **Balance Field**.
4. Add **Transaction Sources** — one row per feeder, each with an amount field, direction (ADD/DEDUCT), and the link field pointing at the carrier.
5. Submit a feeder — the carrier's balance updates and an entry is logged.

## Documentation

- [User Manual](USER_MANUAL.md) — full feature guide with both use cases, the report, and the dashboard.

## Compatibility

| Branch | Frappe | Python | Role |
| --- | --- | --- | --- |
| [`main`](https://github.com/umairsy/custom_ledger/tree/main) | v15 & v16 | 3.10–3.14 | Primary development line — installs on both versions. |
| [`version-15`](https://github.com/umairsy/custom_ledger/tree/version-15) | v15 | 3.10–3.14 | Frappe v15 release line. |
| [`version-16`](https://github.com/umairsy/custom_ledger/tree/version-16) | v16 | 3.10–3.14 | Frappe v16 release line. |

The application code is identical across branches — Custom Ledger uses only stable core Frappe APIs that behave the same on v15 and v16. See [docs/VERSIONING.md](docs/VERSIONING.md) for the branch model and how changes are kept in sync.

## Development

Run the test suite:

```bash
bench --site <your-site> set-config allow_tests true
bench --site <your-site> run-tests --app custom_ledger
```

Every push and pull request runs the unit tests and a Semgrep scan against
[Frappe's official security rules](https://github.com/frappe/semgrep-rules)
(see [`.github/workflows/ci.yml`](.github/workflows/ci.yml)). To run the scan locally:

```bash
git clone --depth 1 https://github.com/frappe/semgrep-rules.git
semgrep --config ./semgrep-rules/rules custom_ledger
```

## Support

Custom Ledger is a free, open-source, community-supported project. There is no
commercial support contract and no service-level agreement.

- **Questions, bugs, and feature requests:** please open an issue on GitHub at
  [github.com/umairsy/custom_ledger/issues](https://github.com/umairsy/custom_ledger/issues).
  Maintainers respond on a best-effort basis.
- **Using it in production?** Because this is a volunteer-maintained open-source
  app with no guaranteed support, we **recommend forking the repository** if you
  depend on it for a product or business. A fork lets you pin a known-good
  version, apply your own fixes and customisations, and control your own upgrade
  schedule independently of upstream changes. Contributions back via pull request
  are always welcome, but never required.

## Privacy Policy

Custom Ledger is a self-hosted Frappe application. It is designed with privacy by
default:

- **Your data stays on your site.** All ledger configs, entries, reports, and
  dashboards live entirely within your own Frappe/ERPNext site database. The app
  never sends your ledger contents, personal data, site name, or site URL
  anywhere.
- **No tracking by default.** Out of the box the app makes no outbound network
  calls and transmits nothing to the maintainers or any third party.
- **You are the data controller.** Any personal or business data processed by the
  ledgers you configure is governed entirely by your organisation's own privacy
  practices and your site's access controls.

### Optional, opt-in usage telemetry

The app includes an **opt-in** telemetry feature that is **disabled by default**.
It sends *nothing* unless a site administrator explicitly turns it on:

```bash
bench --site <your-site> set-config custom_ledger_telemetry 1
bench --site <your-site> set-config custom_ledger_telemetry_url "https://<endpoint>"
```

When enabled, a weekly job sends a small, anonymous JSON payload to the endpoint
*you* configure:

- an **opaque one-way hash** of the site name (counts distinct installs; cannot be
  reversed to identify the site),
- the Custom Ledger and Frappe version numbers,
- plain counts of Ledger Configs, active Ledger Configs, and Ledger Entries.

It never transmits the site name or URL, user identities, or any ledger contents.
To turn it off again, set `custom_ledger_telemetry` to `0` or remove the keys.

## Terms of Use

Custom Ledger is licensed under the **GNU General Public License v3.0 (or later)**;
your use, modification, and distribution of the software are governed by that
license (see [LICENSE](LICENSE)).

- **Provided "as is".** The software is provided without warranty of any kind,
  express or implied, including but not limited to the warranties of
  merchantability, fitness for a particular purpose, and non-infringement.
- **No liability.** In no event shall the authors or copyright holders be liable
  for any claim, damages, or other liability arising from the use of the software.
- **Your responsibility.** You are responsible for testing the app against your
  own data and workflows before relying on it, for maintaining backups, and for
  complying with all laws applicable to the data you process with it.
- **Financial data disclaimer.** Custom Ledger helps you record and report
  balances, but it is not a certified accounting system. Verify any figures used
  for accounting, tax, or regulatory purposes independently.

By installing or using Custom Ledger you agree to these terms and to the terms of
the GPL-3.0 license.

## License

Custom Ledger is free software, released under the
[GNU General Public License v3.0 (or later)](LICENSE). You may redistribute and/or
modify it under the terms of that license. It is distributed in the hope that it
will be useful, but WITHOUT ANY WARRANTY; see the LICENSE file for full details.

## Contributors

Custom Ledger Contributors
