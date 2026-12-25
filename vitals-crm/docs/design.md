# Vitals CRM: design note (2026-12-12)

**Why:** one place for Vitals Drug Store LLC to see stock in hand, sell it, and later feed a B2B WhatsApp bot.

**Chosen approach:** online web app (picked by the owner over a single-computer app).
Built as one Node server with a built-in SQLite database: one dependency set, one process,
one data file to back up. Alternative considered: Next.js on Vercel with hosted Postgres
(more accounts and moving parts for a small team). Needs a host with a persistent disk.

**Scope (from the proposal):** customers/pharmacies, leads and pipeline, reps, interactions,
tasks, segmentation, stock with batch and expiry, suppliers and incoming shipments, orders and
deliveries, invoices, loyalty (points on bulk orders, tiers, expiry, referrals, QR sign-up),
message queue, reports, roles, CSV import, bot API.

**Not possible yet:** sending WhatsApp/SMS/email automatically (no account connected);
connecting an existing external ERP (none named; the app covers stock and purchasing itself);
general-ledger accounting.

**Rules chosen by the builder (editable in Settings):** bulk order = AED 5,000 or more;
1 point per AED 10; 1 point = AED 0.10; points last 12 months; at most 20% of an order paid
with points; VAT 5%.

**Stock rules:** an order reserves units (earliest expiry first); delivery removes them;
cancelling frees them; receiving a shipment adds them; expired stock is never available.

## Added since (2026-12-25)

Recall, licences, scanning, credit limits, quotations and reorder suggestions came later in December; HANDOVER.md describes them.
Choices made in the audit:

- **Dashboard by job.** Only lists with something in them are shown, most urgent first. Everything else is one "All clear" line.
- **Type to search** instead of long drop-downs. One match is taken as the choice; anything else must be picked.
- **Papers follow the goods:** order confirmation, then invoice on dispatch, then credit note on return. The delivery note has no prices.
- **Safe defaults:** returned goods do not go back on sale unless someone ticks that they were checked. A scan must say "adding" or "counting".
- **On a phone** the menu folds away, buttons are at least 44 px high, and tables become cards.
- Money sums live in `public/money.js`, used by both the server and the live total, so the two cannot differ.
