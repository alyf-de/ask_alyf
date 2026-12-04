# Copyright (c) 2026, ALYF GmbH and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document

from ask_alyf.ask_alyf.tools import USER_AUTH_TYPES, get_allowed_mcp_servers


class AskALYFMCPSettings(Document):
	# begin: auto-generated types
	# This code is auto-generated. Do not modify anything in this block.

	from typing import TYPE_CHECKING

	if TYPE_CHECKING:
		from frappe.types import DF

		from ask_alyf.ask_alyf.doctype.ask_alyf_mcp_credential.ask_alyf_mcp_credential import (
			AskALYFMCPCredential,
		)

		credentials: DF.Table[AskALYFMCPCredential]
	# end: auto-generated types

	_DOCTYPE_NAME = "Ask ALYF MCP Settings"

	def autoname(self):
		self.name = frappe.session.user

	def onload(self):
		servers = [row.server for row in self.credentials]
		instructions = frappe.get_all(
			"Ask ALYF MCP Server",
			filters={"name": ["in", servers], "instructions": ["is", "set"]},
			fields=["name", "instructions"],
			order_by="name",
		)
		for server in instructions:
			server.instructions = _(server.instructions)
		self.set_onload("instructions", instructions)

	def validate(self):
		self.sync_credentials()

	def sync_credentials(self):
		user_servers = {
			server.name: server.auth_type
			for server in get_allowed_mcp_servers(self.name)
			if server.auth_type in USER_AUTH_TYPES
		}
		self.set("credentials", [row for row in self.credentials if row.server in user_servers])
		for server in sorted(user_servers.keys() - {row.server for row in self.credentials}):
			self.append("credentials", {"server": server, "auth_type": user_servers[server]})
