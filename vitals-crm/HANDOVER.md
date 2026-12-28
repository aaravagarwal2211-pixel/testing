# Vitals CRM: project handover

State as of 2026-12-25, after a full audit, fixes and new screens. Written for an AI model starting with no memory of this project.
You should have two files: this one, and `vitals-crm-code.zip` (all source, tests, video scripts, the vendor proposal and the design image). The zip also holds a copy of this file.

---

## 0. Instructions for the AI taking over

The owner will most likely send only: *"continue the project here, find every single mistake and opportunities to improve the present product, give me a better product."* Read that as:

1. Unzip the code into a **permanent folder** (suggestion: `~/Documents/vitals-crm`; if that exists, use a new name, do not overwrite). If you cannot run code, say so and review by reading.
2. `git init` and commit what you received, so every change can be seen and undone.
3. Run `npm install` and `npm test`. Expected: **63 of 63 pass** on Node 24.
4. Audit everything yourself: correctness, money and stock integrity, patient safety, security, usability, phone layout, accessibility, code quality, and fit against the vendor proposal. `docs/AUDIT.md` lists what was found and fixed on 2026-12-25; section 9 lists what is still open. **It is a starting point, not the full list.** Look for what the previous model missed.
5. Fix confirmed mistakes, each with a test that fails before the fix.
6. Then improve the product. Keep it neat and simple. Do not rewrite the stack without a clear reason.
7. Check the result in a real browser at desktop and phone width (`test/browser/walk.cjs`).
8. Finish with a plain-language report: what was wrong, what changed, what is still not verified.

You should not need to ask the owner anything to start. Where a business rule is unknown (section 9.4), pick a sensible default, keep it editable, and list it in your report.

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
| 10 | 12-23 | The first handover. | |
| 11 | 12-25 | "Continue the Vitals CRM project from the two attached files. Find every mistake and every worthwhile opportunity to improve it, then give me a clearly better product." With rules: no spending, ask before anything goes online, existing data must survive, invent no legal rules, claim nothing that was not run. | Audit (34 findings), all fixed with tests, new screens, this update. |
| 12 | 12-28 | "make an entire video explaining the entire product once again with the new interface, everything new. Use the ECC plugin ... make the animations between slides really smooth. Don't miss any detail" | Video 3 made (14:23), app and backend. While filming, three small screen fixes: the menu stays in view on long pages, and dates and amounts no longer break over two lines. |

---

## 3. Where things are

- **Original project folder** (on the owner's Mac):
  `/Users/akaashmudapaka/Library/Application Support/Claude/scratch-workspaces/e7dcf8c5-404e-4e1b-bad9-c2e570c0f521/2aff93f1-bf69-4ad3-b3dd-bf32ef4e3b56/scratch-2026-12-12-c9bea0`
  It is a **temporary folder made by the Claude desktop app for one chat session** and is deleted when that session is deleted. **Treat the zip as the master copy** and do not build new work inside that folder.
- The handover files are in its `handover/` subfolder (the owner may have saved copies elsewhere, for example `~/Downloads`).
- **Git history:** `e2b1791` is the code exactly as received; everything after it is the audit work. The history is in `vitals-crm.bundle`, delivered beside the zip (`git clone vitals-crm.bundle`). It was **not pushed**: the connected GitHub repository is public, and the project holds the agency's proposal.
- **Not deployed anywhere.** No domain, no hosting account, no real company data: only made-up sample data.
- Proposal on the Mac: `~/Downloads/CRM Proposal - Waassta x Vitals Drug Store LLC .pdf` (note the space before `.pdf`).
- Demo videos are **not** in the zip. The current one is **video 3** (2026-12-28, 14:23, 1920x1080, 60 frames a second, voice, music, subtitles, chapters): `demo-video/out/vitals-crm-demo-3.mp4`. It shows the new screens and the backend. The older two, `vitals-crm-demo.mp4` (2:56) and `vitals-crm-demo-2.mp4` (8:40), show the old screens.
- Also left out of the zip: `node_modules/`, `data/` (sample database, recreated by `npm run demo`), video logs.

---

## 4. Running it

Needs **Node 24** or newer (uses built-in `node:sqlite`). Built on macOS with Node 24.21.0; audited on Linux with 24.24.0. Run from the project folder.

```bash
npm install
```

```bash
npm test
```

```bash
npm run demo
```

Then open http://localhost:3000. The three demo sign-ins are in README.md and are printed when it starts. A past problem: running it from the home folder fails with "ENOENT package.json".

For a real installation, the first start on an empty database creates the administrator from `ADMIN_EMAIL` and `ADMIN_PASSWORD` (10+ characters). `npm start` runs it.

| Variable | Purpose | Default |
|---|---|---|
| `PORT` | Listening port | 3000 |
| `PUBLIC_URL` | Public address: QR links, secure cookies, HSTS, share image | `http://localhost:PORT` |
| `DB_PATH` | Database file | `data/vitals.db` |
| `ADMIN_EMAIL`, `ADMIN_PASSWORD` | First administrator only | none |
| `TRUST_PROXY` | Set to 1 behind a host's proxy, else all users share one rate limit | off |
| `ANTHROPIC_API_KEY` | AI web search for compositions | off (openFDA fallback) |
| `BACKUP_DIR`, `BACKUP_KEEP` | Daily copies: folder, and how many | `backups` beside the database, 14 |
| `BOT_API_KEY` | Enables the WhatsApp bot endpoints | off |
| `NODE_ENV=production` | Refuses to start unless `PUBLIC_URL` is https (localhost excepted) | set by Dockerfile |

A `.env` file is loaded if present (see `.env.example`). **Hosting** needs a persistent disk (mounted at `/data`) and exactly **one instance**: the database is one SQLite file in WAL mode. A copy is made daily on the same disk; Settings downloads one. Restoring is described in README.md. A database from an older version is upgraded on start, after a copy is kept beside it.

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
| `src/api.js` | Route table `[method, pattern, roles, handler]`, who sees and changes what, exports, settings, change log |
| `src/domain.js` | Business rules: stock, count, recall, shipments, loyalty, licences, credit, payments, quotations, reorder, orders, returns |
| `src/records.js` | Checks and cleans every field staff can type |
| `src/reports.js`, `src/import.js`, `src/backup.js` | Dashboard figures by role; CSV import, all or nothing; daily copies |
| `src/db.js` | Schema, default settings, upgrade from version 1 to 2, `tx()` helper |
| `src/auth.js`, `src/account.js` | Passwords, sessions, limits; password change, two-step sign-in, backup codes |
| `src/lookup.js`, `src/csv.js` | Composition search (Claude with web search, else openFDA); CSV |
| `public/app.js` | Sign-in, menu, moving between screens |
| `public/ui.js` | Shared pieces: `h()`, `api()`, tables, forms, dialogs, type-to-search, printing |
| `public/stock.js`, `sales.js`, `customers.js`, `office.js` | The screens, by area (`office.js`: dashboard, settings, account) |
| `public/money.js`, `settings.js`, `barcode.js` | Shared by server and browser: invoice sums; setting names and limits; barcodes and batch-number matching |
| `public/join.html`, `join.js` | Public sign-up form (`/join?ref=<customer id>`) |
| `scripts/demo.js` | Sample data (refuses to run in production); `--serve` also starts the app |
| `test/` | 63 tests. `fixtures/received-version.db` was written by the code as received. `invariants.test.js` runs random actions and checks the books. `browser/walk.cjs` walks the screens |
| `docs/AUDIT.md`, `docs/design.md` | Findings, sources and outcome; design choices |

### 6.2 Data model (`src/db.js`)

`users` (role admin, sales, warehouse; active; TOTP fields; recovery) · `sessions` · `customers` (type, status, contact, phone unique, email, address, emirate, trn, rep_id, consent, referred_by, licence_no, licence_expiry, credit_limit, payment_days) · `interactions` · `tasks` · `deals` (new, qualified, proposal, won, lost) · `medicines` (name unique ignoring case, composition, strength, form, manufacturer, pack, price, reorder_level, source, barcode unique) · `batches` (medicine, batch_no, `code_key` for matching spellings, expiry, qty, average cost, recalled_at, recall_reason) · `movements` (stock audit trail) · `suppliers` · `shipments` + `shipment_items` · `orders` (reserved, dispatched, delivered, cancelled; subtotal, discount, vat, total, paid, redeemed, redeemed_lots, earned, delivered_at, due_date) + `order_items` + `allocations` (which batch supplies which line) · `points` (lots with expiry) · `messages` (queued, sent, withdrawn) · `quotes` (open, ordered, cancelled) + `quote_items` · `settings` · `company` · `payments` (payment, refund, correction; `orders.paid` is their sum) · `credit_notes` + `credit_note_items` · `changes` (who changed what). Medicines also have `vat_pct` (blank = usual rate) and `archived`; order lines keep their own discount, VAT rate and VAT.

### 6.3 Business rules

- **Stock:** placing an order reserves units, earliest expiry first. Delivery removes them. Cancelling frees them. Receiving a shipment adds them. Expired or recalled stock is never available. A batch expiring today counts as expired.
- **Orders:** reserved → dispatched → delivered, or cancelled before delivery. A dispatched order can come back to the warehouse. An order with a recalled or expired batch cannot leave until other batches are picked.
- **Batch numbers** match by letters and digits only, so `lot 9`, `LOT-9` and `Lot9` are one batch. A recall covers all of them.
- **Counting** sets a batch to what is on the shelf, allowing for units out for delivery.
- **Money:** every payment, refund and correction is its own entry. Money held on a cancelled or returned order is listed as due back.
- **Returns:** delivered orders only, by batch. Credit note at the price paid; points taken back in proportion, as far as unspent; not put back in stock unless ticked.
- **Invoice:** VAT per line at the medicine's rate (usual rate 5%), after the points discount is shared over the lines. Dated on dispatch. Headed "Tax invoice" only when the company's tax number is filled in.
- **Loyalty:** earned on delivery only when the net order is at least AED 5,000; 1 point per AED 10, times a tier multiplier (Silver from AED 50,000 yearly spend x1.25, Gold from AED 150,000 x1.5). 1 point = AED 0.10. Points last 365 days, oldest spent first, at most 20% of an order. Referrer gets 100 points on the referred customer's first delivery. Cancelling returns used points.
- **Segments:** delivered within 60 days Active, within 180 At risk, older Lapsed.
- **Licence:** after `licence_expiry`, no new order, dispatch or delivery; cancelling works. **No date on file does not block** (deliberate, so existing and QR sign-ups are not stuck).
- **Credit:** total unpaid on all non-cancelled orders may not exceed `credit_limit`; blank means no limit. Overdue payments are **flagged, not blocked**.
- **Recall:** batch stops selling; waiting orders holding it cannot move; customers who still have some get a queued notice and a task. An administrator can cancel a recall; those already told get a correction.
- **Quotations:** hold prices for 14 days, reserve nothing, convert to one order with all checks.
- **Reorder:** average daily delivered units over 30 to 90 days x (14 lead days + 60 cover days) + warning level, minus available and incoming.
- **Dates:** "today" is the UAE date (UTC+4).
- All these numbers are editable in Settings (`DEFAULTS` in `src/db.js`) and were **chosen by the previous model, not by the company**.

### 6.4 Roles (as the server enforces them)

| Action | Admin | Sales | Warehouse |
|---|---|---|---|
| View stock, orders, shipments | yes | yes, without purchase cost | yes |
| View customers | all | all | delivery and licence details only |
| Follow-ups, pipeline, quotations, messages, campaigns, contact log | yes | yes (own notes only can be edited) | no |
| Create or edit customers and orders; record payments and due refunds | yes | yes | no |
| Stock, medicines, shipments, suppliers, scan, count, recall, composition lookup | yes | no | yes |
| Dispatch, deliver, bring back, goods returned | yes | no | yes |
| Cancel an order, pick other batches | yes | yes | yes |
| Change an existing price, VAT rate, licence date, credit terms, referrer; custom price; stop selling a medicine; correct a payment | yes | no | no |
| Cancel a recall, staff, settings, company details, import, export, backup, change log | yes | no | no |

### 6.5 WhatsApp bot feed

Header `Authorization: Bearer <BOT_API_KEY>`, 300 requests a minute per address.

- `GET /api/bot/products?q=` returns id, name, composition, strength, form, pack, price_aed (before VAT; **null** when no price is set, never 0), vat_pct, available_units. Medicines no longer sold are left out.
- `POST /api/bot/enquiry` `{phone, name, message, order_request}` logs the message, creates a lead for an unknown number and a task for an order request. Returns customer_id and points. Never changes stock.

---

## 7. Features that exist today

**Dashboard by role** (orders to send, recalled units, own follow-ups, refunds due, overdue payments with a WhatsApp reminder, low and expiring stock, shipments due, licences; charts; business totals) · **Stock** with search, filters, batches, count, corrections, history, "no longer sold", VAT rate · Add medicine with composition lookup and a compulsory "I have checked" tick · **Scan stock** by camera or typed number, adding or counting · Batch trace and recall · **Shipments** received as they really came (short, or in several batches), suppliers, reorder suggestions · **Orders** with type-to-search, live total, stock and credit shown while typing; tax invoice, delivery note and credit note printing; payment history, refunds, corrections, returns · Customers with segments, tiers, points, licence, credit, contact log, QR codes · Quotations with WhatsApp link · Pipeline · Follow-ups · Message queue and consent-only campaigns (**nothing sends by itself**) · Settings: company details, rules, staff, daily backup and download, import with a list of errors, eight exports, who changed what · My account: password, two-step sign-in, backup codes · Installable on a phone.

**Security already done:** scrypt; hashed session tokens; HttpOnly, SameSite=Strict cookies (12 hours); origin and JSON content-type checks; strict CSP and headers; static allowlist; rate limits on sign-in, codes, sign-up and bot; equal-time sign-in for unknown emails; public sign-up gives the same answer for known numbers; CSV formula guard. `npm audit --omit=dev` showed 0 vulnerabilities on 2026-12-12. This was a self-review by the model that wrote the code, **not an independent penetration test**.

---

## 8. Demo video tooling

**Use `demo-video/v3/`** (its README explains it). It drives the real app on made-up data, speaks with Kokoro (free, on this computer), and draws the film frame by frame. The script is one file, `story.mjs`, so a changed button or sentence is a small edit. It works on Linux; it has not been tried on a Mac. The voice was checked by its level and timing, not listened to by a person.

The rest of this section is about the older recorder, kept for reference.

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

`FAST=1` is a quick rehearsal; the full take needs about 9 minutes. Output: `demo-video/out/vitals-crm-demo-2.mp4` (a rehearsal may overwrite it, so do the full take afterwards). `record.mjs` is the old recorder and will probably fail now (the menu name "Stock" also matches "Scan stock"). **The screens changed on 2026-12-25, so both videos are out of date and the recorder's script will need new button names.** Its sound was checked by level only, never listened to. The script types "Lipitor" for the composition lookup and fills the fields itself if nothing comes back.

---

## 9. What is still open

Everything in the old lists 9.1 and 9.2 that was a mistake is fixed; see `docs/AUDIT.md`.

### 9.1 Never tested

- Camera scanning on a real phone (typed barcodes only), and a real authenticator app (generated codes only).
- AI composition lookup with a real key (paid), and the free US lookup against the live service: both were tested with made-up answers. The call to `claude-opus-5-5` matches the current documentation.
- Printing on paper (checked as PDF), installing on Android, building the Dockerfile (no Docker on the audit machine), any real host.
- Several people using it hard at the same moment.
- Restoring an old real database: the upgrade was tested on a database the old code made, not on company data, because none exists.

### 9.2 Known limits

- Daily backups are on the same disk as the database and are not encrypted. Two-step secrets are not encrypted either.
- Sign-in limits are kept in memory and reset on restart.
- Anyone can register another business's phone number on the public sign-up form; numbers are not verified, and there is no page of programme terms.
- Invoice numbers are the order numbers, so cancelled orders leave gaps. Cancelling a dispatched order makes no credit note.
- No partial deliveries: one order leaves whole. Existing medicines cannot be updated by import.
- Points already spent are not recovered when goods come back. A referral bonus is not taken back.
- An order's lines cannot be edited: cancel it and make a new one.
- Orders delivered before the upgrade keep their old invoice date, taken from what the old version stored.

### 9.3 Proposal items missing or partial

| Proposal item | State |
|---|---|
| WhatsApp Business/API; automated WhatsApp, SMS, email, push; automated replies, journeys, re-engagement | Missing: needs paid or registered accounts. Messages are queued for staff to send. |
| Catalogue sharing, conversation history | Partial: a product feed and an enquiry log. |
| Integration with an existing ERP | Missing. None was named. |
| Cashback, offers beyond points | Missing. |
| Reports | New customers by month, repeat customers, orders and value per customer, loyalty activity are there. Campaign engagement is not. |
| Data migration | Medicines and customers by CSV; no old orders or balances. |
| Staff training | Video 3 and the README. |

Ideas not built: margins · purchase orders from suggestions · statements of account · Arabic screens · offline scanning.

### 9.4 Questions only the company can answer

1. Which medicines are zero-rated for VAT? The usual 5% is applied to all until someone sets it. UAE Cabinet Decision 56 of 2017 zero-rates medicines registered with the health ministry. **Ask the accountant before the first invoice.**
2. Is the company's yearly revenue under AED 50 million? If so, UAE e-invoicing starts 1 July 2027, with a provider chosen by 31 March 2027. If not, it is earlier.
3. Does the accountant accept these invoice and credit note layouts and the numbering?
4. The real loyalty rules, payment terms, credit limits, and the tax number, address and bank details.
5. The selling unit (box, strip, carton), and whether there is more than one warehouse.
6. May buyers without a licence on file order? Should overdue customers be blocked? Now both are only flagged.
7. May returned medicine ever be sold again? Now it is not, unless someone ticks that it was checked.
8. Who may record refunds, and who may recall? Now sales record due refunds, and the warehouse can recall.
9. Which accounts software or ERP do they use, where should this be hosted, and who pays?

Legal texts were found by search only, because government sites could not be opened from the audit machine. Sources are in `docs/AUDIT.md`.
