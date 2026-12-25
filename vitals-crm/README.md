# Vitals CRM

Stock, orders, shipments, customers, loyalty and a WhatsApp bot feed for Vitals Drug Store LLC.
Needs Node 24.

## Try it on this computer (made-up sample data)

```bash
npm install
```

```bash
npm run demo
```

Open http://localhost:3000. The demo sign-in is in `scripts/demo.js`.

## Put it online

Any host that runs a Dockerfile **with a persistent disk** works (for example Render, Railway or Fly.io).
Mount the disk at `/data` and set the variables from `.env.example` in the host's dashboard.
Run one instance only: the database is a single file.

A host without a persistent disk (including plain Vercel) would lose the data on every restart.

## Signing in

Each person can change their password and turn on two-step sign-in under **My account**. An administrator can
reset a forgotten password or a lost phone from **Settings**. If the only administrator loses their phone, use a backup code.

## Back up

Copy the whole data folder with the app stopped, or use your host's disk snapshots. Do this daily.

## WhatsApp bot feed

Send `Authorization: Bearer <BOT_API_KEY>` with every request.

- `GET /api/bot/products?q=para` returns name, composition, price and available units.
- `POST /api/bot/enquiry` with `{"phone", "name", "message", "order_request"}` logs the enquiry,
  creates a lead for an unknown number and, for an order request, a task for the representative.
  It never changes stock.

## Not included yet

- Automatic WhatsApp, SMS or email sending. Messages are queued for staff to send.
- A link to a separate ERP system. Accounting ledgers.

## Tests

```bash
npm test
```
