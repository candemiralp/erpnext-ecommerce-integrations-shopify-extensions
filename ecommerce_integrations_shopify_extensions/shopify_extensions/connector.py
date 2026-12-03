# What this app relies on in ecommerce_integrations' Shopify connector (version-15; ADR-002).
# The connector is extended, never edited: read its settings, reuse its custom fields, never write them.
# tests/test_connector.py fails when a connector update removes or renames anything listed here.

import frappe

SETTING_DOCTYPE = "Shopify Setting"

# Shopify Setting fields read by this app's features.
SETTING_FIELDS = (
	"enable_shopify",
	"shopify_url",
	"password",
	"shared_secret",
	"company",
	"cash_bank_account",
	"cost_center",
	"warehouse",
	"shopify_warehouse_mapping",
	"sync_delivery_note",
	"sync_sales_invoice",
	"add_shipping_as_item",
	"shipping_item",
	"default_shipping_charges_account",
	"taxes",
)

# The connector's custom fields on documents, as (DocType, fieldname). It creates them only when Shopify
# Setting is saved with the connector enabled (`setup_custom_fields`), so they exist wherever it runs.
ORDER_ID_FIELD = "shopify_order_id"
ORDER_NUMBER_FIELD = "shopify_order_number"
FULFILLMENT_ID_FIELD = "shopify_fulfillment_id"
CUSTOMER_ID_FIELD = "shopify_customer_id"
DOCUMENT_FIELDS = (
	("Sales Order", ORDER_ID_FIELD),
	("Sales Order", ORDER_NUMBER_FIELD),
	("Delivery Note", ORDER_ID_FIELD),
	("Delivery Note", ORDER_NUMBER_FIELD),
	("Delivery Note", FULFILLMENT_ID_FIELD),
	("Sales Invoice", ORDER_ID_FIELD),
	("Sales Invoice", ORDER_NUMBER_FIELD),
	("Customer", CUSTOMER_ID_FIELD),
)


def is_enabled() -> bool:
	"""Whether the connector is switched on (its `is_enabled()`), without loading its controller."""
	return bool(frappe.db.get_single_value(SETTING_DOCTYPE, "enable_shopify"))
