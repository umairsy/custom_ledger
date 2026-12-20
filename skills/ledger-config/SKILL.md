---
name: ledger-config
description: >-
  Guide a user through creating a Custom Ledger "Ledger Config" by conversation,
  then show them the resulting entries and dashboard. Use whenever someone wants
  to start tracking a number over time on a Frappe/ERPNext DocType — e.g. "track a
  member's weight", "keep a running credit balance for each customer", "log how a
  field changes", "set up a ledger". Works through Frappe Flow's built-in document
  tools under the user's own permissions.
---

# Create a Custom Ledger by conversation

Custom Ledger turns changes on any DocType into ledger entries with a running
balance. This skill helps a user set up a **Ledger Config** (the definition) by
asking a few plain questions, creating the record for them, then pointing them at
the entries and dashboard. You never need to know Frappe field names in advance —
ask the app what the options are (see [Offer valid field choices](#offer-valid-field-choices)).

**Create with the user's confirmation, never silently.** Summarise what you are
about to create and get a yes before calling `create`.

## Pick the ledger type first

There are exactly two kinds. Decide which the user wants before anything else.

| Ask yourself | Type | `ledger_type` value |
| --- | --- | --- |
| "Are we watching **one number on one document** change over time?" (a member's weight, a project's % complete, a tank's reading) | **Type 1 — field tracker** | `Track changes to a field` |
| "Are we keeping a **running balance on a record, fed by many transactions**?" (a customer's credit balance fed by invoices and payments) | **Type 2 — balance ledger** | `Track balance from transactions` |

If unsure, ask: *"Do you want to watch a single field change on one record (Type 1),
or keep a running balance that many transactions add to and subtract from (Type 2)?"*

## What to collect

### Type 1 — "Track changes to a field"

Required (these lock once saved — get them right at creation):

- `source_doctype` — the DocType whose records we watch (e.g. `Gym Member`).
- `value_source_mode` — `Field on document` (default) or `Sum across child rows`.
- `tracked_field` — the numeric field to track (Currency / Int / Float).
- `child_table_field` — **only** if `value_source_mode = Sum across child rows`.

Also set at creation (not locked, but natural to ask now):

- `ledger_name` — a human label, e.g. "Member Weight".
- `posting_date_source` — `Document modification time` (default) or
  `Field on source DocType` (then also `posting_date_field`).

Optional, can be added later: `narration_field`, `posting_time_field`,
`dimensions` (up to 5 extra group-by links), `description`.

Both types also have `ledger_mutability`. `Immutable` (the default) blocks
back-dated entries, so balances never need reposting. `Mutable` allows them and
reposts the affected entries in the background. Ask only if the user expects to
enter back-dated data.

### Type 2 — "Track balance from transactions"

Required (these lock once saved):

- `balance_carrier_doctype` — the record that carries the balance (e.g. `Customer`).
- `balance_field` — the numeric field on that record holding the balance.
- At least one **source** (feeder) row in the `sources` table. Each row needs:
  - `source_doctype` — the transaction DocType (e.g. `Sales Invoice`).
  - `source_field` — the numeric amount field on it.
  - `direction` — `ADD` or `DEDUCT`.
  - `carrier_link_field` — the Link field on the transaction that points back to
    the carrier DocType (its `options` must equal `balance_carrier_doctype`).
  - `posting_date_field` — a Date/Datetime field on the transaction.

Add one source row per transaction type (e.g. an `ADD` row for Sales Invoice and a
`DEDUCT` row for Payment Entry). You cannot have two rows with the same
(`source_doctype`, `direction`) pair.

## Offer valid field choices

Do not guess field names. Once you know the `source_doctype` (Type 1) or a feeder's
`source_doctype` (Type 2), call this whitelisted method with the `run_action` tool
and offer the user only the fields it returns:

```
method: custom_ledger.custom_ledger.doctype.ledger_config.ledger_config.get_field_options
args:   { "source_doctype": "<DocType>", "child_table_field": "<optional>" }
```

It returns lists you can present directly:
`tracked_fields`, `amount_fields`, `balance_display_fields`, `child_table_fields`,
`dimension_fields`, `posting_date_fields`, `posting_time_fields`, `narration_fields`.

Match the list to the question — e.g. offer `tracked_fields` for a Type 1
`tracked_field`, `amount_fields` for a Type 2 source's `source_field`,
`balance_display_fields` for `balance_field`, `posting_date_fields` for any posting
date field.

## Create the Ledger Config

When the user confirms, use the `create` tool for **one** `Ledger Config` record.
Set every structural field in the same create call — they become immutable on save,
so a second pass cannot fix them.

Type 1 example payload (adapt field values to the conversation):

```json
{
  "doctype": "Ledger Config",
  "ledger_name": "Member Weight",
  "ledger_type": "Track changes to a field",
  "source_doctype": "Gym Member",
  "value_source_mode": "Field on document",
  "tracked_field": "current_weight",
  "posting_date_source": "Document modification time",
  "is_active": 1
}
```

Type 2 example payload (note the child `sources` rows created inline):

```json
{
  "doctype": "Ledger Config",
  "ledger_name": "Customer Credit",
  "ledger_type": "Track balance from transactions",
  "balance_carrier_doctype": "Customer",
  "balance_field": "credit_balance",
  "is_active": 1,
  "sources": [
    {"source_doctype": "Sales Invoice", "source_field": "grand_total", "direction": "ADD",    "carrier_link_field": "customer", "posting_date_field": "posting_date"},
    {"source_doctype": "Payment Entry", "source_field": "paid_amount", "direction": "DEDUCT", "carrier_link_field": "party",    "posting_date_field": "posting_date"}
  ]
}
```

If `create` raises a validation error (e.g. a non-numeric tracked field, or a
`carrier_link_field` that doesn't point at the carrier DocType), read the message
back to the user in plain language and ask for a corrected choice — do not retry
blindly.

## Show the result

After creation, close the loop so the user sees it working:

1. Tell them a ledger entry is created automatically the next time the tracked
   field changes (Type 1) or a feeder transaction is submitted (Type 2) — nothing
   else to wire up.
2. Use the `read` tool to fetch the newest few `Ledger Entry` records filtered by
   `ledger_config = <the new config's name>` (sorted by `posting_datetime` desc) and
   summarise them, or say "no entries yet — they'll appear as the data changes."
3. Point them to the visuals:
   - **Dashboard:** open the config, click **View → Dashboard** (KPIs, balance
     trend, breakdown, top movers), or go to `/app/ledger-dashboard?config=<name>`.
   - **Entries list:** the **Ledger Entry** list filtered to this config.
   - **Report:** the **Custom Ledger** report (opening/closing balances).

## What not to change later

These fields lock after the first save (the app enforces it): `ledger_type`;
Type 1 `source_doctype`, `value_source_mode`, `child_table_field`, `tracked_field`;
Type 2 `balance_carrier_doctype`, `balance_field`, and each existing source row's
`source_doctype` / `source_field` / `direction` / `carrier_link_field`. If the user
later wants one of these different, they create a **new** Ledger Config rather than
editing the old one. Everything else — `ledger_name`, `is_active`, toggles,
`narration_field`, posting date/time fields, `dimensions`, `description` — stays
editable, and a feeder row can be **deactivated** (not deleted).
