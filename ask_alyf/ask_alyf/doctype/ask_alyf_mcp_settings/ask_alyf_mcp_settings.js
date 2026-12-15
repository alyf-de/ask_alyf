// Copyright (c) 2026, ALYF GmbH and contributors
// For license information, please see license.txt

frappe.ui.form.on("Ask ALYF MCP Settings", {
	refresh(frm) {
		frm.set_df_property("credentials", "cannot_add_rows", 1);
		frm.set_df_property("credentials", "cannot_delete_rows", 1);

		const instructions = frm.doc.__onload.instructions.map((server) => {
			const name = frappe.utils.escape_html(server.name);
			const text = frappe.utils.escape_html(server.instructions).replace(/\n/g, "<br>");
			return `<p class="text-muted small"><b>${name}</b>: ${text}</p>`;
		});
		frm.get_field("connection_instructions").$wrapper.html(instructions.join(""));

		frm.add_custom_button(__("Test connections"), async () => {
			const response = await frappe.call({
				method: "ask_alyf.api.test_mcp_connections",
				freeze: true,
				freeze_message: __("Testing connections..."),
			});
			const lines = response.message.map((result) => {
				const server = frappe.utils.escape_html(result.server);
				const detail = frappe.utils.escape_html(String(result.detail));
				return result.ok
					? __("{0}: works, {1} tools", [server, detail])
					: __("{0}: failed, {1}", [server, detail]);
			});
			frappe.msgprint(lines.join("<br>") || __("No tokens stored."), __("Test connections"));
		});
	},
});

frappe.ui.form.on("Ask ALYF MCP Credential", {
	async connect(frm, cdt, cdn) {
		const flow = await frappe.call({
			method: "ask_alyf.api.connect_mcp_server",
			args: { server: locals[cdt][cdn].server },
		});
		window.location.href = flow.message;
	},

	async disconnect(frm, cdt, cdn) {
		await frappe.call({
			method: "ask_alyf.api.disconnect_mcp_server",
			args: { server: locals[cdt][cdn].server },
		});
		frm.reload_doc();
	},
});
