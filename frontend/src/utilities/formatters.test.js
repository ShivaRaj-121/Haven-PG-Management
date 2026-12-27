import test from 'node:test';
import assert from 'node:assert/strict';
import { money, dateLabel, currentMonth } from './formatters.js';

test('formats Indian rupee amounts', () => {
  assert.equal(money('123456.50'), '₹1,23,456.5');
  assert.equal(money(null), '₹0');
});

test('formats dates and handles missing values', () => {
  assert.equal(dateLabel(null), '');
  assert.match(dateLabel('2026-12-01'), /2026/);
  assert.match(dateLabel('2026-12-01'), /1/);
});

test('returns a sortable month in the property timezone', () => {
  assert.match(currentMonth('Asia/Kolkata'), /^\d{4}-\d{2}$/);
});
