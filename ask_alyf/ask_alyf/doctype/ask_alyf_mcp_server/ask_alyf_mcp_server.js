// Copyright (c) 2026, ALYF GmbH and contributors
// For license information, please see license.txt

frappe.ui.form.on("Ask ALYF MCP Server", {
	refresh(frm) {
		if (!frm.doc.roles?.length) {
			frm.dashboard.set_headline(__("No roles, not visible to any user"), "red");
		}
	},
});
