# Design note: change the billing table

The `invoices` table stores one row per invoice. We change it so the tax
is stored per line item instead of once per invoice.

- Add a `tax_cents` column to the `invoice_lines` table.
- Recompute every existing invoice total from its lines.
- Customers see the new totals on their next invoice.
- The old `tax_cents` column on `invoices` is dropped after the move.
