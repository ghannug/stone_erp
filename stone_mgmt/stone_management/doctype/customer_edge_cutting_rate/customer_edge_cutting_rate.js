frappe.ui.form.on("Customer Edge Cutting Rate", {

    refresh(frm) {
        if (frm.doc.customer) {
            load_current_edge_rates(frm);
        }
    },

    customer(frm) {
        if (frm.doc.customer) {
            load_current_edge_rates(frm);
        }
    },
});

function load_current_edge_rates(frm) {
    frappe.call({
        method: "stone_mgmt.stone_management.doctype"
               + ".customer_edge_cutting_rate.customer_edge_cutting_rate"
               + ".get_current_edge_cutting_rate",
        args: { customer: frm.doc.customer, quality: "" },
        callback() {}  // placeholder — full history loaded below
    });

    // Load all rates via raw query through report or list
    frappe.db.get_list("Customer Edge Cutting Rate", {
        filters: { customer: frm.doc.customer },
        fields: ["name", "effective_from"],
        order_by: "effective_from desc",
        limit: 1
    }).then(list => {
        if (!list.length) {
            frm.set_intro(
                __("No existing edge cutting rates for this customer."),
                "blue"
            );
            return;
        }
        // Show latest rate document info
        frappe.db.get_doc("Customer Edge Cutting Rate", list[0].name)
            .then(doc => {
                let rows = doc.rates.map(r => `
                    <tr>
                        <td>${r.quality}</td>
                        <td>${frappe.format(r.tiling_rate,
                             {fieldtype:"Currency"})}</td>
                    </tr>`
                ).join("");

                frm.set_intro(`
                    <p><strong>${__("Current Rates")} 
                    (${__("Effective From")}: ${doc.effective_from})</strong></p>
                    <table class="table table-bordered table-condensed"
                           style="font-size:12px">
                        <thead>
                            <tr>
                                <th>${__("Quality")}</th>
                                <th>${__("Tiling Rate (/Rft)")}</th>
                            </tr>
                        </thead>
                        <tbody>${rows}</tbody>
                    </table>`, "green");
            });
    });
}