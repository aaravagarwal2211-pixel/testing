// Builds a database with the ORIGINAL code, holding the awkward cases an upgrade must cope with.
import { open, get, insert, run } from './src/db.js'; import * as d from './src/domain.js'; import { hashPassword } from './src/auth.js';
import { rmSync } from 'node:fs';
const f=process.argv[2]; rmSync(f,{force:true}); const db=open(f);
const mk=(name,email,role)=>insert(db,'users',{name,email,pass:hashPassword('demo-password-local'),role});
const admin=mk('Admin','admin@example.test','admin'), sales=mk('Sales','sales@example.test','sales'), wh=mk('Store','store@example.test','warehouse');
const m=(name,price)=>insert(db,'medicines',{name,composition:name+' 500 mg',price,source:'Old data'});
const a=m('Alpha',1000), b=m('Beta',2500);
d.addStock(db,{medicine_id:a,batch_no:'A1',expiry:'2099-01-01',qty:2000,cost:400},wh);
d.addStock(db,{medicine_id:b,batch_no:'B1',expiry:'2099-06-01',qty:500,cost:900},wh);
const c1=d.createCustomer(db,{name:'Old Pharmacy',phone:'0501111111',rep_id:sales,consent:1}), c2=d.createCustomer(db,{name:'Old Clinic',phone:'0502222222',type:'clinic'});
const o=(c,med,qty,redeem)=>d.placeOrder(db,{customer_id:c,rep_id:sales,items:[{medicine_id:med,qty}],redeem});
const o1=o(c1,a,600); d.setOrderStatus(db,o1,'delivered',wh); run(db,'UPDATE orders SET paid=100000 WHERE id=?',o1); // part paid
const o2=o(c1,b,20,100); // open, points used
const o3=o(c2,a,10); run(db,'UPDATE orders SET paid=total WHERE id=?',o3); d.setOrderStatus(db,o3,'cancelled',wh); // paid, then cancelled: money lost
const o4=o(c2,a,50); d.setOrderStatus(db,o4,'dispatched',wh);
d.createQuote(db,{customer_id:c1,items:[{medicine_id:a,qty:5}],rep_id:sales});
const s=insert(db,'suppliers',{name:'Old Supplier'}); d.createShipment(db,{supplier_id:s,items:[{medicine_id:a,qty:100,cost:300}]});
const bad=d.addStock(db,{medicine_id:a,batch_no:'LOT-9',expiry:'2098-01-01',qty:80,cost:400},wh);
d.recallBatch(db,bad,'Supplier notice',wh); d.addStock(db,{medicine_id:a,batch_no:'lot-9',expiry:'2098-01-01',qty:30,cost:400},wh); // the recall loophole
db.exec("INSERT INTO settings VALUES('bulk_min_aed',4000)");
db.exec('PRAGMA wal_checkpoint(TRUNCATE); PRAGMA journal_mode=DELETE;'); db.close();
