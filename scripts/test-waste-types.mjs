import assert from 'node:assert/strict';
import test from 'node:test';
import { getWasteClassification, wasteTypes, wasteTypeQuestions } from '../src/data/wasteTypes.js';

test('saved items without an assessment remain unknown', () => {
  const value = getWasteClassification({ category: 'Paper', objectName: 'Old cup' });
  assert.equal(value.assessed, false);
  assert.equal(value.biodegradability, 'unknown');
  assert.equal(value.compostability, 'unknown');
  assert.match(value.reason, /older discovery/);
});

test('unknown labels and malformed special handling do not become asserted categories', () => {
  const value = getWasteClassification({ wasteClassification: {
    biodegradability: 'degradable', compostability: 'home', recovery: 'everywhere', special_handling: 'e_waste',
  } });
  assert.equal(value.biodegradability, 'unknown');
  assert.equal(value.compostability, 'unknown');
  assert.equal(value.recovery, 'unknown');
  assert.deepEqual(value.special_handling, []);
});

test('overlapping labels survive notebook round trips', () => {
  const model = JSON.parse(JSON.stringify({ wasteClassification: {
    biodegradability: 'non_biodegradable', compostability: 'not_compostable',
    recovery: 'special_collection', special_handling: ['e_waste', 'hazardous', 'e_waste', 'not-a-type'],
  } }));
  const value = getWasteClassification(model);
  assert.equal(value.biodegradability, 'non_biodegradable');
  assert.equal(value.recovery, 'special_collection');
  assert.deepEqual(value.special_handling, ['e_waste', 'hazardous']);
});

test('offline guide covers all seven types and each quiz has one valid answer', () => {
  assert.equal(new Set(wasteTypes.map((type) => type.id)).size, 7);
  for (const question of wasteTypeQuestions) {
    assert.equal(question.options.filter((option) => option === question.answer).length, 1);
    assert.equal(new Set(question.options).size, question.options.length);
    assert.ok(question.why.length > 20);
  }
});
