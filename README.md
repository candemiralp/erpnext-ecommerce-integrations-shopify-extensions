# Ecommerce Integrations Shopify Extensions

An open-source Frappe app for **ERPNext** that fills the gaps in the Shopify connector of
[ecommerce_integrations](https://github.com/frappe/ecommerce_integrations). That connector brings Shopify
orders, paid invoices and fulfillments into ERPNext and sends items and stock back. After that, nothing returns
to Shopify, and refunds and payouts never reach the books. This app adds those flows, next to the connector and
without changing it.

## Features

Under construction; each feature arrives behind its own setting, off by default.

- **Fulfillment and tracking to Shopify** from labels made in ERPNext (with the
  [Shipping Integrations](https://github.com/candemiralp/erpnext-shipping-integrations) app), so Shopify
  emails the customer the tracking link.
- **Delivery updates** to the Shopify order as the parcel moves.
- **Refunds** made in Shopify become credit notes and refund payments; restocked items go back into stock.
- **Return labels** for returns approved in Shopify.
- **Shopify Payments payouts and fees** booked against the bank.
- **Customer data requests** and retention for Shopify customers.

## Boundaries

- Requires ERPNext and ecommerce_integrations (`version-15`). The connector is extended, never edited: this app
  reads its settings, reuses its custom fields and writes to its Ecommerce Integration Log.
- Shipping Integrations is optional. Labels and tracking arrive through its event hook; without it the shipping
  features simply never run.
- Only Shopify gaps belong here. Marketplaces live in their own app.

Design decisions: [docs/decisions.md](docs/decisions.md).

## Requirements

Frappe / ERPNext v15 with ecommerce_integrations `version-15`, its Shopify connector set up and enabled.

## Installation

```bash
cd $PATH_TO_YOUR_BENCH
bench get-app --branch version-15 https://github.com/frappe/erpnext
bench get-app --branch version-15 https://github.com/frappe/ecommerce_integrations
bench get-app https://github.com/candemiralp/erpnext-ecommerce-integrations-shopify-extensions --branch main
bench --site $SITE install-app ecommerce_integrations
bench --site $SITE install-app ecommerce_integrations_shopify_extensions
```

## Documentation

1. [Settings](docs/usage/01-settings.md)

## Development

Tests run on a site with `allow_tests` on and ERPNext's test setup data:

```bash
bench --site $TEST_SITE execute erpnext.setup.utils.before_tests   # once, on a fresh site
bench --site $TEST_SITE run-tests --app ecommerce_integrations_shopify_extensions
```

This app uses `pre-commit` (ruff, ruff-format, Frappe semgrep rules, prettier, eslint):

```bash
cd apps/ecommerce_integrations_shopify_extensions
pre-commit install
```

CI: **CI** installs the app on a version-15 bench with ERPNext and ecommerce_integrations and runs the tests on
every push to `main` and on pull requests; **Linters** runs pre-commit, the Frappe semgrep rules and pip-audit on
pull requests.

## License

MIT
