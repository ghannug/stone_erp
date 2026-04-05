frappe.ui.form.on("Customer Sawing Rate", {

    refresh(frm) {
        if (frm.doc.customer) {
            load_current_rates(frm);
        }
    },

    customer(frm) {
        if (frm.doc.customer) {
            load_current_rates(frm);
        }
    },
});

frappe.ui.form.on("Customer Sawing Rate Item", {
    quality(frm, cdt, cdn) {
        show_current_rate_for_row(frm, cdt, cdn);
    },
    machine(frm, cdt, cdn) {
        show_current_rate_for_row(frm, cdt, cdn);
    },
});

function load_current_rates(frm) {
    frappe.call({
        method: "stone_mgmt.stone_management.doctype"
               + ".customer_sawing_rate.customer_sawing_rate"
               + ".get_all_current_rates_for_customer",
        args: { customer: frm.doc.customer },
        callback(r) {
            if (!r.message || !r.message.length) {
                frm.set_intro(
                    __("No existing rates found for this customer. "
                     + "This will be the first rate entry."),
                    "blue"
                );
                return;
            }
            // Build HTML table of current rates
            let rows = r.message.map(d => `
                <tr>
                    <td>${d.quality}</td>
                    <td>${d.machine}</td>
                    <td>${fmt_money(d.toda_rate)}</td>
                    <td>${fmt_money(d.peta_rate)}</td>
                    <td>${fmt_money(d.center_rate)}</td>
                    <td>${fmt_money(d.tc_rate)}</td>
                    <td>${fmt_money(d.pc_rate)}</td>
                    <td>${d.effective_from}</td>
                </tr>`
            ).join("");

            let html = `
                <p><strong>${__("Current Rates for")} ${frm.doc.customer}</strong></p>
                <table class="table table-bordered table-condensed" style="font-size:12px">
                    <thead>
                        <tr>
                            <th>${__("Quality")}</th>
                            <th>${__("Machine")}</th>
                            <th>${__("Toda")}</th>
                            <th>${__("Peta")}</th>
                            <th>${__("Center")}</th>
                            <th>${__("TC")}</th>
                            <th>${__("PC")}</th>
                            <th>${__("Effective From")}</th>
                        </tr>
                    </thead>
                    <tbody>${rows}</tbody>
                </table>`;

            frm.set_intro(html, "green");
        }
    });
}

function show_current_rate_for_row(frm, cdt, cdn) {
    const row = locals[cdt][cdn];
    if (!frm.doc.customer || !row.quality || !row.machine) return;

    frappe.call({
        method: "stone_mgmt.stone_management.doctype"
               + ".customer_sawing_rate.customer_sawing_rate"
               + ".get_current_sawing_rates",
        args: {
            customer: frm.doc.customer,
            quality:  row.quality,
            machine:  row.machine
        },
        callback(r) {
            if (r.message) {
                const d = r.message;
                frappe.show_alert({
                    message: __(
                        "Current rates — Toda: {0} | Peta: {1} | "
                        + "Center: {2} | TC: {3} | PC: {4} (since {5})",
                        [d.toda_rate, d.peta_rate, d.center_rate,
                         d.tc_rate, d.pc_rate, d.effective_from]
                    ),
                    indicator: "blue"
                }, 8);
            }
        }
    });
}

function fmt_money(val) {
    return val ? frappe.format(val, { fieldtype: "Currency" }) : "—";
}