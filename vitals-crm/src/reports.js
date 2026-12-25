// Figures for the dashboard. Sales are before VAT and less returned goods.
import { all, get } from './db.js';
import * as d from './domain.js';

const LEFT = 'MAX(total-credited-paid,0)';

/** The last six UAE calendar months, oldest first. */
function lastMonths() {
  const [year, month] = d.today().split('-').map(Number);
  return [5, 4, 3, 2, 1, 0].map(back => new Date(Date.UTC(year, month - 1 - back, 1)).toISOString().slice(0, 7));
}

export function reports(db, role) {
  const medicines = d.stock(db).filter(m => !m.archived);
  const usual = {
    stock_levels: medicines.map(m => ({ name: m.name, available: m.available, low: m.available <= m.reorder_level })).sort((a, b) => b.available - a.available),
    low_stock: medicines.filter(m => m.available <= m.reorder_level).sort((a, b) => a.available - b.available)
      .map(m => ({ id: m.id, name: m.name, available: m.available, reorder_level: m.reorder_level })),
    expiring: all(db, `SELECT b.id, m.name, b.batch_no, b.expiry, b.qty FROM batches b JOIN medicines m ON m.id=b.medicine_id
      WHERE b.qty>0 AND b.expiry<=? ORDER BY b.expiry`, d.today(90)),
    recalled: all(db, `SELECT b.id, m.name, b.batch_no, b.qty FROM batches b JOIN medicines m ON m.id=b.medicine_id
      WHERE b.recalled_at IS NOT NULL AND b.qty>0 ORDER BY b.recalled_at`),
    to_send: all(db, `SELECT o.id, c.name customer, c.emirate, o.status, o.created_at, SUM(i.qty) units FROM orders o JOIN customers c ON c.id=o.customer_id
      JOIN order_items i ON i.order_id=o.id WHERE o.status IN('reserved','dispatched') GROUP BY o.id ORDER BY o.status DESC, o.id`),
    arriving: all(db, `SELECT s.id, p.name supplier, s.expected FROM shipments s JOIN suppliers p ON p.id=s.supplier_id
      WHERE s.status IN('ordered','shipped') AND s.expected<=? ORDER BY s.expected`, d.today(7)),
  };
  if (role === 'warehouse') return usual;

  const one = (sql, ...p) => get(db, sql, ...p).n ?? 0;
  const delivered = "FROM orders WHERE status='delivered'";
  const byMonth = sql => Object.fromEntries(all(db, sql).map(r => [r.month, r.n]));
  const sold = byMonth(`SELECT substr(datetime(delivered_at,'+4 hours'),1,7) month, SUM(subtotal-discount) n ${delivered} GROUP BY month`);
  const returned = byMonth("SELECT substr(datetime(at,'+4 hours'),1,7) month, SUM(net) n FROM credit_notes GROUP BY month");
  const joined = byMonth("SELECT substr(datetime(created_at,'+4 hours'),1,7) month, COUNT(*) n FROM customers GROUP BY month");
  const customers = one('SELECT COUNT(*) n FROM customers');
  const net = one(`SELECT SUM(subtotal-discount-credited_net) n ${delivered}`), orders = one(`SELECT COUNT(*) n ${delivered}`);
  const buyers = one(`SELECT COUNT(DISTINCT customer_id) n ${delivered}`);
  const sellable = d.today();
  return {
    ...usual,
    monthly_sales: lastMonths().map(m => ({ month: m, sales_aed: ((sold[m] ?? 0) - (returned[m] ?? 0)) / 100 })),
    monthly_customers: lastMonths().map(m => ({ month: m, customers: joined[m] ?? 0 })),
    pipeline: all(db, "SELECT stage, COUNT(*) deals, SUM(value)/100.0 value_aed FROM deals WHERE stage<>'lost' GROUP BY stage"),
    totals: {
      sales_aed: net / 100,
      average_order_aed: orders ? Math.round(net / orders) / 100 : 0,
      unpaid_aed: one(`SELECT SUM(${LEFT}) n ${delivered}`) / 100,
      ...(role === 'admin' ? {
        stock_value_cost_aed: one('SELECT SUM(qty*cost) n FROM batches WHERE expiry>? AND recalled_at IS NULL', sellable) / 100,
        blocked_stock_cost_aed: one('SELECT SUM(qty*cost) n FROM batches WHERE expiry<=? OR recalled_at IS NOT NULL', sellable) / 100,
      } : {}),
      orders: one("SELECT COUNT(*) n FROM orders WHERE status<>'cancelled'"),
      open_orders: usual.to_send.length,
      customers,
      new_leads_30d: one("SELECT COUNT(*) n FROM customers WHERE created_at>datetime('now','-30 days')"),
      leads_converted_pct: Math.round(100 * buyers / (customers || 1)),
      repeat_customers: one(`SELECT COUNT(*) n FROM (SELECT customer_id ${delivered} GROUP BY customer_id HAVING COUNT(*)>1)`),
      customer_value_aed: buyers ? Math.round(net / buyers) / 100 : 0,
      orders_per_customer: buyers ? Math.round(10 * orders / buyers) / 10 : 0,
      whatsapp_enquiries: one("SELECT COUNT(*) n FROM interactions WHERE kind='whatsapp'"),
      loyalty_members: one('SELECT COUNT(DISTINCT customer_id) n FROM points'),
      active_loyalty_members_90d: one("SELECT COUNT(DISTINCT customer_id) n FROM points WHERE at>datetime('now','-90 days')"),
      points_issued: one('SELECT SUM(delta) n FROM points WHERE delta>0 AND expires IS NOT NULL'),
      points_redeemed: one("SELECT SUM(redeemed) n FROM orders WHERE status<>'cancelled'"),
    },
    overdue: d.overdue(db),
    refunds: d.refundsDue(db),
    licences: all(db, 'SELECT id, name, licence_no, licence_expiry FROM customers WHERE licence_expiry<=? ORDER BY licence_expiry', d.today(60)),
    reps: all(db, `SELECT u.name, COUNT(o.id) orders, COALESCE(SUM(o.subtotal-o.discount-o.credited_net),0)/100.0 sales_aed,
      (SELECT COUNT(*) FROM tasks t WHERE t.rep_id=u.id AND t.done=0) open_tasks
      FROM users u LEFT JOIN orders o ON o.rep_id=u.id AND o.status='delivered' WHERE u.role IN('sales','admin') AND u.active=1 GROUP BY u.id ORDER BY sales_aed DESC`),
    top_medicines: all(db, `SELECT m.name, SUM(i.qty-COALESCE(r.qty,0)) units, SUM(i.qty*i.price-i.discount-COALESCE(r.net,0))/100.0 value_aed
      FROM order_items i JOIN orders o ON o.id=i.order_id JOIN medicines m ON m.id=i.medicine_id
      LEFT JOIN (SELECT item_id, SUM(qty) qty, SUM(net) net FROM credit_note_items GROUP BY item_id) r ON r.item_id=i.id
      WHERE o.status='delivered' GROUP BY m.id ORDER BY value_aed DESC LIMIT 10`),
  };
}
