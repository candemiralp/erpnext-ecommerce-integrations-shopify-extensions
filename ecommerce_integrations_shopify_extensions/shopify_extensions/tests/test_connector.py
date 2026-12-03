# The parts of ecommerce_integrations' Shopify connector this app relies on (connector.py, ADR-002).
# These fail when a connector update removes or renames one of them.

import frappe
from ecommerce_integrations.shopify.doctype.shopify_setting.shopify_setting import setup_custom_fields
from erpnext.selling.doctype.sales_order.sales_order import make_delivery_note
from frappe.tests.utils import FrappeTestCase
from frappe.utils import add_days, nowdate

from ecommerce_integrations_shopify_extensions.shopify_extensions import connector

ITEM = "_Test SHX Item"
CUSTOMER = "_Test SHX Customer"


class TestConnector(FrappeTestCase):
	@classmethod
	def setUpClass(cls):
		super().setUpClass()
		# The connector creates its fields when Shopify Setting is saved enabled; a fresh test site never
		# was. Idempotent (DDL, so it commits).
		setup_custom_fields()

	def test_setting_fields_exist(self):
		meta = frappe.get_meta(connector.SETTING_DOCTYPE)
		missing = [field for field in connector.SETTING_FIELDS if not meta.has_field(field)]

		self.assertEqual(missing, [])

	def test_document_fields_exist(self):
		missing = [
			(doctype, field)
			for doctype, field in connector.DOCUMENT_FIELDS
			if not frappe.get_meta(doctype).has_field(field)
		]

		self.assertEqual(missing, [])

	def test_is_enabled_follows_the_connector(self):
		for value in (0, 1):
			with self.subTest(enable_shopify=value):
				frappe.db.set_single_value(connector.SETTING_DOCTYPE, "enable_shopify", value)

				self.assertEqual(connector.is_enabled(), bool(value))

	def test_delivery_note_made_in_erpnext_keeps_the_shopify_order(self):
		# Story 04 finds the Shopify order of a Delivery Note made in ERPNext (not imported by the connector).
		sales_order = _shopify_sales_order(order_id="5550001", order_number="#1001")

		delivery_note = make_delivery_note(sales_order.name)

		self.assertEqual(delivery_note.get(connector.ORDER_ID_FIELD), "5550001")
		self.assertEqual(delivery_note.get(connector.ORDER_NUMBER_FIELD), "#1001")
		self.assertFalse(delivery_note.get(connector.FULFILLMENT_ID_FIELD))


def _shopify_sales_order(order_id: str, order_number: str):
	company = frappe.get_all("Company", pluck="name", limit=1)[0]
	warehouse = frappe.get_all("Warehouse", {"company": company, "is_group": 0}, pluck="name", limit=1)[0]
	if not frappe.db.exists("Item", ITEM):
		frappe.get_doc(
			{
				"doctype": "Item",
				"item_code": ITEM,
				"item_group": _leaf("Item Group"),
				"stock_uom": "Nos",
				"is_stock_item": 1,
			}
		).insert()
	if not frappe.db.exists("Customer", CUSTOMER):
		frappe.get_doc(
			{"doctype": "Customer", "customer_name": CUSTOMER, "customer_group": _leaf("Customer Group")}
		).insert()

	sales_order = frappe.get_doc(
		{
			"doctype": "Sales Order",
			"company": company,
			"customer": CUSTOMER,
			"transaction_date": nowdate(),
			"delivery_date": add_days(nowdate(), 1),
			connector.ORDER_ID_FIELD: order_id,
			connector.ORDER_NUMBER_FIELD: order_number,
			"items": [{"item_code": ITEM, "qty": 1, "rate": 10, "warehouse": warehouse}],
		}
	).insert()
	sales_order.submit()
	return sales_order


def _leaf(doctype: str) -> str:
	return frappe.get_all(doctype, {"is_group": 0}, pluck="name", limit=1)[0]
