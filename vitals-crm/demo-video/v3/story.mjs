// The whole video as data: chapters > views > beats. A beat is [what is said, the caption, what happens on screen].
// `a` in an action is the hand on the mouse (see capture.mjs). Slides name a slide in slides.js and reveal one group per beat.
const D = '#dialog ';
const section = t => `section:has(> h2:has-text("${t}"))`;
const btn = t => `main button:has-text("${t}"):visible`;
const dbtn = t => `${D}button:has-text("${t}"):visible`;
const pick = (name, i = 0) => ({ css: `${D}label:has(input[name=${name}]) input:not([type=hidden])`, i });
const save = `${D}button[type=submit]`;
const day = n => new Date(Date.now() + 4 * 36e5 + n * 864e5).toISOString().slice(0, 10);

export const chapters = [
  // ------------------------------------------------------------------ opening
  { id: 'intro', title: 'Vitals CRM', sub: 'The full tour: every screen, and the engine behind it', opening: true,
    line: 'This is Vitals CRM: one place for a medicine supplier to look after stock, orders, deliveries, payments and customers.', views: [
      { slide: 'map', beats: [
        ['This is the full tour. First, everything your staff will see and use, from the warehouse shelf to the paid invoice.', 'First, every screen your staff will use'],
        ['Then the part nobody sees: the server, the database, the security and the backups. The screens are the real app, filled with made-up sample data.', 'Then the server, database, security and backups'],
      ] },
    ] },

  // ------------------------------------------------------------------ 1
  { id: 'signin', title: 'Signing in', sub: 'Each person sees what their job needs', line: 'It starts with signing in. Everyone has their own login.', views: [
    { app: 'out', beats: [
      ['Type your email and password, and you are in.', 'One login for each person', async a => {
        await a.type('[name=email]', 'admin@example.test'); await a.type('[name=password]', 'demo-password-local'); await a.click('button[type=submit]');
      }],
      ['An administrator sees everything: stock, orders, customers, money and settings.', 'Administrator: the full menu', async a => { await a.ring('.side nav'); await a.hold(2); await a.unring(); }],
    ] },
    { app: 'sales', beats: [
      ['A salesperson sees customers, orders, quotations, follow-ups and messages. There are no settings, and no scanning.', 'Sales: customers, orders, quotations, messages', async a => { await a.ring('.side nav'); await a.hold(2); await a.unring(); }],
    ] },
    { app: 'store', beats: [
      ['The warehouse sees stock, scanning, shipments, and the orders waiting to go out. No sales figures. The server checks these rules too, so hiding a button is never the only lock.', 'Warehouse: stock, scanning, shipments, deliveries', async a => { await a.ring('.side nav'); await a.hold(1); await a.unring(); await a.ring(section('Orders to send')); await a.hold(1); await a.unring(); }],
    ] },
  ] },

  // ------------------------------------------------------------------ 2
  { id: 'dashboard', title: 'The dashboard', sub: 'What needs doing today', line: 'The dashboard is the first screen of the day. It lists only what needs doing.', views: [
    { app: 'admin', beats: [
      ['Recalled units still in the building come first. Then the orders waiting to be sent, and your own follow-ups for today.', 'Recalled units, orders to send, your follow-ups', async a => { await a.point(section('Recalled units')); await a.hold(); await a.ring(section('Orders to send')); await a.hold(2); await a.unring(); await a.point(section('Your follow-ups')); }],
      ['Next, money. Refunds you owe to customers, and payments that are late, with a ready-written reminder that opens in WhatsApp.', 'Refunds due, and late payments with a reminder', async a => { await a.scroll(section('Money due back')); await a.point(section('Money due back')); await a.hold(); await a.point('main a:has-text("Remind on WhatsApp")'); await a.hold(2); }],
      ['Below that: medicines running low, stock that has expired or soon will, shipments due this week, and customer licences about to end.', 'Low stock, expiry, shipments, licences', async a => { await a.point(section('Low stock')); await a.hold(); await a.point(section('Expired, or expiring')); await a.hold(); await a.scroll(section('Shipments due')); await a.point(section('Shipments due')); await a.hold(); await a.point(section('Customer licences')); }],
      ['Then five charts. Sales by month, new customers, stock available, your top medicines, and the sales pipeline.', 'Five charts, drawn from your own records', async a => { await a.scroll('.charts'); await a.point('.chart >> nth=0'); await a.hold(); await a.point('.chart >> nth=1'); await a.hold(); await a.scroll('.chart >> nth=2'); await a.point('.chart >> nth=3'); await a.hold(); }],
      ['The business figures cover sales, unpaid money, the value of your stock, repeat customers, and loyalty points.', 'Eighteen business figures', async a => { await a.scroll(section('Business')); await a.zoom(section('Business'), 1.12); await a.hold(2); }],
      ['And last, how each sales representative is doing.', 'Results for each sales representative', async a => { await a.unzoom(); await a.point(section('Sales representatives')); await a.hold(); }],
    ] },
  ] },

  // ------------------------------------------------------------------ 3
  { id: 'stock', title: 'Stock', sub: 'What you have, what it is, and when it expires', line: 'Now the heart of the warehouse: stock.', views: [
    { app: 'store', start: 'medicines', beats: [
      ['Every medicine, with its composition, its price, how many units are free to sell, how many are promised to orders, and the next expiry date.', 'Every medicine at a glance', async a => { await a.point('main th:has-text("Available")'); await a.hold(); await a.point('main th:has-text("Reserved")'); await a.hold(); await a.point('main th:has-text("Next expiry")'); await a.hold(); }],
      ['Search by name or composition, or filter to medicines that are low, blocked, or no longer sold.', 'Search, or filter the list', async a => { await a.type('main input[type=search]', 'amox'); await a.hold(); await a.clear('main input[type=search]'); await a.choose('main select', 'low'); await a.hold(); await a.choose('main select', ''); }],
      ['To add a medicine, type its name. Find composition can look the details up in a free public medicine database.', 'Add a medicine', async a => { await a.click(btn('Add medicine')); await a.type(`${D}[name=name]`, 'Loratadine'); await a.point(dbtn('Find composition')); await a.hold(); }],
      ['Or type them from the pack. Either way, a person must check the composition and tick the box before it saves. A wrong composition is a real danger, so that step cannot be skipped.', 'A person always checks the composition', async a => { await a.type(`${D}[name=composition]`, 'Loratadine 10 mg'); await a.type(`${D}[name=strength]`, '10 mg'); await a.type(`${D}[name=price]`, '9.75'); await a.type(`${D}[name=qty]`, '500'); await a.type(`${D}[name=batch_no]`, 'LO-0118'); await a.set(`${D}[name=expiry]`, day(560)); await a.click(`${D}[name=confirmed]`); await a.hold(); await a.click(save); }],
      ['The new medicine has its own page. What is available, reserved and in the building, the price, and its own VAT rate, because some medicines are taxed differently.', 'One page for each medicine', async a => { await a.goto('medicines/5'); await a.ring('main .tiles'); await a.hold(2); await a.unring(); }],
      ['Stock is kept by batch, each with its own expiry date. Count puts right the number on the shelf. Correct takes out damaged units, with a reason.', 'Batches: count them, or correct them', async a => { await a.click(`${section('Batches')} button:has-text("Count")`); await a.type(`${D}[name=counted]`, '1036', { replace: true }); await a.click(save); await a.click(`${section('Batches')} button:has-text("Correct")`); await a.type(`${D}[name=delta]`, '-6'); await a.type(`${D}[name=reason]`, 'Damaged boxes'); await a.click(save); }],
      ['Every change stays in the history, with who made it, when, and why. Price and detail changes are kept as well.', 'A full history: who, when and why', async a => { await a.point(section('Stock history')); await a.ring(`${section('Stock history')} .table`); await a.hold(2); await a.unring(); }],
    ] },
    { app: 'admin', start: 'medicines/8', beats: [
      ['An administrator can edit the price and VAT rate, or stop selling a medicine. It leaves the lists, but its records stay.', 'Edit it, or stop selling it', async a => { await a.click(btn('Edit')); await a.point(`${D}[name=price]`); await a.hold(); await a.point(`${D}[name=vat_pct]`); await a.hold(); await a.click(dbtn('Close')); await a.point(btn('Stop selling')); await a.hold(); }],
    ] },
  ] },

  // ------------------------------------------------------------------ 4
  { id: 'scan', title: 'Scan stock', sub: 'Point the phone at the box', line: 'Typing long codes invites mistakes. So the warehouse can scan.', views: [
    { app: 'store', start: 'scan', beats: [
      ['On an Android phone, press Scan a box and point the camera at the barcode. Here, on a computer, we type the number instead.', 'Scan with the camera, or type the number', async a => { await a.point(btn('Scan a box')); await a.hold(); await a.type('main form input', '01062910000000121728053110AZ-8802'); await a.click('main form button:has-text("Find")'); }],
      ['The first time a box is seen, say which medicine it is. The app remembers it from then on.', 'New barcode: link it once', async a => { await a.type('main label:has(input[name=medicine]) input:not([type=hidden])', 'Azithromycin 250 mg', { pick: true }); await a.click(btn('Link barcode')); }],
      ['Many medicine boxes carry a square code that also holds the batch number and expiry date. The app reads those and fills them in.', 'Batch and expiry are filled in from the code', async a => { await a.ring('main form:has([name=batch_no])'); await a.hold(2); await a.unring(); }],
      ['Say whether you are adding new units, or counting the shelf. The app warns you if the box has expired, or its batch was recalled.', 'Adding, or counting the shelf', async a => { await a.choose('main select[name=mode]', 'add'); await a.type('main [name=qty]', '120'); await a.hold(); await a.set('main [name=expiry]', '2026-05-31'); await a.hold(2); await a.set('main [name=expiry]', '2028-05-31'); }],
      ['Save, and scan the next box.', 'Saved. Next box', async a => { await a.click(btn('Save stock')); await a.hold(); }],
    ] },
  ] },

  // ------------------------------------------------------------------ 5
  { id: 'shipments', title: 'Shipments and reordering', sub: 'What is coming, and what to order next', line: 'Next, stock on its way in, and what to order.', views: [
    { app: 'store', start: 'shipments', beats: [
      ['Each shipment shows its supplier, its medicines, the expected date and the tracking number. Late ones are marked.', 'Every shipment on its way', async a => { await a.point('main tr:has-text("Late")'); await a.ring('main .table >> nth=0'); await a.hold(2); await a.unring(); }],
      ['To add one, choose the supplier, then the medicines and units. Mark it shipped when it leaves.', 'Add a shipment', async a => { await a.click(btn('New shipment')); await a.choose(`${D}[name=supplier_id]`, { label: 'Sample Gulf Supplies' }); await a.set(`${D}[name=expected]`, day(12)); await a.type(pick('medicine_id'), 'Ibuprofen 400 mg', { pick: true }); await a.type(`${D}[name=qty]`, '1200'); await a.click(save); }],
      ['What arrives is not always what was ordered. So when you receive a shipment, you enter what is really in the boxes, even if it came short, or in two batches.', 'Receive what really came', async a => { await a.click('main tr:has-text("Salbutamol") button:has-text("Receive")'); await a.click(dbtn('another batch')); await a.type({ css: `${D}[name=qty]`, i: 0 }, '120', { replace: true }); await a.type({ css: `${D}[name=batch_no]`, i: 0 }, 'SA-0101'); await a.set({ css: `${D}[name=expiry]`, i: 0 }, day(520)); await a.type({ css: `${D}[name=qty]`, i: 1 }, '60', { replace: true }); await a.type({ css: `${D}[name=batch_no]`, i: 1 }, 'SA-0102'); await a.set({ css: `${D}[name=expiry]`, i: 1 }, day(640)); await a.click(save); }],
      ['Stock goes up by itself, and the short delivery is marked: one hundred and eighty arrived, two hundred ordered.', 'Stock goes up, and the shortage is noted', async a => { await a.point('main tr:has-text("ordered") >> nth=-1'); await a.hold(2); }],
      ['Below, the app suggests what to order now. It looks at how fast each medicine sells, the delivery wait, and what is already on its way.', 'What to order now, from your real sales', async a => { await a.scroll(section('Suggested to order')); await a.ring(`${section('Suggested to order')} .table`); await a.hold(2); await a.unring(); }],
      ['Your suppliers are kept here too, with their contact details.', 'Suppliers and their contacts', async a => { await a.point(section('Suppliers')); await a.hold(); }],
    ] },
  ] },

  // ------------------------------------------------------------------ 6
  { id: 'orders', title: 'Orders', sub: 'From a phone call to reserved stock', line: 'Now, selling. Let us take an order.', views: [
    { app: 'sales', start: 'orders', beats: [
      ['The order list can be searched by customer or number, and filtered to what still has to go out, or what is not fully paid.', 'Find any order', async a => { await a.type('main input[type=search]', 'palm'); await a.hold(); await a.clear('main input[type=search]'); await a.choose('main select', 'unpaid'); await a.hold(); await a.choose('main select', ''); }],
      ['For a new order, type a few letters of the customer. The app shows what they owe, their credit limit, and their points.', 'New order: type to find the customer', async a => { await a.click(btn('New order')); await a.type(pick('customer_id'), 'Blue Palm', { pick: true }); await a.ring(`${D}p[aria-live] >> nth=0`); await a.hold(2); await a.unring(); }],
      ['Then the medicine and the units. You see how many are available, and you can add as many lines as you need.', 'Add medicines, and see what is available', async a => { await a.type(pick('medicine_id', 0), 'Paracetamol', { pick: true }); await a.type({ css: `${D}[name=qty]`, i: 0 }, '800'); await a.click(dbtn('Add another')); await a.type(pick('medicine_id', 1), 'Metformin', { pick: true }); await a.type({ css: `${D}[name=qty]`, i: 1 }, '50'); }],
      ['Loyalty points can pay for part of it. The total, with VAT, is worked out as you type, by the same code that writes the invoice.', 'Loyalty points, VAT and a live total', async a => { await a.type(`${D}[name=redeem]`, '500', { replace: true }); await a.ring(`${D}p.num`); await a.hold(2); await a.unring(); }],
      ['Place the order, and the units are reserved at once, from the batch that expires first. Nobody can sell them twice.', 'Placed: the units are reserved at once', async a => { await a.click(save); await a.hold(); await a.zoom('main .invoice .table', 1.25); await a.hold(2); await a.unzoom(); }],
      ['An order is refused if there is not enough stock, if it goes over the credit limit, or if the customer\'s licence has run out.', 'Refused: this customer\'s licence has run out', async a => { await a.goto('orders'); await a.click(btn('New order')); await a.type(pick('customer_id'), 'Oasis', { pick: true }); await a.type(pick('medicine_id'), 'Paracetamol', { pick: true }); await a.type(`${D}[name=qty]`, '20'); await a.click(save); await a.hold(2); }],
    ] },
  ] },

  // ------------------------------------------------------------------ 7
  { id: 'delivery', title: 'Delivery, invoice and payment', sub: 'Every step recorded, down to the fils', line: 'The order is in. Now it goes out, and the money comes in.', setup: async api => { await api('orders', { customer_id: 1, redeem: 500, items: [{ medicine_id: 1, qty: 800 }, { medicine_id: 5, qty: 50 }] }); }, views: [
    { app: 'admin', start: 'orders/18', beats: [
      ['The warehouse prints a delivery note. It shows the batches and a place to sign, but no prices.', 'Delivery note, ready to sign', async a => { await a.point(btn('Print delivery note')); await a.hold(); await a.paper('Print delivery note'); await a.hold(3); await a.back(); }],
      ['Mark it dispatched, and the order confirmation becomes a tax invoice, with your company details and tax number.', 'Dispatched: now it is a tax invoice', async a => { await a.click(btn('Mark dispatched')); await a.zoom('main .invoice .parties', 1.2); await a.hold(2); await a.unzoom(); }],
      ['If the driver could not deliver, bring it back to the warehouse. Otherwise, mark it delivered. The stock goes down, and the customer earns loyalty points.', 'Delivered: stock goes down, points are earned', async a => { await a.point(btn('Back to warehouse')); await a.hold(); await a.click(btn('Mark delivered')); await a.point('main p:has-text("loyalty points")'); await a.hold(); }],
      ['VAT is worked out line by line, because each medicine can have its own rate. The points discount is shared over the lines, so every line adds up to the total.', 'VAT line by line, and it always adds up', async a => { await a.zoom('main .invoice', 1.12); await a.hold(1); await a.point('main .totals'); await a.hold(2); await a.unzoom(); }],
      ['Record a payment with its date, method and reference. Part payments are fine. The order shows what is left, and when it is due.', 'Record a payment, in full or in part', async a => { await a.click(btn('Record payment')); await a.type(`${D}[name=amount]`, '5000', { replace: true }); await a.choose(`${D}[name=method]`, 'bank'); await a.type(`${D}[name=reference]`, 'TT-5120'); await a.click(save); await a.scroll(section('Payments')); await a.point(section('Payments')); }],
      ['When goods come back, say which batch, how many, and whether they are fit to sell. The app makes a tax credit note, lowers what is owed, and takes back the points.', 'Goods returned: a tax credit note is made', async a => { await a.click(btn('Goods returned')); await a.type(`${D}[name=reason]`, 'Wrong item'); await a.type({ css: `${D}[name=qty]`, i: 0 }, '40'); await a.click({ css: `${D}[name=restock]`, i: 0 }); await a.click(save); await a.scroll('main .invoice:visible >> nth=1'); await a.hold(2); }],
      ['Refunds are recorded the same way. And an administrator can correct a payment typed wrongly. Both entries stay on the list, so nothing is hidden.', 'Refunds and corrections, never hidden', async a => { await a.scroll(btn('Correct a payment')); await a.click(btn('Correct a payment')); await a.hold(2); await a.click(dbtn('Close')); }],
    ] },
  ] },

  // ------------------------------------------------------------------ 8
  { id: 'recall', title: 'Batch recall', sub: 'Find every affected customer in seconds', line: 'The most important screen in a medicine business: batch recall.', views: [
    { app: 'store', start: 'medicines/2', beats: [
      ['A supplier warns you about one batch of Amoxicillin. Open the medicine, and press Trace or recall.', 'One bad batch: trace it', async a => { await a.click('main tr:has-text("AM-0342") a:has-text("Trace")'); await a.hold(); }],
      ['Straight away, you see who received it, their phone number, the order, and how many units.', 'Who received it, and how many', async a => { await a.ring('main .tiles'); await a.hold(); await a.unring(); await a.point(section('Orders with this batch')); await a.hold(); }],
      ['Press Recall, and give the reason. The batch stops being sold that moment, and orders waiting for it are held back.', 'Recall: it stops being sold at once', async a => { await a.click(btn('Recall this batch')); await a.type(`${D}[name=reason]`, 'Supplier safety notice'); await a.click(save); await a.hold(2); }],
      ['An order that was waiting for that batch cannot leave. One press picks other batches instead, and it is ready again.', 'A waiting order takes other batches', async a => { await a.goto('orders/14'); await a.point('main p.error'); await a.hold(2); await a.click(btn('Pick other batches')); await a.hold(); }],
    ] },
    { app: 'sales', start: 'messages', beats: [
      ['A notice is written for every buyer, and placed at the top of the messages list, ready for your staff to send.', 'A notice for every buyer, ready to send', async a => { await a.ring('main .table >> nth=0'); await a.hold(3); await a.unring(); }],
    ] },
    { app: 'admin', start: 'batches/3', beats: [
      ['If the recall was a mistake, an administrator can cancel it. Anyone already told gets a correction.', 'A mistake can be undone', async a => { await a.click(btn('Cancel recall')); await a.hold(); }],
    ] },
  ] },

  // ------------------------------------------------------------------ 9
  { id: 'customers', title: 'Customers and loyalty', sub: 'Everything about a customer on one page', line: 'Behind every order is a customer.', views: [
    { app: 'sales', start: 'customers', beats: [
      ['The list shows who is active, at risk or lapsed, their loyalty tier and points, and what they owe. Licences close to ending are marked.', 'Segments, tiers, points and money owed', async a => { await a.point('main th:has-text("Segment")'); await a.hold(); await a.point('main th:has-text("Owes")'); await a.hold(); await a.point('main tr:has-text("Licence ends")'); await a.hold(); }],
      ['Filter it to your own customers, or to those who owe money.', 'Only mine, or only those who owe', async a => { await a.choose('main select', 'mine'); await a.hold(); await a.choose('main select', 'owing'); await a.hold(); await a.choose('main select', ''); }],
      ['Adding a customer takes a minute: contact details, tax number, licence and its expiry date, and whether they agreed to receive offers.', 'Add a customer', async a => { await a.click(btn('Add customer')); await a.type(`${D}[name=name]`, 'Harbour Pharmacy'); await a.type(`${D}[name=phone]`, '050 000 0099'); await a.choose(`${D}[name=emirate]`, 'Dubai'); await a.click(`${D}[name=consent]`); await a.hold(); await a.click(save); }],
      ['Each customer has one page. What they owe, their credit limit, segment, tier and points, with tasks and orders below.', 'One page for each customer', async a => { await a.goto('customers/1'); await a.ring('main .tiles'); await a.hold(2); await a.unring(); }],
      ['Log every call and visit, so whoever speaks to them next knows the story.', 'Log each call and visit', async a => { await a.click(btn('Log contact')); await a.choose(`${D}[name=kind]`, 'call'); await a.type(`${D}[name=body]`, 'Wants delivery before noon'); await a.click(save); await a.scroll(section('Contact history')); await a.hold(); }],
      ['The loyalty history shows points earned, points used, and when they run out. Bigger yearly spending reaches the silver and gold tiers, which earn faster.', 'Loyalty points, earned and used', async a => { await a.scroll(section('Loyalty history')); await a.ring(section('Loyalty history')); await a.hold(2); await a.unring(); }],
      ['Referral QR makes a personal code for this customer. When a new pharmacy joins through it, and buys, the customer earns a bonus. A general sign-up code is on the customers screen, for your counter.', 'A referral code for each customer', async a => { await a.click(btn('Referral QR')); await a.hold(2); await a.click(save); }],
    ] },
    { join: true, beats: [
      ['The code opens this public sign-up page. New customers register themselves, and choose whether to receive offers.', 'The public sign-up page', async a => { await a.type('[name=name]', 'Palm Court Clinic'); await a.type('[name=phone]', '050 000 0123'); await a.click('[name=consent]'); await a.click('button[type=submit]'); await a.hold(); }],
    ] },
  ] },

  // ------------------------------------------------------------------ 10
  { id: 'quotes', title: 'Quotations', sub: 'A price in writing, one press from an order', line: 'Not every sale starts with an order. Some start with a price.', views: [
    { app: 'admin', start: 'quotes', beats: [
      ['A quotation is filled in like an order, and an administrator can offer a special price. It holds that price for a set number of days, and reserves no stock.', 'New quotation, with a special price', async a => { await a.click(btn('New quotation')); await a.type(pick('customer_id'), 'Marina', { pick: true }); await a.type(pick('medicine_id'), 'Omeprazole', { pick: true }); await a.type(`${D}[name=qty]`, '100'); await a.type(`${D}[name=price]`, '20.50', { replace: true }); await a.hold(); await a.click(save); }],
      ['Print it, or press Send on WhatsApp, which opens a message with every line already written.', 'Print it, or send it on WhatsApp', async a => { await a.point('main a:has-text("Send on WhatsApp")'); await a.hold(2); await a.point(btn('Print')); await a.hold(); }],
      ['When the customer says yes, one press turns it into a real order.', 'One press turns it into an order', async a => { await a.click(btn('Turn into order')); await a.hold(2); }],
    ] },
  ] },

  // ------------------------------------------------------------------ 11
  { id: 'follow', title: 'Follow-ups and pipeline', sub: 'Nobody is forgotten, and no deal goes quiet', line: 'Good selling is mostly remembering.', views: [
    { app: 'sales', start: 'tasks', beats: [
      ['Follow-ups are your to-do list. Overdue ones are marked. See only yours, or everyone\'s.', 'Follow-ups: yours, or everyone\'s', async a => { await a.point('main tr:has-text("Overdue")'); await a.hold(); await a.choose('main select', 'all'); await a.hold(); await a.choose('main select', 'mine'); }],
      ['Add one by hand, or let the app do it: it creates follow-ups for new customers, repeat orders and recalls.', 'Add your own; the app adds others', async a => { await a.click(btn('Add task')); await a.type(`${D}[name=title]`, 'Send the vitamin price list'); await a.click(save); await a.hold(); }],
      ['Mark it done, and it moves to the finished list. Reopen it if you need to.', 'Done, and reopened if needed', async a => { await a.click('main tr:has-text("Send the new price list") button:has-text("Mark done")'); await a.hold(); await a.point('main button:has-text("Reopen") >> nth=0'); }],
      ['The pipeline holds bigger deals. Each one has a value and a stage: new, qualified, proposal, won or lost. Add an opportunity, change its stage, and the totals move.', 'The pipeline: deals by stage', async a => { await a.nav('Pipeline'); await a.point(btn('New opportunity')); await a.hold(); await a.point('main .tiles'); await a.hold(); await a.choose('main tr:has-text("Monthly paracetamol") select', 'won'); await a.hold(2); }],
    ] },
  ] },

  // ------------------------------------------------------------------ 12
  { id: 'messages', title: 'Messages', sub: 'Written by the app, sent by your staff', line: 'The app writes the messages. Your staff send them.', views: [
    { app: 'sales', start: 'messages', beats: [
      ['Nothing is ever sent by itself. Open a message in WhatsApp or email, send it from your own account, then mark it as sent, or discard it.', 'Nothing is sent automatically', async a => { await a.point('main a:has-text("Open WhatsApp") >> nth=0'); await a.hold(2); await a.click('main button:has-text("Mark sent") >> nth=0'); await a.hold(); }],
      ['A campaign writes one offer to a whole group, such as customers at risk of leaving. Only those who agreed to receive offers are included.', 'Campaigns: only for those who agreed', async a => { await a.click(btn('New campaign')); await a.choose(`${D}[name=segment]`, 'Active'); await a.type(`${D}[name=body]`, 'This week: 5% off Omeprazole.'); await a.click(save); await a.hold(2); }],
    ] },
  ] },

  // ------------------------------------------------------------------ 13
  { id: 'settings', title: 'Settings', sub: 'Your rules, your staff, your data', line: 'Administrators have one more screen: settings.', setup: async api => { await api('medicines/6', { price: 22.25 }, 'PATCH'); await api('medicines/3', { reorder_level: 250 }, 'PATCH'); await api('customers/1', { credit_limit: 60000 }, 'PATCH'); }, views: [
    { app: 'admin', start: 'settings', beats: [
      ['First, your company details, which are printed on every invoice: name, address, tax number and bank details.', 'Company details for invoices', async a => { await a.ring(section('Company details')); await a.hold(2); await a.unring(); }],
      ['Then your rules. The usual VAT rate, days to pay, ordering, and how loyalty works. The starting values are only suggestions, so please check them with your accountant.', 'Fifteen rules you can change', async a => { await a.scroll(section('Tax, payments')); await a.ring(section('Tax, payments')); await a.hold(2); await a.unring(); }],
      ['Add staff, choose their role, reset a forgotten password, or switch off someone who has left.', 'Staff logins and roles', async a => { await a.scroll(section('Staff')); await a.point(`${section('Staff')} button:has-text("Reset sign-in") >> nth=0`); await a.hold(); await a.point(`${section('Staff')} button:has-text("Switch off") >> nth=0`); await a.hold(); await a.point(btn('Add staff login')); }],
      ['Download a backup at any time. Bring in your medicines and customers from a spreadsheet file.', 'Backup, and bring your data in', async a => { await a.scroll(section('Backup')); await a.point(btn('Download a backup')); await a.hold(); await a.point(btn('Import medicines')); }],
      ['If even one row is wrong, nothing is saved, and the app lists exactly what to fix.', 'Import: all rows are right, or nothing is saved', async a => { await a.click(btn('Import medicines')); await a.file(`${D}input[type=file]`, 'medicines.csv', `name,composition,price,quantity,batch_no,expiry\nAspirin,Acetylsalicylic acid 75 mg,6.50,400,AS-0021,${day(500)}\nLosartan,,14.25,200,LS-0107,${day(400)}\nFolic acid,Folic acid 5 mg,4.00,300,FA-0310,31/12/2027\n`); await a.click(save); await a.hold(2); await a.click(dbtn('Close')); }],
      ['Take data out just as easily: eight exports that open in Excel, from stock and orders to payments and points.', 'Eight exports for Excel', async a => { await a.scroll(section('Take data out')); await a.ring(`${section('Take data out')} .actions`); await a.hold(2); await a.unring(); }],
      ['Who changed what lists every important change, with the old value and the new one.', 'Who changed what', async a => { await a.scroll(section('Who changed what')); await a.ring(section('Who changed what')); await a.hold(2); await a.unring(); }],
      ['And connections tells you whether the medicine search, and the WhatsApp bot feed, are set up.', 'Connections: what is switched on', async a => { await a.point(section('Connections')); await a.hold(2); }],
    ] },
  ] },

  // ------------------------------------------------------------------ 14
  { id: 'account', title: 'My account', sub: 'Your password, and a second lock', line: 'Each person looks after their own sign-in.', views: [
    { app: 'sales', start: 'account', beats: [
      ['Change your password here, and your other devices are signed out.', 'Change your password', async a => { await a.click(btn('Change password')); await a.hold(2); await a.click(dbtn('Close')); }],
      ['Two-step sign-in adds a second lock. Scan the code with an authenticator app on your phone, then type the six digits it shows.', 'Two-step sign-in', async a => { await a.click(btn('Turn on')); await a.type(`${D}[name=password]`, 'demo-password-local'); await a.click(save); await a.hold(2); await a.code(`${D}[name=code]`); await a.click(save); }],
      ['You also get eight backup codes, in case you lose the phone. Write them down, and keep them safe.', 'Eight backup codes for a lost phone', async a => { await a.hold(3); await a.click(save); }],
      ['From now on, a stolen password alone is not enough to get in.', 'A stolen password is no longer enough', async a => { await a.click('.side button:has-text("Sign out")'); await a.type('[name=email]', 'sales@example.test'); await a.type('[name=password]', 'demo-password-local'); await a.click('button[type=submit]'); await a.point('[name=code]'); await a.hold(); }],
    ] },
  ] },

  // ------------------------------------------------------------------ 15
  { id: 'phone', title: 'On a phone', sub: 'The same app, in your pocket', line: 'Everything you have seen also works on a phone.', views: [
    { phone: 'store', start: 'dashboard', points: ['Same app, same data', 'Menu opens with one tap', 'Lists turn into cards', 'Add it to the home screen'], beats: [
      ['It is the same app, with the same data. Nothing scrolls sideways, and the buttons are big enough for a thumb.', 'The same app, on a small screen', async a => { await a.scrollBy(420); await a.hold(); await a.scrollBy(-420); }],
      ['The menu opens with one tap.', 'The menu, one tap away', async a => { await a.click('.menu'); await a.hold(); await a.click('nav a:text-is("Stock")'); }],
      ['Tables turn into cards that are easy to read while walking the shelves.', 'Tables become cards', async a => { await a.scrollBy(380); await a.hold(); await a.scrollBy(-380); }],
      ['It can be added to the home screen, and opened like any other app. It needs an internet connection.', 'Add it to your home screen', async a => { await a.click('.menu'); await a.click('nav a:text-is("Scan stock")'); await a.hold(2); }],
    ] },
  ] },

  // ------------------------------------------------------------------ 16
  { id: 'server', title: 'Behind the screens', sub: 'One small server, one database file', line: 'Now the part nobody sees: the engine behind the screens.', views: [
    { slide: 'architecture', beats: [
      ['Computers, phones, and later a WhatsApp bot, all talk to one small server.', 'Everything talks to one server'],
      ['The server checks every request, then reads or writes a single database file. A copy of that file is made every day.', 'One server, one database file, daily copies'],
      ['It uses only two outside packages, and there is nothing to build. That keeps it cheap to host, and simple to look after.', 'Two outside packages, and no build step'],
    ] },
    { slide: 'code', beats: [
      ['The code is split by job. One file for the business rules, one for reports, one for sign-in, one for backups, and so on. A new developer can find their way quickly.', 'Twelve server files, each with one job'],
    ] },
    { slide: 'order', beats: [
      ['Take one order. The server checks the person\'s role, the customer\'s licence, and the stock, taking the earliest expiry first.', 'What happens when you press Place order'],
      ['It works out the VAT line by line, applies the points, and checks the credit limit. Then it saves everything together. If one step fails, nothing is saved, so the records are never left half done.', 'Everything is saved, or nothing is'],
    ] },
    { slide: 'database', beats: [
      ['The database has twenty-five tables, covering stock, sales, money, customers, and the people who use the app.', 'Twenty-five linked tables'],
      ['Money is stored in whole fils, never in fractions, so rounding cannot make money appear or vanish. Dates follow UAE time.', 'Money in whole fils, dates in UAE time'],
    ] },
  ] },

  // ------------------------------------------------------------------ 17
  { id: 'security', title: 'Security and backups', sub: 'Protecting your records', line: 'These are your customers and your money, so the server is careful.', views: [
    { slide: 'security', beats: [
      ['Passwords are scrambled before they are stored, and cannot be read back. Sign-ins end after twelve hours.', 'Passwords are never stored as text'],
      ['Too many wrong tries, and the door closes for fifteen minutes. The browser is told to run only the app\'s own code.', 'Guessing is blocked, and so is foreign code'],
    ] },
    { slide: 'roles', beats: [
      ['Roles are enforced on the server. Here a warehouse login asks for the settings change log, and gets a plain refusal.', 'Roles are checked on the server'],
    ] },
    { slide: 'backups', beats: [
      ['A backup is made every day, and checked before it counts. The last fourteen are kept. Download one regularly too, because the daily copies sit on the same disk.', 'A checked backup every day, fourteen kept'],
      ['When the app is updated, it first keeps a copy of the old database, then upgrades it. This was tested on databases made by the older version.', 'Updates keep a copy of the old data'],
    ] },
  ] },

  // ------------------------------------------------------------------ 18
  { id: 'bot', title: 'WhatsApp bot feed', sub: 'Ready for a bot, when you have one', line: 'The app is also ready for a WhatsApp bot.', views: [
    { slide: 'botread', beats: [
      ['A bot can ask what is in stock. It gets the name, the price, the VAT rate, and the units really free to sell. Expired, recalled and reserved units are left out.', 'The bot asks: what is in stock?'],
    ] },
    { slide: 'botwrite', beats: [
      ['It can also pass on an enquiry. The app saves the message, adds a new customer if the number is unknown, and creates a follow-up for your staff.', 'The bot passes on an enquiry'],
      ['The bot can never change stock. And the bot itself is not built yet: this is the connection waiting for it.', 'The bot itself is a later step'],
    ] },
  ] },

  // ------------------------------------------------------------------ 19
  { id: 'quality', title: 'Tested and fast', sub: 'Checked, not just promised', line: 'How do we know it works? It is tested.', views: [
    { slide: 'tests', beats: [
      ['Sixty-three automatic tests check the rules you have seen, and all of them pass. One plays out thousands of random actions, and checks that stock, money and points always add up.', 'Sixty-three tests, all passing'],
    ] },
    { slide: 'speed', beats: [
      ['It was also loaded with two thousand medicines, three thousand customers and ten thousand orders. The server still answered every main screen in less than a tenth of a second.', 'Still quick with 10,000 orders'],
    ] },
  ] },

  // ------------------------------------------------------------------ closing
  { id: 'end', title: 'What comes next', sub: 'What it does today, and what it does not', line: 'Finally, what the app does not do yet.', views: [
    { slide: 'notyet', beats: [
      ['It does not send messages by itself. It has no link to a separate accounts system, and no official UAE electronic invoicing.', 'Not included yet'],
      ['Before real use, please confirm the VAT rates with your accountant, and choose where to host it.', 'Before you start using it'],
    ] },
    { slide: 'outro', beats: [
      ['Stock, orders, customers and payments, in one place, with a record of everything. That is Vitals CRM.', 'Vitals CRM'],
    ] },
  ] },
];
