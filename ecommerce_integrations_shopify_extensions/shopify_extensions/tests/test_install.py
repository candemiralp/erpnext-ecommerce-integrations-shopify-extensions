from unittest.mock import patch

import frappe
from frappe.custom.doctype.custom_field.custom_field import delete_custom_fields
from frappe.tests.utils import FrappeTestCase

from ecommerce_integrations_shopify_extensions import install

# A Section Break has no DB column, so applying it causes no DDL (and no implicit commit).
TEST_FIELDS = {
	"Delivery Note": [
		{
			"fieldname": "shx_scaffold_test",
			"fieldtype": "Section Break",
			"label": "Scaffold Test",
			"insert_after": "title",
		}
	]
}


class TestApp(FrappeTestCase):
	def test_installed(self):
		self.assertIn("ecommerce_integrations_shopify_extensions", frappe.get_installed_apps())
		self.assertTrue(frappe.db.exists("Module Def", "Shopify Extensions"))

	def test_depends_only_on_erpnext_and_the_connector(self):
		self.assertEqual(
			frappe.get_hooks("required_apps", app_name="ecommerce_integrations_shopify_extensions"),
			["erpnext", "ecommerce_integrations"],
		)


class TestEnsureCustomFields(FrappeTestCase):
	def test_twice_creates_each_field_once_with_the_module(self):
		self.addCleanup(delete_custom_fields, TEST_FIELDS)

		with patch.object(install, "CUSTOM_FIELDS", TEST_FIELDS):
			install.ensure_custom_fields()
			install.ensure_custom_fields()

		fields = frappe.get_all(
			"Custom Field", {"dt": "Delivery Note", "fieldname": "shx_scaffold_test"}, ["module"]
		)
		self.assertEqual(fields, [{"module": install.MODULE}])

	def test_runs_with_the_real_definitions(self):
		install.ensure_custom_fields()
		install.ensure_custom_fields()
