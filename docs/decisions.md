# Decisions (ADR log)

Versions this app is built and tested against: frappe 15.129.0, erpnext 15.128.0, ecommerce_integrations 1.20.3
(branch `version-15`, commit `3dc8eb8`, 2026-10-08), Python 3.11.

## ADR-001 — App boundary and extension points (story 01, 2026-12-03)

**Context.** ecommerce_integrations' Shopify connector syncs orders, paid invoices, fulfillments (as Delivery
Notes) and cancellations from Shopify to ERPNext, and items and stock the other way. Nothing goes back to
Shopify after an order is shipped, refunded or paid out. marketplace_integrations is for marketplaces only, so
these gaps get their own app.

**Decision.**
- `required_apps = ["erpnext", "ecommerce_integrations"]`, nothing else. The connector is **extended, never
  forked or edited**: this app reads its Shopify Setting, reuses its custom fields and logs to its Ecommerce
  Integration Log. It never writes the connector's settings.
- Everything the app relies on in the connector is listed in `shopify_extensions/connector.py`; 
  `tests/test_connector.py` fails when a connector update removes or renames any of it.
- shipping_integrations is **optional**. Labels and tracking reach this app through its
  `shipping_event_handlers` hook, which only that app reads. Its documented public API (Returns API,
  `DeliverLater`) is reached only through one module, imported lazily after an installed-app check (stories
  05, 08). It is never a required app.
- Module **Shopify Extensions** (package `shopify_extensions/`). Settings: **Shopify Extensions Settings**
  (single; System Manager writes, Accounts Manager reads). Its master switch needs the connector to be enabled.
  Each feature adds its own setting, off by default.
- Custom fields on core DocTypes use the prefix `shx_`, defined in `setup/custom_fields.py`, applied with
  `create_custom_fields(..., update=True)` from `after_install` and `after_migrate`. They carry the module, so
  uninstalling the app removes them.
- New Shopify calls use the GraphQL Admin API (story 02); the connector's REST client (pinned to `2024-01`) is
  never used.

**Consequences.** Connector updates arrive untouched; a breaking one shows up as a failing `test_connector`.
The scaffold's module (`Ecommerce Integrations Shopify Extensions`) was renamed to `Shopify Extensions` on the
existing dev and test sites (Module Def rename in the database); fresh installs get it from `modules.txt`.

## ADR-002 — What the connector does, and what the stories rely on (story 01, 2026-12-03)

Read in the installed connector (`ecommerce_integrations/shopify/`), and checked by `tests/test_connector.py`.

1. **Shopify Setting** (`shopify_setting.py`). `is_enabled()` is just `enable_shopify`. Fields this app reads:
   `shopify_url` (saved without `https://`), `password` (Admin API access token, Password field),
   `shared_secret` (webhook HMAC secret, plain Data), `company`, `cash_bank_account`, `cost_center`,
   `warehouse`, `shopify_warehouse_mapping` (Shopify location → warehouse), `sync_delivery_note`,
   `sync_sales_invoice`, `add_shipping_as_item`, `shipping_item`, `default_shipping_charges_account`, `taxes`
   (Shopify tax title → account). `connector.is_enabled()` reads `enable_shopify` from the database instead of
   loading the controller.

2. **Custom fields.** Created by `setup_custom_fields()`, which runs only when Shopify Setting is saved with the
   connector **enabled** (they don't exist on a site where it never was; tests call it themselves). Data or
   Small Text, read-only, not `no_copy`:
   - Sales Order, Delivery Note, Sales Invoice: `shopify_order_id`, `shopify_order_number`,
     `shopify_order_status`; Delivery Note also `shopify_fulfillment_id`.
   - Customer `shopify_customer_id`, Address `shopify_address_id`, Supplier `shopify_supplier_id`, Sales Order
     Item `shopify_item_discount`, Item `shopify_selling_rate`.

   **A Delivery Note made in ERPNext from a Shopify Sales Order (`make_delivery_note`) keeps
   `shopify_order_id` and `shopify_order_number`**, because the mapper copies same-named fields that aren't
   `no_copy`. `shopify_fulfillment_id` stays empty. Story 04 therefore finds the Shopify order on the Delivery
   Note itself. Checked by `test_delivery_note_made_in_erpnext_keeps_the_shopify_order`.

3. **Line items.** The Shopify `line_item.id` is **not stored** anywhere. `get_item_code(line)` maps a line to
   an ERPNext item through **Ecommerce Item** (`product_id` + `variant_id`, else SKU). Line `rate` = price
   minus the line's discount allocations per unit (minus the line's taxes per unit too when the order has
   `taxes_included`); `shopify_item_discount` keeps the discount per unit. Fully discounted lines are
   `is_free_item`. Lines of products missing in Shopify make the whole order fail. Consequence for stories 04,
   06 and 07: Shopify lines and ERPNext lines are matched **by item code (via Ecommerce Item) and quantity**.

4. **Taxes and shipping.** Every Shopify tax line of every item becomes its own **Actual** tax row
   (`dont_recompute_tax = 1`, account from the `taxes` table, else `default_sales_tax_account`), optionally
   merged per account (`consolidate_taxes`). Shipping lines become either an extra item row
   (`add_shipping_as_item` + `shipping_item`) or an Actual row on the shipping account; their taxes are
   Actual rows as well. Consequence for story 06: because the rows are **Actual amounts**, a credit note made
   with `make_sales_return` copies the full order taxes; a partial refund must set each tax row from the
   refund's own `total_tax` amounts, not rely on ERPNext recomputing them.

5. **Invoices and cancellations.** `orders/paid` → `prepare_sales_invoice`: when `sync_sales_invoice` is on,
   the order isn't billed yet and no invoice carries the order ID, it makes a Sales Invoice from the Sales
   Order (posting date = order date), submits it, and books a **Payment Entry** for the full amount to
   `cash_bank_account`. Story 09 treats that account as the Shopify **clearing** account. `orders/cancelled` →
   `cancel_order`: cancels the Sales Order only when it has no invoice and no Delivery Note; otherwise it only
   writes `shopify_order_status`. Money for cancelled, invoiced orders is therefore left to story 06's refund.

6. **Webhooks.** Its endpoint is `ecommerce_integrations.shopify.connection.store_request_data` (HMAC with
   `shared_secret`), topics `orders/create`, `orders/paid`, `orders/fulfilled`, `orders/partially_fulfilled`,
   `orders/cancelled`. Shopify Setting `validate` registers them when the connector is enabled with an empty
   webhook table, and unregisters on disable. **`register_webhooks` first deletes every webhook whose address
   contains this site's domain**, so it also deletes this app's webhooks: when the connector is enabled again
   (or its webhook table is cleared) and when it is disabled. Story 03 re-registers after Shopify Setting is
   saved and checks daily. The Ecommerce Integration Log's **Retry** only re-runs methods starting with
   `ecommerce_integrations.` (with the dot), so this app needs its own retry (story 02).

7. **Delivery Notes from Shopify.** `orders/fulfilled` → `create_delivery_note` (only with `sync_delivery_note`
   on) makes one Delivery Note per Shopify fulfillment and skips a fulfillment whose ID is already on a
   Delivery Note (`shopify_fulfillment_id`). Story 04 writes that field, and warns to turn `sync_delivery_note`
   off when labels are made in ERPNext.
