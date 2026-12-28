// The drawn slides. Each returns HTML; anything with data-b appears during that beat, in order of data-d. Figures come from facts.json.
const esc = s => String(s).replace(/[&<>]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' })[c]);
const at = (b, d = 0) => `data-b="${b}" data-d="${d}"`;
const head = (t, s) => `<h2 ${at(0)}>${t}</h2>${s ? `<p class="lead" ${at(0, 1)}>${s}</p>` : ''}`;
const box = (x, y, w, h, b, d, title, text = '', kind = '') => `<div class="box ${kind}" style="left:${x}px;top:${y}px;width:${w}px;height:${h}px" ${at(b, d)}><b>${title}</b>${text ? `<span>${text}</span>` : ''}</div>`;
const line = (x1, y1, x2, y2, b, d) => `<path class="wire" pathLength="1" d="M${x1} ${y1} C${(x1 + x2) / 2} ${y1} ${(x1 + x2) / 2} ${y2} ${x2} ${y2}" data-line data-b="${b}" data-d="${d}"/>`;
const code = (rows, b, from = 0) => rows.map((r, n) => `<div class="row" ${at(b, from + n)}>${r || '&nbsp;'}</div>`).join('');
const term = (title, inner, style = '') => `<div class="term" style="${style}" ${at(0, 1)}><header>${title}</header><div class="lines">${inner}</div></div>`;

export const slides = {
  map: () => `<h2 class="mid" ${at(0)}>What is in this video</h2><div class="grid4">${['Signing in and roles', 'Dashboard', 'Stock', 'Scan stock', 'Shipments and reordering', 'Orders', 'Delivery, invoice, payment', 'Batch recall', 'Customers and loyalty', 'Quotations', 'Follow-ups and pipeline', 'Messages', 'Settings', 'My account', 'On a phone']
    .map((t, n) => `<div class="chip" ${at(0, 2 + n)}>${t}</div>`).join('')}</div><div class="grid4 two">${['Server and database', 'Security and backups', 'WhatsApp bot feed', 'Tests and speed'].map((t, n) => `<div class="chip bright" ${at(1, n)}>${t}</div>`).join('')}</div>`,

  architecture: f => `${head('How the parts fit together')}<svg class="wires" viewBox="0 0 1600 900">
    ${line(400, 285, 610, 420, 0, 3)}${line(400, 450, 610, 450, 0, 4)}${line(400, 615, 610, 480, 0, 5)}${line(990, 450, 1200, 330, 1, 1)}${line(1360, 410, 1360, 540, 1, 3)}</svg>
    ${box(60, 225, 340, 120, 0, 1, 'Computers', 'any modern browser')}${box(60, 390, 340, 120, 0, 2, 'Phones', 'the same address')}${box(60, 555, 340, 120, 0, 3, 'WhatsApp bot', 'later, with its own key', 'dash')}
    ${box(610, 350, 380, 200, 0, 6, 'The server', `Node.js, ${f.api} actions,<br>each with its allowed roles`, 'bright')}
    ${box(1200, 250, 340, 160, 1, 2, 'The database', `one SQLite file,<br>${f.tables.length} tables`)}${box(1200, 540, 340, 130, 1, 4, 'Daily copies', 'the newest 14 are kept')}
    <div class="strip" ${at(2)}><span><b>${f.packages.length}</b> outside packages</span><span><b>1</b> server to run</span><span><b>0</b> build steps</span></div>`,

  code: () => `${head('One job for each file')}<div class="files">${[['server', 'answers requests, sign-in, sign-up page, bot'], ['api', 'the list of actions, and who may use each'], ['domain', 'business rules: stock, orders, points, recalls'], ['records', 'checks what people type'], ['reports', 'dashboard figures and charts'], ['db', 'the tables, and upgrades of older files'],
    ['auth', 'passwords, sign-ins, limits on guessing'], ['account', 'own password and two-step sign-in'], ['backup', 'daily and downloaded copies'], ['import', 'spreadsheets in, all or nothing'], ['csv', 'reads and writes spreadsheet files'], ['lookup', 'finds a composition by name']].map(([n, t], k) => `<div class="file" ${at(0, 1 + k)}><code>${n}.js</code><span>${t}</span></div>`).join('')}</div>`,

  order: () => `${head('One press on Place order')}<div class="steps">${[['Role', 'May this person sell?', 0], ['Licence', 'Has the customer’s run out?', 0], ['Stock', 'Earliest expiry first', 0], ['VAT and points', 'Line by line', 1], ['Credit limit', 'Would this go over?', 1], ['Save', 'All together, or not at all', 1]]
    .map(([t, s, b], n) => `<div class="step ${n === 5 ? 'bright' : ''}" ${at(b, (n % 3) * 3 + 1)}><i>${n + 1}</i><b>${t}</b><span>${s}</span></div>`).join('')}</div>`,

  database: f => {
    const groups = { Stock: ['medicines', 'batches', 'movements', 'suppliers', 'shipments', 'shipment_items'], Sales: ['orders', 'order_items', 'allocations', 'quotes', 'quote_items', 'deals'], Money: ['payments', 'credit_notes', 'credit_note_items', 'points'], Customers: ['customers', 'interactions', 'tasks', 'messages'], 'The app': ['users', 'sessions', 'settings', 'company', 'changes'] };
    const missing = f.tables.filter(t => !Object.values(groups).flat().includes(t)); if (missing.length) throw new Error(`tables not on the slide: ${missing}`);
    return `${head(`${f.tables.length} linked tables`)}<div class="cols">${Object.entries(groups).map(([g, ts], n) => `<div class="col" ${at(0, 1 + n * 2)}><b>${g}</b>${ts.map(t => `<code>${t}</code>`).join('')}</div>`).join('')}</div>
      <div class="strip" ${at(1)}><span><b>AED 8.50</b> is stored as <b>850</b> fils</span><span>Days start and end in <b>UAE time</b></span></div>`;
  },

  security: f => `${head('How sign-ins are protected')}${term('What the database holds for one password', code([`<em>pass</em>  ${esc(f.password)}…`], 0, 2), 'left:60px;top:170px;width:1480px;height:170px')}
    ${term('Nine wrong passwords in a row', code([...f.tries.slice(-3).map(([s, m], n) => `<em>try ${n + 7}</em>  ${s}  ${esc(m)}`)], 1, 0), 'left:60px;top:380px;width:720px;height:335px;font-size:25px').replace(`${at(0, 1)}`, at(1))}
    ${term('What the browser is told', code(f.csp.split('; ').map(esc), 1, 4), 'left:820px;top:380px;width:720px;height:335px;font-size:25px').replace(`${at(0, 1)}`, at(1, 3))}
    <div class="strip" ${at(1, 8)}><span>Sign-ins end after <b>12 hours</b></span><span>Second step with a <b>phone code</b></span></div>`,

  roles: f => `${head('Who can do what')}<table class="matrix" ${at(0, 1)}><tr><th></th><th>Admin</th><th>Sales</th><th>Warehouse</th></tr>${[['See stock and orders', 1, 1, 1], ['Take orders and payments', 1, 1, 0], ['Receive, count and recall stock', 1, 0, 1], ['Dispatch and deliver', 1, 0, 1], ['See sales figures', 1, 1, 0], ['Change prices and VAT rates', 1, 0, 0], ['Settings, staff and backups', 1, 0, 0]]
    .map(([t, ...r]) => `<tr><td>${t}</td>${r.map(x => `<td>${x ? '<b>Yes</b>' : '<span>No</span>'}</td>`).join('')}</tr>`).join('')}</table>
    ${term('Warehouse login asks for the change log', code([`<em>GET</em>  /api/changes`, `${f.refused.status}  ${esc(f.refused.body.error)}`], 0, 7), 'left:60px;top:690px;width:1480px;height:180px').replace(at(0, 1), at(0, 6))}`,

  backups: f => `${head('A copy every day')}<div class="days">${Array.from({ length: 14 }, (_, n) => `<div class="day ${n === 13 ? 'bright' : ''}" ${at(0, 1 + n * .6)}><span>${n === 13 ? 'Today' : `${13 - n} ${n === 12 ? 'day' : 'days'} ago`}</span></div>`).join('')}</div>
    <p class="note" ${at(0, 11)}>Today’s file on the test server: <code>${esc(f.backups[0])}</code>. Each copy is checked for damage before it gets its name.</p>
    <svg class="wires" viewBox="0 0 1600 900">${line(500, 665, 610, 665, 1, 2)}${line(990, 665, 1100, 665, 1, 4)}</svg>
    ${box(60, 590, 440, 150, 1, 0, 'Old database', 'from the earlier version')}${box(610, 590, 380, 150, 1, 3, 'A copy is kept', 'before anything changes')}${box(1100, 590, 440, 150, 1, 5, 'Upgraded', 'every record checked in tests', 'bright')}`,

  botread: f => `${head('The bot asks')}${term('Request', code([`<em>GET</em>  /api/bot/products?q=amox`, `Authorization: Bearer ••••••••`], 0, 2), 'left:60px;top:150px;width:1480px;height:195px')}
    ${term('Answer from the server', code(Object.entries(f.products[0]).filter(([k]) => k !== 'id').map(([k, v]) => `<em>${k}</em>  ${esc(v)}`), 0, 7), 'left:60px;top:375px;width:1480px;height:480px').replace(at(0, 1), at(0, 5))}`,

  botwrite: f => `${head('The bot passes on an enquiry')}${term('Request', code([`<em>POST</em>  /api/bot/enquiry`, `<em>name</em>  Cedar Pharmacy`, `<em>message</em>  Can I order 20 Omeprazole?`], 0, 2), 'left:60px;top:170px;width:1480px;height:255px')}
    ${box(60, 470, 470, 150, 0, 7, 'Message saved', 'in the contact history')}${box(565, 470, 470, 150, 0, 9, 'New customer', 'added as a lead')}${box(1070, 470, 470, 150, 0, 11, 'Follow-up made', 'for your staff, due today', 'bright')}
    <div class="strip" ${at(1)}><span>Without the key: <b>${f.noKey}, not allowed</b></span><span>Stock changes the bot can make: <b>none</b></span></div>`,

  tests: f => { if (f.tests.fail) throw new Error('tests fail'); return `<div class="big" ${at(0)}><b data-count="${f.tests.pass}">0</b><span>automatic tests, <br>all passing</span></div><div class="roll" ${at(0, 1)}><div data-roll>${f.tests.names.map(n => `<div class="row"><em>✓</em>  ${esc(n[0].toUpperCase() + n.slice(1))}</div>`).join('')}</div></div>`; },

  speed: f => { const max = 100; return `${head('How long the server takes to answer', `${f.size.medicines.toLocaleString('en')} medicines, ${f.size.customers.toLocaleString('en')} customers and ${f.size.orders.toLocaleString('en')} orders, measured on the test machine`)}
    <div class="speeds">${Object.entries(f.speed).map(([k, v], n) => `<div class="speed" ${at(0, 2 + n * 2)}><span>${k}</span><div class="track"><i data-grow="${v / max}" data-b="0" data-d="${3 + n * 2}"></i></div><b>${v} ms</b></div>`).join('')}</div><p class="note low" ${at(0, 13)}>The full width of a bar is 100 ms, a tenth of a second.</p>`; },

  notyet: () => `${head('Not included yet')}<div class="files one">${['Sending WhatsApp, text or email messages by itself', 'A link to a separate accounts system', 'Official UAE electronic invoicing', 'The WhatsApp bot itself'].map((t, n) => `<div class="file" ${at(0, 1 + n * 2)}><span>${t}</span></div>`).join('')}</div>
    <h2 class="second" ${at(1)}>Before real use</h2><div class="files one low">${['Confirm the VAT rate of each medicine with your accountant', 'Confirm the loyalty and payment rules in Settings', 'Choose where to host it, with a disk that is kept'].map((t, n) => `<div class="file bright" ${at(1, 1 + n * 2)}><span>${t}</span></div>`).join('')}</div>`,

  outro: () => `<div class="end"><h1 ${at(0)}>Vitals CRM</h1><p ${at(0, 3)}>Stock, orders, customers and payments in one place</p></div>`,
};
