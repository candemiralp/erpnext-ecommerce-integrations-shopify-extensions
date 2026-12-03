# Copyright (c) 2026, Can Demiralp and contributors
# For license information, please see license.txt

import frappe
from frappe.tests.utils import FrappeTestCase

from ecommerce_integrations_shopify_extensions.shopify_extensions import connector


class TestShopifyExtensionsSettings(FrappeTestCase):
	def _connector(self, enabled: int):
		# Directly in the DB: saving Shopify Setting enabled would register webhooks at Shopify.
		frappe.db.set_single_value(connector.SETTING_DOCTYPE, "enable_shopify", enabled)

	def test_needs_the_connector(self):
		self._connector(0)
		settings = frappe.get_single("Shopify Extensions Settings")
		settings.enabled = 1

		with self.assertRaisesRegex(frappe.ValidationError, "Enable the Shopify connector first"):
			settings.save()

	def test_enables_with_the_connector_on(self):
		self._connector(1)
		settings = frappe.get_single("Shopify Extensions Settings")
		settings.enabled = 1

		settings.save()

		self.assertEqual(frappe.db.get_single_value("Shopify Extensions Settings", "enabled"), 1)

	def test_off_saves_without_the_connector(self):
		self._connector(0)
		settings = frappe.get_single("Shopify Extensions Settings")
		settings.enabled = 0

		settings.save()
