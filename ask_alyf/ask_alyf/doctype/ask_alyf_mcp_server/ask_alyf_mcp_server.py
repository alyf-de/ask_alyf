# Copyright (c) 2026, ALYF GmbH and contributors
# For license information, please see license.txt

# import frappe
from frappe.model.document import Document


class AskALYFMCPServer(Document):
	# begin: auto-generated types
	# This code is auto-generated. Do not modify anything in this block.

	from typing import TYPE_CHECKING

	if TYPE_CHECKING:
		from frappe.core.doctype.has_role.has_role import HasRole
		from frappe.types import DF

		auth_header_name: DF.Data | None
		auth_header_template: DF.Data | None
		auth_type: DF.Literal["User Token", "OAuth", "Shared Token", "None"]
		connected_app: DF.Link | None
		description: DF.SmallText | None
		instructions: DF.SmallText | None
		roles: DF.Table[HasRole]
		shared_token: DF.Password | None
		title: DF.Data
		url: DF.Data
	# end: auto-generated types

	_DOCTYPE_NAME = "Ask ALYF MCP Server"
