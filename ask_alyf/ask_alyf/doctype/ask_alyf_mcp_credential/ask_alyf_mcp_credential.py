# Copyright (c) 2026, ALYF GmbH and contributors
# For license information, please see license.txt

# import frappe
from frappe.model.document import Document

from ask_alyf.ask_alyf.tools import get_servers_with_user_token


class AskALYFMCPCredential(Document):
	# begin: auto-generated types
	# This code is auto-generated. Do not modify anything in this block.

	from typing import TYPE_CHECKING

	if TYPE_CHECKING:
		from frappe.types import DF

		auth_type: DF.Literal["User Token", "OAuth"]
		parent: DF.Data
		parentfield: DF.Data
		parenttype: DF.Data
		server: DF.Link | None
		token: DF.Password | None
	# end: auto-generated types

	_DOCTYPE_NAME = "Ask ALYF MCP Credential"

	@property
	def connected(self):
		return self.server in get_servers_with_user_token(self.parent)
