
frappe.ui.form.on("Milk Blend", {

    refresh(frm) {
        if (frm.doc.docstatus === 0) {
            calculate_blend_shares(frm);
        }
    }

});


frappe.ui.form.on("Milk Blend Line", {

    volume_liters(frm, cdt, cdn) {
        calculate_blend_shares(frm);
    },

    lines_add(frm, cdt, cdn) {
        calculate_blend_shares(frm);
    },

    lines_remove(frm, cdt, cdn) {
        calculate_blend_shares(frm);
    }

});


function calculate_blend_shares(frm) {

    if (frm.doc.docstatus !== 0) {
        return;
    }

    const lines = frm.doc.lines || [];

    // Check for invalid volumes
    const has_invalid_volume = lines.some(function(row) {
        return flt(row.volume_liters, 2) <= 0;
    });

    // Reset calculated values when a volume is invalid
    if (has_invalid_volume) {

        lines.forEach(function(row) {
            row.share_pct = 0;
        });

        frm.set_value("total_volume_l", 0);
        frm.refresh_field("lines");

        return;
    }

    let total = 0;

    // Calculate the total milk volume
    lines.forEach(function(row) {
        total += flt(row.volume_liters, 2);
    });

    total = flt(total, 2);

    // Calculate the percentage of each source batch
    lines.forEach(function(row) {

        let volume = flt(row.volume_liters, 2);

        let share = total > 0
            ? (volume / total) * 100
            : 0;

        row.share_pct = flt(share, 2);

    });

    // Update the total volume
    frm.set_value("total_volume_l", total);

    // Refresh the child table
    frm.refresh_field("lines");

}
