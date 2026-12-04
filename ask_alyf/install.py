import frappe
from frappe import N_

DEFAULT_MCP_SERVERS = [
	{
		"title": "GitHub",
		"description": N_("Issues, pull requests, code and repositories."),
		"instructions": N_(
			"Create a personal access token at https://github.com/settings/personal-access-tokens and paste it here."
		),
		"url": "https://api.githubcopilot.com/mcp/",
		"auth_type": "User Token",
		"auth_header_name": "Authorization",
		"auth_header_template": "Bearer {token}",
	},
	{
		"title": "Gmail",
		"description": N_("Emails, drafts, labels and filters."),
		"instructions": N_("Click Connect and sign in with your Google account."),
		"url": "https://gmailmcp.googleapis.com/mcp/v1",
		"auth_type": "OAuth",
		"auth_header_name": "Authorization",
		"auth_header_template": "Bearer {token}",
		"connected_app": {
			"provider_name": "Gmail MCP",
			"authorization_uri": "https://accounts.google.com/o/oauth2/v2/auth",
			"token_uri": "https://oauth2.googleapis.com/token",
			"scopes": [
				{"scope": "https://www.googleapis.com/auth/gmail.readonly"},
				{"scope": "https://www.googleapis.com/auth/gmail.compose"},
				{"scope": "https://www.googleapis.com/auth/gmail.modify"},
			],
			"query_parameters": [
				{"key": "access_type", "value": "offline"},
				{"key": "prompt", "value": "consent"},
			],
		},
	},
	{
		"title": "Stripe",
		"description": N_("Customers, payments, invoices and subscriptions."),
		"instructions": N_(
			"Create a restricted key with agent access in the Stripe Dashboard under Developers, API keys, and paste it here."
		),
		"url": "https://mcp.stripe.com",
		"auth_type": "User Token",
		"auth_header_name": "Authorization",
		"auth_header_template": "Bearer {token}",
	},
	{
		"title": "Atlassian",
		"description": N_("Jira issues and Confluence pages."),
		"instructions": N_(
			"Enter your Atlassian email, a colon and an API token, for example name@company.com:ATATT… Create the token at https://id.atlassian.com/manage-profile/security/api-tokens."
		),
		"url": "https://mcp.atlassian.com/v2/mcp",
		"auth_type": "User Token",
		"auth_header_name": "Authorization",
		"auth_header_template": "Basic {token_base64}",
	},
]


def create_default_mcp_servers():
	for server in DEFAULT_MCP_SERVERS:
		if frappe.db.exists("Ask ALYF MCP Server", server["title"]):
			continue

		connected_app_name = None
		if "connected_app" in server:
			connected_app = frappe.get_doc({"doctype": "Connected App", **server["connected_app"]})
			connected_app_name = connected_app.insert(ignore_permissions=True).name

		frappe.get_doc(
			{"doctype": "Ask ALYF MCP Server", **server, "connected_app": connected_app_name}
		).insert(ignore_permissions=True)
