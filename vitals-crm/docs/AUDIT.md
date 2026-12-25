# Audit of the received version (2026-12-25)

Written before any code was changed. "Shown by" says how each problem was demonstrated on the received code:
**run** = reproduced by running it, **test** = an automated test that failed on it, **read** = seen in the code.
H = already listed in the handover, N = new.

Set-up matched the handover: 13 of 13 tests passed (Node 24.24.0), `npm audit` clean, HANDOVER.md identical to the copy in the zip.

## Critical: wrong stock, unsafe medicine, or lost money

| # | | Finding | Shown by | Fix |
|---|---|---|---|---|
| 1 | H | A recalled batch can be added again as `b` instead of `B` (or with a space or dash) and sold | test | Batch numbers are compared by letters and digits only. A recall covers every spelling. Loopholes already in the data are closed on upgrade |
| 2 | N | Counting a batch by scanning while part of it is out for delivery destroys stock: 100 units, 50 out, count 50, deliver, and the system says 0 instead of 50 | run, test | Counting is done on the server and allows for goods that are out. "In the building" excludes them |
| 3 | N | The free medicine lookup takes the first partial match from the US list. A plain brand name can return a different product's composition; strength is guessed | read, test | Only exact brand names count. Several strengths or formulas are shown as a choice |
| 4 | N | Receiving a shipment always books the full quantity ordered, in one batch. Short deliveries and mixed batches give wrong stock | read, test | Enter what arrived, in as many batches as needed, including none |
| 5 | H | A paid order can be cancelled and the money disappears from every total | test | Money held on a cancelled order is listed as a refund due until the refund is recorded |
| 6 | N | VAT is added to every medicine at one rate. UAE Cabinet Decision 56 of 2017 zero-rates medicines registered with the health ministry | read, search of tax.gov.ae | VAT rate per medicine; default unchanged until the company confirms |
| 7 | N | Importing the same file again after fixing one bad row doubles the stock of all the good rows | test | Import is all or nothing, and refuses a batch that is already recorded |
| 8 | N | An import without a price creates medicines at AED 0.00, which can be ordered free and are offered to the bot at 0. Clearing a price also saves 0 | test | A price is required; nothing sells at a list price of 0 |

## High: safety controls, money accuracy, privacy

| # | | Finding | Shown by | Fix |
|---|---|---|---|---|
| 9 | H | A dispatched order can be delivered after its batch expires | run, test | Expiry is checked at every step |
| 10 | H | Expired goods can be received into stock from a shipment | run, test | Refused |
| 11 | N | A paid order holding a recalled or expired batch can only be cancelled and redone; a failed delivery likewise | read | "Pick other batches" and "Back to warehouse" |
| 12 | H | No returns or credit notes, so a recall can never be closed | read | Returns by batch, tax credit note, points taken back in proportion |
| 13 | H | Payments are one running total: no date, method, history or correction | read | Payment history with refunds and corrections |
| 14 | N | Barcode expiry of 31 February is read as 3 March (later than printed) | run, test | Impossible dates are ignored and must be typed |
| 15 | N | Cancelling a recall does not tell customers who already received the notice | read, test | A correction is queued for them |
| 16 | H | Any salesperson can make a customer its own referrer and earn points, or give an order to another rep | run, test | Blocked; administrator only |
| 17 | N | Sales can see purchase cost; every role can see all staff emails and who lacks two-step sign-in | read, test | Limited to those who need it |
| 18 | H | Warehouse staff can read the contact log, credit and loyalty of every customer | read, test | They see delivery details only |
| 19 | N | Withdrawing consent leaves already-queued offers waiting to be sent | read, test | Queued offers are withdrawn |
| 20 | H | Tax invoice has no company tax number or address, no VAT per line, and is headed "Tax invoice" before anything is supplied | read, FTA text via search | Company details in Settings, VAT per line, "Order confirmation" until dispatch |
| 21 | H | Times are shown in UTC, 4 hours behind; an order before 4 am shows yesterday | read, test | Shown in UAE time |
| 22 | H | "Sales" includes VAT; stock value counts expired and recalled units; first cost is kept for ever | read, test | Before VAT, less returns; sellable stock only; average cost |
| 23 | N | No backup is made, and nothing warns about it | read | Daily automatic backup, download button, copy before each upgrade |

## Medium

| # | | Finding | Shown by | Fix |
|---|---|---|---|---|
| 24 | N | Slow with real volumes: 4.4 s for the stock list and 3.9 s for customers at 2,000 medicines, 3,000 customers, 10,000 orders (no database indexes) | run | Indexes and set-based queries; paging |
| 25 | N | Importing existing customers queues a welcome message and a follow-up task for every one | read, test | Not for imports |
| 26 | H | Correct sign-ins use up the sign-in limit, so an office on one address can lock itself out | test | Only failures count |
| 27 | N | Bad values are stored or cause server errors: text as a warning level, unknown customer types, impossible dates, enormous quantities, huge settings | run, test | Checked, with a plain message |
| 28 | N | A missing record shows "Cannot read properties of undefined"; saving to one that does not exist says it worked | run, test | "Not found" |
| 29 | N | Editing a composition keeps the old "confirmed by" name; no record of who changed a price, licence or setting | read, test | Source updated; activity log |
| 30 | N | Medicine and customer lists in order forms are plain drop-downs: unusable with thousands of items. No running total | run | Type-to-search, live total |
| 31 | N | On a phone the menu covers a quarter of every screen; warehouse staff see sales figures instead of what to pack | run | Menu button; dashboard by role with "Orders to send" |
| 32 | N | Field borders are too faint (about 1.3:1); page titles and keyboard focus do not follow navigation | read, run | Fixed |
| 33 | H | Suppliers, tasks and staff cannot be edited; discontinued medicines cannot be hidden | read | Added |
| 34 | N | `npm run demo` fails on Windows; no health check or clean shutdown for a host | read | Fixed |

## Outcome (same day)

All 34 are fixed in the code. (3, the medicine lookup, was tested with made-up answers only: the real US database could not be reached from here.) The new tests for stock, money, upgrade, routes and lookup were run against the received code first: 44 of 46 failed there
(the 2 that passed check that old data survives). Findings marked only "read" or "run" were checked in the browser instead.

A second, sceptical review of the changes found and fixed these:

- An edit window left open could undo what a colleague saved meanwhile. Edits now send only the fields that were changed.
- Buyers of a batch that had slipped past an older recall under another spelling were never told. The upgrade now queues their notice and follow-up.
- On a phone, the confirmation message covered the Save button.
- Choosing the current page in the menu did not refresh it.

Checked afterwards: 2,500 random actions on each of 4 databases, after which stock, payments, invoices, returns and points still add up (`test/invariants.test.js`);
44 browser steps at each of two widths with no errors (`test/browser/walk.cjs`); an automated accessibility scan (axe) of 19 screens and the order form at both widths with nothing
left to fix; a downloaded backup opened as a working system; 2,000 medicines, 3,000 customers and 10,000 orders open in under 0.1 s per screen.

## Proposal gaps left open on purpose

Automatic WhatsApp, SMS, email and push sending need paid or registered accounts. Links to another ERP need its name and access.
Cashback, automated journeys and online catalogue sharing depend on both. See HANDOVER.md.

## Official sources

The government sites could not be opened from the build machine, only searched. **An accountant should confirm these.**

- Zero rate for registered medicines: [Cabinet Decision 56 of 2017](https://tax.gov.ae/DataFolder/Files/Legislation/04-Cabinet-Decision-No-56-of-2017-on-Medications-and-Medical-Equipment.pdf); wording amended in 2026 ("medical product")
- Invoice contents: [VAT Executive Regulation, article 59](https://uaelegislation.gov.ae/en/legislations/1226), [FTA note on tax invoices](https://tax.gov.ae/Datafolder/Files/Pdf/2023/Knowledge%20Center%20Page/VAT11%20-%20Tax%20invoices%20En.pdf)
- E-invoicing: [Ministerial Decision 244 of 2025 and amendments](https://mof.gov.ae/wp-content/uploads/2025/09/Ministerial-Decision-No.-244-of-2025-on-the-Implementation-of-the-Electronic-Invoicing-System.pdf): below AED 50 million revenue, appoint a provider by 31 March 2027 and start by 1 July 2027
- Warehouse records of batches and recipients: [Federal Decree-Law 38 of 2024](https://uaelegislation.gov.ae/en/legislations/2751)
