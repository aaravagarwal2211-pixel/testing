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
