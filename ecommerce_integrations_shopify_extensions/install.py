from frappe.custom.doctype.custom_field.custom_field import create_custom_fields

from ecommerce_integrations_shopify_extensions.setup.custom_fields import CUSTOM_FIELDS

MODULE = "Shopify Extensions"  # custom fields carry it, so uninstalling the app removes them


def after_install():
	ensure_custom_fields()


def after_migrate():
	ensure_custom_fields()


def ensure_custom_fields():
	"""Create or update this app's custom fields. Idempotent."""
	fields = {
		doctype: [{**field, "module": MODULE} for field in doctype_fields]
		for doctype, doctype_fields in CUSTOM_FIELDS.items()
	}
	create_custom_fields(fields, update=True)
