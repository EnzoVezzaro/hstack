import { test } from 'node:test';
import assert from 'node:assert/strict';
import { ringNeighbors, chooseLOD } from './ring-lod.mjs';
const tau = 2 * Math.PI;

test('each exact capture maps to itself with normalized weights', () => {
  for (let k = 0; k < 16; k++) {
    const n = ringNeighbors(k * tau / 16, 16);
    // Floating arithmetic may land just before the integer boundary.
    assert.ok((n.first === k && n.firstWeight > 1 - 1e-12) ||
      (n.second === k && n.secondWeight > 1 - 1e-12));
  }
});
test('seam and arbitrary count remain periodic and valid', () => {
  for (const count of [3, 8, 12, 144]) {
    for (let i = -720; i <= 720; i += 7) {
      const a = ringNeighbors(i * Math.PI / 180, count);
      const b = ringNeighbors(i * Math.PI / 180 + tau, count);
      assert.ok(a.first >= 0 && a.first < count && a.second >= 0 && a.second < count);
      assert.ok(Math.abs(a.firstWeight + a.secondWeight - 1) < 1e-12);
      const wa = j => (a.first === j ? a.firstWeight : 0) + (a.second === j ? a.secondWeight : 0);
      const wb = j => (b.first === j ? b.firstWeight : 0) + (b.second === j ? b.secondWeight : 0);
      for (const j of new Set([a.first,a.second,b.first,b.second])) assert.ok(Math.abs(wa(j)-wb(j)) < 1e-10);
    }
  }
  const n = ringNeighbors(-tau / 16, 8);
  assert.equal(n.first, 7); assert.equal(n.second, 0);
  assert.ok(Math.abs(n.firstWeight - .5) < 1e-12);
});
test('hysteresis prevents chatter and restores close mesh', () => {
  assert.equal(chooseLOD(30, 'mesh', 40, 50), 'impostor');
  assert.equal(chooseLOD(44, 'impostor', 40, 50), 'impostor');
  assert.equal(chooseLOD(45, 'mesh', 40, 50), 'mesh');
  assert.equal(chooseLOD(51, 'impostor', 40, 50), 'mesh');
  assert.equal(chooseLOD(40, 'mesh', 40, 50), 'mesh');
});
test('reject invalid inputs', () => {
  assert.throws(() => ringNeighbors(NaN, 8), RangeError);
  assert.throws(() => ringNeighbors(0, 1), RangeError);
  assert.throws(() => chooseLOD(10, 'mesh', 40, 30), RangeError);
  assert.throws(() => chooseLOD(-5, 'mesh', 40, 50), RangeError);
});
