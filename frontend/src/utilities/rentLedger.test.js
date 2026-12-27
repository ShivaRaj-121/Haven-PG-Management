import test from 'node:test';
import assert from 'node:assert/strict';
import { groupRentByMonth, monthLabel } from './rentLedger.js';

test('groups charges by month in reverse chronological order', () => {
  const charges = [
    { id: 1, month: '2026-11-01', amount: '5000.00', balance: '1000.00' },
    { id: 2, month: '2026-12-01', amount: '6000.00', balance: '2000.00' },
    { id: 3, month: '2026-12-01', amount: '4000.00', balance: '0.00' },
  ];
  const groups = groupRentByMonth(charges);
  assert.deepEqual(groups.map(group => group.month), ['2026-12', '2026-11']);
  assert.equal(groups[0].charged, 10000);
  assert.equal(groups[0].outstanding, 2000);
  assert.equal(groups[0].charges.length, 2);
  assert.match(monthLabel('2026-12'), /December.*2026/);
  assert.deepEqual(groupRentByMonth([]), []);
});
