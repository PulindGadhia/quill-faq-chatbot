import test from 'node:test';
import assert from 'node:assert/strict';
import { suggestFaqs } from '../src/lib/suggestions.ts';

const records = [
  {question: 'How do I apply?', category: 'Aid', keywords: ['scholarship'], variations: ['Financial support']},
  {question: 'How do I renew a scholarship?', category: 'Aid', keywords: [], variations: []},
];

test('ranks question text before tags and matches partial words', () => {
  assert.deepEqual(suggestFaqs('How do I SCHOL?', records), [records[1], records[0]]);
  assert.deepEqual(suggestFaqs('financial supp', records), [records[0]]);
});

test('avoids unrelated completions and limits the menu', () => {
  for (const text of ['', 'how do I', 'scholarship weather']) {
    assert.deepEqual(suggestFaqs(text, records), []);
  }
  assert.equal(suggestFaqs('aid', [...records, ...records]).length, 3);
});
