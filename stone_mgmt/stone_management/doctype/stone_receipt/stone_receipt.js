frappe.ui.form.on("Stone Receipt", {

    // ── Setup ──────────────────────────────────────────────────
    setup(frm) {
        frm.set_query("supplier", () => ({ filters: { disabled: 0 } }));
        frm.set_query("customer", () => ({ filters: { disabled: 0 } }));
    },

    refresh(frm) {
        toggle_fields(frm);
    },

    // ── Field change handlers ──────────────────────────────────
    receipt_type(frm) {
        toggle_fields(frm);
        frm.set_value("supplier", null);
        frm.set_value("customer", null);
    },

    purpose(frm) {
        toggle_fields(frm);
    },

    total_blocks(frm) {
        if (!frm.doc.total_blocks || frm.doc.total_blocks <= 0) return;

        const current_rows = (frm.doc.blocks || []).length;
        const target = parseInt(frm.doc.total_blocks);

        if (current_rows === target) return;

        frappe.confirm(
            __("Auto-generate {0} block row(s)? Existing rows will be preserved or trimmed.", [target]),
            () => auto_generate_rows(frm, target)
        );
    },

    actual_total_quantity(frm) {
        calculate_all(frm);
    },

    total_truck_weight(frm) {
        frm.set_value("actual_total_quantity", frm.doc.total_truck_weight);
        calculate_all(frm);
    },

    rate_per_tonne(frm) {
        calculate_purchase_value(frm);
    },

    freight_amount(frm) {
        calculate_purchase_value(frm);
    },

    royalty_amount(frm) {
        calculate_purchase_value(frm);
    },
});

// Child table events
frappe.ui.form.on("Stone Receipt Block", {
    length(frm, cdt, cdn) { calc_row(frm, cdt, cdn); },
    width(frm, cdt, cdn)  { calc_row(frm, cdt, cdn); },
    height(frm, cdt, cdn) { calc_row(frm, cdt, cdn); },
});

// ── Helpers ─────────────────────────────────────────────────────

function toggle_fields(frm) {
    console.log("receipt_type:", frm.doc.receipt_type);
    const is_own = frm.doc.receipt_type === "Own Purchase";
    const is_residence = frm.doc.purpose === "Residence";

    frm.toggle_display("supplier", is_own);
    frm.toggle_display("customer", !is_own);

    frm.toggle_display("rate_per_tonne",   is_own);
    frm.toggle_display("freight_amount",   is_own && !is_residence);
    frm.toggle_display("royalty_amount",   is_own && !is_residence);
    frm.toggle_display("total_purchase_value", is_own);
    frm.toggle_display("section_break_finance", is_own);

    frm.toggle_reqd("supplier", is_own);
    frm.toggle_reqd("customer", !is_own);
    frm.toggle_reqd("rate_per_tonne", is_own);

    // Filter purpose options by receipt type
    if (is_own) {
        frm.set_df_property("purpose", "options",
            "\nTrading\nProduction\nResidence");
    } else if (frm.doc.receipt_type === "Job Work") {
        frm.set_df_property("purpose", "options",
            "\nJob Dressing\nJob Cutting\nJob Polishing");
        // Clear purpose if it was set to an Own Purchase value
        const own_purposes = ["Trading", "Production", "Residence"];
        if (own_purposes.includes(frm.doc.purpose)) {
            frm.set_value("purpose", "");
        }
    } else {
        // No receipt type selected yet — show all 6 options
        frm.set_df_property("purpose", "options",
            "\nTrading\nProduction\nResidence\nJob Dressing\nJob Cutting\nJob Polishing");
    }
}

function auto_generate_rows(frm, target) {
    // Preserve existing rows
    const existing = frm.doc.blocks || [];

    // Add missing rows
    while (frm.doc.blocks.length < target) {
        let seq = frm.doc.blocks.length + 1;
        let row = frappe.model.add_child(frm.doc, "Stone Receipt Block", "blocks");
        frappe.model.set_value(row.doctype, row.name, "block_sequence", seq);
    }

    // Remove extra rows (from the end)
    while (frm.doc.blocks.length > target) {
        frm.doc.blocks.pop();
    }

    frm.refresh_field("blocks");
}

function calc_row(frm, cdt, cdn) {
    const row = locals[cdt][cdn];
    // inches → cubic feet
    const qty = (flt(row.length) * flt(row.width) * flt(row.height)) / 1728;
    frappe.model.set_value(cdt, cdn, "calculated_quantity", qty);
    calculate_all(frm);
}

function calculate_all(frm) {
    const blocks = frm.doc.blocks || [];
    const total_calc = blocks.reduce((s, b) => s + flt(b.calculated_quantity), 0);
    frm.set_value("total_calculated_volume", total_calc);

    const actual_qty = flt(frm.doc.actual_total_quantity);
    const total_truck_wt = flt(frm.doc.total_truck_weight);

    let total_adj = 0;
    blocks.forEach(block => {
        let adj = (actual_qty && total_calc)
            ? (flt(block.calculated_quantity) / total_calc) * actual_qty
            : flt(block.calculated_quantity);
        frappe.model.set_value("Stone Receipt Block", block.name, "adjusted_quantity", adj);
        total_adj += adj;
    });

    // Weight allocation
    if (total_truck_wt && total_adj) {
        blocks.forEach(block => {
            const wt = (flt(block.adjusted_quantity) / total_adj) * total_truck_wt;
            frappe.model.set_value("Stone Receipt Block", block.name, "weight", wt);
        });
    }

    if (actual_qty) {
        frm.set_value("difference_to_adjust", actual_qty - total_calc);
    }

    frm.refresh_field("blocks");
    calculate_purchase_value(frm);
}

function calculate_purchase_value(frm) {
    if (frm.doc.receipt_type !== "Own Purchase") return;
    const val = (flt(frm.doc.total_truck_weight) * flt(frm.doc.rate_per_tonne))
              + flt(frm.doc.freight_amount)
              + flt(frm.doc.royalty_amount);
    frm.set_value("total_purchase_value", val);
}

function flt(val) {
    return parseFloat(val) || 0;
}