import assert from 'node:assert/strict';
import { test } from 'node:test';
import { parseRoute } from '../../src/app/router.js';

test('parseRoute: atlas por defecto', () => {
  assert.deepEqual(parseRoute(''), { section: 'catalog', id: null });
  assert.deepEqual(parseRoute('#/'), { section: 'catalog', id: null });
  assert.deepEqual(parseRoute('#'), { section: 'catalog', id: null });
});

test('parseRoute: ciudad con y sin barra inicial', () => {
  assert.deepEqual(parseRoute('#/ciudad/caral'), { section: 'ciudad', id: 'caral' });
  assert.deepEqual(parseRoute('#ciudad/chan-chan'), { section: 'ciudad', id: 'chan-chan' });
  assert.deepEqual(parseRoute('#/ciudad/'), { section: 'ciudad', id: null });
});
