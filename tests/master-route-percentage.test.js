// Master Route Percentage - Qty Delivery (CR 14-Dec-26). Run: node tests/master-route-percentage.test.js
const assert = require('assert');
const RP = require('../master-route-percentage.js');
let n = 0;
const test = (name, fn) => { fn(); n++; console.log(`ok ${n} - ${name}`); };
const LOC = ['A1', 'A2', 'A3'].map((code, i) => ({ code, name: `LOC ${code}`, status: 'ACTIVE', lat: -6.1 - i / 100, lng: 106.9 }));
const MIL = [{ from: 'A1', to: 'A2', mileage: 12, status: 'Active' }, { from: 'A2', to: 'A3', mileage: 8, status: 'Active' }];
const dist = () => 0, now = new Date(2026, 11, 14);

test('Qty Delivery optional: empty = not set (PR Creation uses 1)', () => {
  assert.deepStrictEqual(RP.checkQty(''), { value: null });
  assert.deepStrictEqual(RP.checkQty(null), { value: null });
  assert.strictEqual(RP.qtyOf({ qty: null }), 1); assert.strictEqual(RP.qtyOf({ qty: 3 }), 3);
});
test('Qty Delivery: whole number 1..999', () => {
  assert.deepStrictEqual(RP.checkQty('1'), { value: 1 }); assert.deepStrictEqual(RP.checkQty(' 999 '), { value: 999 });
  ['0', '1000', '1.5', '-2', 'abc', '2,0'].forEach(v => assert.strictEqual(RP.checkQty(v).error, RP.MSG.qtyRange, v));
});
test('Save route with / without Qty Delivery; invalid qty shown with the other errors', () => {
  const routes = [];
  let res = RP.save({ stops: ['A1', 'A2'], percentage: '40', qty: '3' }, routes, LOC, MIL, dist, null, 'u1', now);
  assert(res.ok); assert.strictEqual(res.route.qty, 3);
  res = RP.save({ stops: ['A2', 'A3'], percentage: '20', qty: '' }, routes, LOC, MIL, dist, null, 'u1', now);
  assert(res.ok); assert.strictEqual(res.route.qty, null);
  res = RP.save({ stops: ['A1', 'A3'], percentage: '', qty: '0' }, routes, LOC, MIL, dist, null, 'u1', now);
  assert(!res.ok); assert.strictEqual(res.errors.qty, RP.MSG.qtyRange); assert.strictEqual(res.errors.percentage, RP.MSG.pctReq);
});
test('Qty Delivery changed in the list: version + 1; invalid value keeps the old one', () => {
  const routes = [];
  const r = RP.save({ stops: ['A1', 'A2'], percentage: '40', qty: '' }, routes, LOC, MIL, dist, null, 'u1', now).route;
  assert(RP.setQty(routes, r, '4', 'u2', now).ok); assert.deepStrictEqual([r.qty, r.version, r.changedBy], [4, 2, 'u2']);
  assert.strictEqual(RP.setQty(routes, r, '0', 'u2', now).error, RP.MSG.qtyRange); assert.strictEqual(r.qty, 4);
  assert(RP.setQty(routes, r, '', 'u2', now).ok); assert.strictEqual(r.qty, null);
});
console.log(`\n${n} tests passed`);
