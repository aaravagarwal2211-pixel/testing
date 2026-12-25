import test from 'node:test';
import assert from 'node:assert/strict';
import { productKey, readBarcode } from '../public/barcode.js';

test('product numbers match in any length; GS1 codes give batch and expiry', () => {
  assert.equal(productKey('6291041500213'), '06291041500213');
  assert.deepEqual(readBarcode('6291041500213'), { code: '06291041500213' });
  assert.deepEqual(readBarcode(']d201062910415002131728053110LP22\x1d21XYZ'), { code: '06291041500213', expiry: '2028-05-31', batch_no: 'LP22' });
  assert.deepEqual(readBarcode('\x1d010629104150021310AB1\x1d17280200'), { code: '06291041500213', batch_no: 'AB1', expiry: '2028-02-29' });
});
