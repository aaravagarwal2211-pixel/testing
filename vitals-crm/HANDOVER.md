# Vitals CRM: project handover

State as of 2026-12-23. Written for an AI model starting with no memory of this project.
You should have two files: this one, and `vitals-crm-code.zip` (all source, tests, video scripts, the vendor proposal and the design image). The zip also holds a copy of this file.

---

## 0. Instructions for the AI taking over

The owner will most likely send only: *"continue the project here, find every single mistake and opportunities to improve the present product, give me a better product."* Read that as:

1. Unzip the code into a **permanent folder** (suggestion: `~/Documents/vitals-crm`; if that exists, use a new name, do not overwrite). If you cannot run code, say so and review by reading.
2. `git init` and commit what you received, so every change can be seen and undone.
3. Run `npm install` and `npm test`. Expected: **13 of 13 pass** on Node 24.
4. Audit everything yourself: correctness, money and stock integrity, patient safety, security, usability, phone layout, accessibility, code quality, and fit against the vendor proposal. Section 9 lists what is already known. **It is a starting point, not the full list.** Look for what the previous model missed.
5. Fix confirmed mistakes (section 9.1 first), each with a test that fails before the fix.
6. Then improve the product. Keep it neat and simple. Do not rewrite the stack without a clear reason.
7. Check the result in a real browser at desktop and phone width.
8. Finish with a plain-language report: what was wrong, what changed, what is still not verified.

You should not need to ask the owner anything to start. Where a business rule is unknown (section 9.6), pick a sensible default, keep it editable, and list it in your report.

**Constraints the owner has set or that follow from their requests**
- **Do not spend money.** The owner said: "i dont want to pay for anything". Hosting and API keys cost money, so ask before anything paid.
- Ask before putting anything online, sending messages, creating accounts or downloading large tool kits.
- "Neat and simple" was the first brief. The design rules in section 5 apply to every screen.
- The users are staff of a small pharmaceutical supplier, not developers. Write screens and reports in plain English.
- Smooth animation was asked for, "but dont do too much".

---

## 1. What this is

A web-based CRM and light ERP for **Vitals Drug Store LLC**, a pharmaceutical supplier in the UAE. The person who commissioned it (the "owner" here) is building it for a family member's company.

The original goal: record the stock in hand, so that a **B2B WhatsApp agent** (not built yet) can tell buyers each medicine's price, chemical composition and available units. Entering a medicine name should look up its composition; orders, shipments and deliveries should update quantities by themselves.

The family member had asked an agency (Waassta) for a proposal. It is in the zip at `docs/requirements/waassta-proposal.pdf` (13 pages). It prices a custom CRM at AED 16,500, or AED 7,500 setup for an established platform, plus running costs. This project is the in-house alternative.

---

## 2. Requests so far, in order (owner's own words, spelling kept)

| # | Date (2026) | Request | Outcome |
|---|---|---|---|
| 1 | 12-12 | "I want to create a CRM for my family member, its a medical backend system for a pharmacutical company... I want it neat and simple for now. The main use of the backend system is to log the stock available with the company in hand rn and this information will be used by a whataspp B2b agent that tells buyers the price, chemical cimposotion of the medicine and the available number of units with the suplier(that is us). Add a feature such that the user can enter the name of the medicine and the softeware itself searchs it up ad writes down the composotin, then we can add the quantity. and a place to note down orders, spipments and deliveries, which update quantities buy thrmselves. The whatsapp bot is not ready" | Built. Owner chose an online web app over a one-computer app. |
| 2 | 12-12 | "Give it all the features the CRM that the PDF has, including the loyalty system where the purchaser gets points every time they order in bulk from you and waern points to use as discounts in the future. Try to push in the ERP to the software too. and amke it a Online webapp. Im uploding some design guidelines for you to follow" | Built (not deployed). |
| 3 | 12-12 | A demo video of all features with a paid plugin ("demoday"), then "wait stop, i dont want to pay for anything, is there another plugin that makes videos for free?" and "Yes, with voiceover" | Video 1 made with free tools. |
| 4 | 12-12 | "what are some features that you think will make this CRM even better than it already is, also add graphs to show data on the home page" | Graphs added; features suggested. |
| 5 | 12-12 | "Batch recall", then "Yes, licence checks" | Built. |
| 6 | 12-12 | "make this a android app and make it that the employe can scan the barcode of the medecine box and then type in the number of stock" | Installable web app (PWA) plus camera scanning. **No APK.** |
| 7 | 12-12 | "Now act like a Profesional ethical hacker, figure out how this website can be compromised and find fixes for those issues, also add smooth animations for everything but dont do too much" | Done. |
| 8 | 12-13 | "ad the other features that u asked" | Password change, two-step sign-in, credit limits, overdue payments, reorder suggestions, quotations. |
| 9 | 12-20 | "Make a new video explaining every feature like a pro video editor, add voice again and just make it like last time but better" | Video 2 made (8:40). |
| 10 | 12-23 | This handover. | |

---

## 3. Where things are

- **Original project folder** (on the owner's Mac):
  `/Users/akaashmudapaka/Library/Application Support/Claude/scratch-workspaces/e7dcf8c5-404e-4e1b-bad9-c2e570c0f521/2aff93f1-bf69-4ad3-b3dd-bf32ef4e3b56/scratch-2026-12-12-c9bea0`
  It is a **temporary folder made by the Claude desktop app for one chat session** and is deleted when that session is deleted. **Treat the zip as the master copy** and do not build new work inside that folder.
- The handover files are in its `handover/` subfolder (the owner may have saved copies elsewhere, for example `~/Downloads`).
- **No git repository. Not deployed anywhere.** No domain, no hosting account, no real company data: only made-up sample data.
- Proposal on the Mac: `~/Downloads/CRM Proposal - Waassta x Vitals Drug Store LLC .pdf` (note the space before `.pdf`).
- Demo videos are **not** in the zip (about 45 MB), in the original folder under `demo-video/out/`: `vitals-crm-demo.mp4` (first, 2:56, outdated) and `vitals-crm-demo-2.mp4` (current, 8:40, 1280x720). They can be re-recorded (section 8).
- Also left out of the zip: `node_modules/`, `data/` (sample database, recreated by `npm run demo`), video logs.

---

## 4. Running it

Needs **Node 24** or newer (uses built-in `node:sqlite`). Built and tested with Node 24.21.0 on macOS. Run from the project folder.

```bash
npm install
```

```bash
npm test
```

```bash
npm run demo
```

Then open http://localhost:3000. The demo sign-in (email and password) is written in `scripts/demo.js`. `npm run demo` uses Unix-style variables, so it will not work in plain Windows shells. A past problem: running it from the home folder fails with "ENOENT package.json".

For a real installation, the first start on an empty database creates the administrator from `ADMIN_EMAIL` and `ADMIN_PASSWORD` (10+ characters). `npm start` runs it.

| Variable | Purpose | Default |
|---|---|---|
| `PORT` | Listening port | 3000 |
| `PUBLIC_URL` | Public address: QR links, secure cookies, HSTS, share image | `http://localhost:PORT` |
| `DB_PATH` | Database file | `data/vitals.db` |
| `ADMIN_EMAIL`, `ADMIN_PASSWORD` | First administrator only | none |
| `TRUST_PROXY` | Set to 1 behind a host's proxy, else all users share one rate limit | off |
| `ANTHROPIC_API_KEY` | AI web search for compositions | off (openFDA fallback) |
| `BOT_API_KEY` | Enables the WhatsApp bot endpoints | off |
| `NODE_ENV=production` | Refuses to start unless `PUBLIC_URL` is https (localhost excepted) | set by Dockerfile |

A `.env` file is loaded if present (see `.env.example`). **Hosting** needs a persistent disk (mounted at `/data`) and exactly **one instance**: the database is one SQLite file in WAL mode. Back up the whole data folder with the app stopped. No automatic backup exists.

---

## 5. Design rules

The owner supplied an image (`docs/requirements/design-guidelines.png`) with 17 rules:

1. Fewer alignment lines
2. Meta tags + preview image
3. 24 fps or more
4. All shades the same hue
5. Buttons on one line
6. Eased gradients
7. Slashed zeros in code
8. Fade overlaps as a group
9. Highlights stick out
10. Use my design system (no separate one was ever supplied; `public/app.css` is the de facto one)
11. Keep the focus ring
12. Nothing scrolls sideways
13. No thin small text
14. Urgency in words
15. Full screens in svh
16. Tint shadows on color
17. Hang the quote marks

As built: one hue (`--h: 195`, teal, OKLCH), text 14px or larger at weight 400+, tables stack into cards under 760px, warnings written out ("Reorder now") not shown by colour alone, `prefers-reduced-motion` turns animation off, charts have one series each with values as text.

---

## 6. How it is built

Vanilla stack, no build step, no framework.

- **Server:** one `node:http` process. Dependencies: `@anthropic-ai/sdk`, `qrcode`. Nothing else.
- **Database:** `node:sqlite`, synchronous. Money is integer **fils** (AED x 100).
- **Front end:** hand-written single-page app, hash routing, DOM built with a small `h()` helper using `textContent` only.
- **Security policy:** CSP `default-src 'self'`. **Style attributes in HTML are blocked**, so set styles from script (`el.style.x = ...`).

### 6.1 Files

| File | Contents |
|---|---|
| `server.js` | HTTP server, static file allowlist (`FILES`: **add new public files here**), security headers, sign-in, QR sign-up, account actions, bot API, router |
| `src/api.js` | Route table `[method, pattern, roles, handler]`, input cleaning, admin-only field rules, reports, CSV import/export |
| `src/domain.js` | Business rules: stock, recall, shipments, loyalty, licences, credit, overdue, quotations, reorder, orders |
| `src/db.js` | Schema, default settings, adds newer columns to older databases on start, `tx()` helper |
| `src/auth.js` | scrypt passwords, hashed session tokens, in-memory rate limiter |
| `src/account.js` | Password change, two-step sign-in (TOTP, RFC 6238), backup codes |
| `src/lookup.js` | Composition search: Claude with web search, else openFDA |
| `src/csv.js` | CSV parse and export (guards against spreadsheet formulas) |
| `public/app.js`, `app.css`, `index.html` | The staff app |
| `public/join.html`, `join.js` | Public sign-up form (`/join?ref=<customer id>`) |
| `public/barcode.js` | GTIN and GS1 parsing; also imported by the server |
| `public/manifest.webmanifest`, `icon-*.png`, `favicon.svg`, `og.png` | Install and preview assets |
| `scripts/demo.js` | Sample data (refuses to run in production) |
| `test/` | `domain.test.js`, `server.test.js` (uses port 3999), `barcode.test.js` |
| `demo-video/` | Video recorders (section 8) |
| `docs/design.md`, `README.md` | Early notes; they **do not describe the later features** (recall, licences, scanning, credit, quotations, reorder). Update them. |
| `.claude/launch.json` | Preview server `vitals-demo`, port 3000 |

### 6.2 Data model (`src/db.js`)

`users` (role admin, sales, warehouse; active; TOTP fields; recovery) · `sessions` · `customers` (type, status, contact, phone unique, email, address, emirate, trn, rep_id, consent, referred_by, licence_no, licence_expiry, credit_limit, payment_days) · `interactions` · `tasks` · `deals` (new, qualified, proposal, won, lost) · `medicines` (name unique ignoring case, composition, strength, form, manufacturer, pack, price, reorder_level, source, barcode unique) · `batches` (medicine, batch_no unique per medicine, expiry, qty, cost, recalled_at, recall_reason) · `movements` (stock audit trail) · `suppliers` · `shipments` + `shipment_items` · `orders` (reserved, dispatched, delivered, cancelled; subtotal, discount, vat, total, paid, redeemed, redeemed_lots, earned, delivered_at, due_date) + `order_items` + `allocations` (which batch supplies which line) · `points` (lots with expiry) · `messages` (queued, sent, withdrawn) · `quotes` (open, ordered, cancelled) + `quote_items` · `settings`.

### 6.3 Business rules

- **Stock:** placing an order reserves units, earliest expiry first. Delivery removes them. Cancelling frees them. Receiving a shipment adds them. Expired or recalled stock is never available. A batch expiring today counts as expired.
- **Orders:** reserved → dispatched → delivered, or cancelled before delivery.
- **Invoice:** VAT (default 5%) on subtotal minus points discount.
- **Loyalty:** earned on delivery only when the net order is at least AED 5,000; 1 point per AED 10, times a tier multiplier (Silver from AED 50,000 yearly spend x1.25, Gold from AED 150,000 x1.5). 1 point = AED 0.10. Points last 365 days, oldest spent first, at most 20% of an order. Referrer gets 100 points on the referred customer's first delivery. Cancelling returns used points.
- **Segments:** delivered within 60 days Active, within 180 At risk, older Lapsed.
- **Licence:** after `licence_expiry`, no new order, dispatch or delivery; cancelling works. **No date on file does not block** (deliberate, so existing and QR sign-ups are not stuck).
- **Credit:** total unpaid on all non-cancelled orders may not exceed `credit_limit`; blank means no limit. Overdue payments are **flagged, not blocked**.
- **Recall:** batch stops selling; waiting orders holding it cannot move; customers it was sent to get a queued notice and a task. An administrator can cancel a recall.
- **Quotations:** hold prices for 14 days, reserve nothing, convert to one order with all checks.
- **Reorder:** average daily delivered units over 30 to 90 days x (14 lead days + 60 cover days) + warning level, minus available and incoming.
- **Dates:** "today" is the UAE date (UTC+4).
- All these numbers are editable in Settings (`DEFAULTS` in `src/db.js`) and were **chosen by the previous model, not by the company**.

### 6.4 Roles (as the server enforces them)

| Action | Admin | Sales | Warehouse |
|---|---|---|---|
| View stock, orders, customers, shipments, suppliers, tasks, deals, reports | yes | yes | yes |
| View or make quotations; view messages | yes | yes | no |
| Create or edit customers, orders, payments, pipeline, tasks, contact log, campaigns | yes | yes | no |
| Stock, medicines, shipments, suppliers, scan, recall, composition lookup | yes | no | yes |
| Dispatch and deliver | yes | no | yes |
| Cancel an order | yes | yes | yes |
| Change an existing price or licence date, credit terms, custom price on an order or quote | yes | no | no |
| Cancel a recall, staff logins, settings, import, export | yes | no | no |

### 6.5 WhatsApp bot feed

Header `Authorization: Bearer <BOT_API_KEY>`, 300 requests a minute per address.

- `GET /api/bot/products?q=` returns id, name, composition, strength, form, pack, price_aed, available_units.
- `POST /api/bot/enquiry` `{phone, name, message, order_request}` logs the message, creates a lead for an unknown number and a task for an order request. Returns customer_id and points. Never changes stock.

---

## 7. Features that exist today

Dashboard (needs-attention lists: low stock, overdue payments, licences, expiring batches; four charts: sales by month, stock available, top medicines, pipeline; business totals; sales reps) · Stock with search, batches, history, corrections with a reason · Add medicine with composition lookup and a compulsory "I have checked" tick · Scan stock by camera or typed number · Batch trace and recall · Incoming shipments, suppliers, reorder suggestions · Orders, tax invoice printing, payments · Customers with segments, tiers, points, licence, credit, contact log, referral and sign-up QR codes · Quotations with WhatsApp link and print · Sales pipeline · Follow-ups (some created automatically) · Message queue and consent-only campaigns (**nothing sends by itself**) · Settings, staff logins, sign-in reset, CSV import and export · My account: password, two-step sign-in, backup codes · Installable on a phone.

**Security already done:** scrypt; hashed session tokens; HttpOnly, SameSite=Strict cookies (12 hours); origin and JSON content-type checks; strict CSP and headers; static allowlist; rate limits on sign-in, codes, sign-up and bot; equal-time sign-in for unknown emails; public sign-up gives the same answer for known numbers; CSV formula guard. `npm audit --omit=dev` showed 0 vulnerabilities on 2026-12-12. This was a self-review by the model that wrote the code, **not an independent penetration test**.

---

## 8. Demo video tooling

`demo-video/record-v2.mjs` records with Playwright, speaks with macOS `say` (voice Samantha), generates its own background music, and mixes with `ffmpeg-static`. All free. **macOS only.** `prep.mjs` adds sample history to a temporary database. The server runs on port 3100.

```bash
cd demo-video && npm install && npx playwright install chromium
```

```bash
FAST=1 node record-v2.mjs
```

```bash
node record-v2.mjs
```

`FAST=1` is a quick rehearsal; the full take needs about 9 minutes. Output: `demo-video/out/vitals-crm-demo-2.mp4` (a rehearsal may overwrite it, so do the full take afterwards). `record.mjs` is the old recorder and will probably fail now (the menu name "Stock" also matches "Scan stock"). If features or screens change, the video is out of date. Its sound was checked by level only, never listened to. The script types "Lipitor" for the composition lookup and fills the fields itself if nothing comes back.

---

## 9. Known problems and gaps

### 9.1 Confirmed bugs (reproduced on 2026-12-23, **not fixed**)

1. **A recalled batch can be re-added under different capitals.** Recall batch `B`, then add stock as batch `b`: it becomes a new batch and is sellable. Batch numbers are compared case-sensitively (check spaces and other variants too). **Patient safety: fix first.**
2. **A paid order can be cancelled.** `setOrderStatus` ignores `paid`. The order keeps `paid`, leaves all totals, and there is no refund or credit record, so received money vanishes from the books.

### 9.2 Seen by reading the code (confirm with a test before fixing)

- CSV import of medicines is not atomic per row: if adding the stock fails, the new medicine stays but the row is reported as failed. Existing medicines are not updated (price, composition).
- Timestamps are stored in UTC and shown raw: order dates, invoice date and history are 4 hours behind UAE time and can show the previous day. Some SQL date windows use UTC.
- The tax invoice has no supplier TRN or address. Check UAE tax invoice rules, including wording and numbering.
- Payments are only a running total: no date, method, receipt, history or reversal.
- No returns, credit notes or partial deliveries, so recalled units coming back cannot be recorded against an order.
- Adding units to an existing batch keeps the first cost. "Stock value at cost" includes expired and recalled units.
- A shipment with an already-expired date can be received. A dispatched order can still be delivered after its batch expires (expiry is checked only from "reserved").
- Dashboard "unpaid" counts delivered orders only; credit limits count all non-cancelled orders. Sales figures include VAT; "top medicines" values ignore discounts.
- Sales staff can set `referred_by` on an existing customer (even to itself) through the API, which affects referral points; can set `rep_id` on a new order to another person; and can edit anyone's contact log entry.
- Customer `type` and `status` are not checked against a list.
- The sign-in limit counts successful sign-ins too (8 per email and address, 30 per address, per 15 minutes). An office sharing one address could lock itself out. Limits reset on restart.
- Two-step secrets are stored unencrypted; backups are not encrypted.
- Every role, including warehouse, can read all customer details.
- Anyone can register another business's phone number on the public form. No number verification, programme-terms acceptance or opt-out handling.
- `customerRows()` runs several queries per customer and is rebuilt even to show one customer. No pagination anywhere.
- Nothing can be deleted or archived. Suppliers, tasks and staff names or roles cannot be edited on screen.
- No automatic tests of the browser screens.

### 9.3 Never tested

- Camera scanning on a real phone (only a typed barcode).
- Two-step sign-in with a real authenticator app (tested with generated codes).
- AI composition lookup with a real API key. `src/lookup.js` calls `claude-opus-5-5` with web search; check current API documentation before relying on it.
- Installing on Android, printing invoices on paper, building the Dockerfile, any real host.
- Large amounts of data or several users at once.

### 9.4 Proposal items missing or partial

| Proposal item | State |
|---|---|
| WhatsApp Business/API setup; automated WhatsApp, SMS, email, push; automated replies, sales handover, journeys, re-engagement | Missing. Messages are queued for staff to send. |
| Catalogue sharing, conversation history | Partial: a product feed and an inbound enquiry log only. |
| Integration and data synchronisation with an existing ERP | Missing. No ERP was named; the app covers stock and purchasing itself. |
| Cashback, offers and discounts beyond points | Missing. |
| Reports: B2B customers, acquisition trend, customer frequency, average customer value, engagement | Missing. |
| Data migration | CSV import of medicines and customers only; no orders or balances. |
| Staff training and system documentation | Videos and a short README only. |

### 9.5 Ideas not yet built

Supplier purchase prices and margins · purchase orders from reorder suggestions · expiry discounting and write-off · delivery notes and pick lists · statements of account · Arabic and right-to-left screens · offline scanning · automatic backups · an audit log of who changed records (only stock movements are logged now).

### 9.6 Questions only the company can answer

Real loyalty rules, VAT and payment terms · selling units (box, strip, carton) · more than one warehouse · whether buyers without a licence on file may order · whether overdue customers should be blocked · UAE rules for drug wholesalers, recalls, licence records, invoices and data protection (**none of these were checked**) · which ERP or accounts software they use · where to host and who pays.
