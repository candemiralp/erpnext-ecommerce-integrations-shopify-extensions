# Copyright (c) 2026, Can Demiralp and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document

from ecommerce_integrations_shopify_extensions.shopify_extensions import connector


class ShopifyExtensionsSettings(Document):
	def validate(self):
		if self.enabled and not connector.is_enabled():
			frappe.throw(
				_("Enable the Shopify connector first ({0}).").format(
					frappe.utils.get_link_to_form(connector.SETTING_DOCTYPE, connector.SETTING_DOCTYPE)
				)
			)
