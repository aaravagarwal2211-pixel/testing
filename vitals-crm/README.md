# Vitals CRM

Stock, orders, shipments, customers, loyalty and a WhatsApp bot feed for Vitals Drug Store LLC.

## Try it on this computer (made-up sample data)

1. Install **Node 24** or newer from https://nodejs.org (free).
2. Unzip this folder somewhere permanent, and open a terminal **inside it**.
3. Run these, one at a time:

```bash
npm install
```

```bash
npm run demo
```

4. Open http://localhost:3000. Sign in with one of these. The password for each is `demo-password-local`.

| Sign-in | Sees |
|---|---|
| `demo@example.test` | Everything (administrator) |
| `sales@example.test` | Customers, orders, quotations, follow-ups |
| `store@example.test` | Stock, scanning, shipments, orders to send |

Press Ctrl+C in the terminal to stop. The sample data is kept in `data/demo.db`.

## Real use on one computer

Copy `.env.example` to `.env`, fill in `ADMIN_EMAIL` and `ADMIN_PASSWORD` (10 characters or more), then:

```bash
npm start
```

Sign in, then do this first, under **Settings**: company name, address and tax number; the VAT rate; then staff logins; then import medicines and customers.

## Updating from the older version

Put the old database file (`data/vitals.db`) in the same place and start the app. It is upgraded once, and a copy of the
old file is kept beside it with `before-upgrade` in its name.

## Put it online

Any host that runs a Dockerfile **with a persistent disk** works (for example Render, Railway or Fly.io).
Mount the disk at `/data` and set the variables from `.env.example` in the host's dashboard.
Run one instance only: the database is a single file. `/healthz` answers "ok" while the app is well.

A host without a persistent disk (including plain Vercel) would lose the data on every restart.

## Backups

A copy is made every day into a `backups` folder beside the database, and the last 14 are kept. These are on the **same disk**, so
also use **Settings > Download a backup** regularly and keep the file somewhere else. It holds all customer details: treat it as confidential.

To restore: stop the app, move `vitals.db`, `vitals.db-wal` and `vitals.db-shm` out of the data folder, put the backup in as `vitals.db`, and start the app.
Everyone signs in again.

## Signing in

Each person can change their password and turn on two-step sign-in under **My account**. An administrator can
reset a forgotten password or a lost phone from **Settings**. If the only administrator loses their phone, use a backup code.

## WhatsApp bot feed

Send `Authorization: Bearer <BOT_API_KEY>` with every request.

- `GET /api/bot/products?q=para` returns name, composition, strength, form, pack, `price_aed`, `vat_pct` and `available_units`.
  Prices are before VAT. **`price_aed` is `null` when no price is set: the bot must say "ask us", never "free".**
  Medicines no longer sold are left out. Expired, recalled and reserved units are not counted.
- `POST /api/bot/enquiry` with `{"phone", "name", "message", "order_request"}` logs the enquiry,
  creates a lead for an unknown number and, for an order request, a task for the representative.
  It never changes stock.

## Not included yet

- Automatic WhatsApp, SMS or email sending. Messages are queued for staff to send.
- A link to a separate ERP or accounts system, and official UAE e-invoicing.

## Tests

```bash
npm test
```

`test/browser/walk.cjs` goes through every main task in a real browser; its first lines say how to run it.
