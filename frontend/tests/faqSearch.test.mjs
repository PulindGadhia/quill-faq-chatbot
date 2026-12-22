import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { makeFaqSearch } from '../src/lib/faqSearch.ts';

const data = JSON.parse(readFileSync(new URL('../public/faqs.json', import.meta.url)));
const engine = makeFaqSearch(data);

test('all canonical questions return their source answers', () => {
  assert.equal(data.faqs.length, 112);
  assert.equal(engine.browse().categories.length, 8);
  for (const faq of data.faqs) {
    const answer = engine.ask(faq.question);
    assert.equal(answer.intelligence.matched_faq?.id, faq.id, faq.question);
    assert.equal(answer.answer, faq.answer);
  }
});

test('cosine matching can locate an internship paraphrase', () => {
  const reply = engine.ask('internship permission certificate offer letter');
  assert.equal(reply.intelligence.matched_faq?.id, 'int-02');
  assert.match(reply.answer, /2 working days/);
});

test('follow-ups use the current topic and keep the right answer language', () => {
  for (const [question, followUp, id, expected] of [
    ['How can I renew my scholarship?', 'What about the 50% one?', 'sch-02', /8\.00.*backlogs/],
    ['लाइब्रेरी कब खुलती है?', 'रविवार को भी?', 'fac-01', /सुबह 10.*रात 8/],
    ['પરીક્ષાની હોલ ટિકિટ કેવી રીતે ડાઉનલોડ કરવી?', 'કેટલા દિવસ પહેલાં મળે છે?', 'exm-01', /7 દિવસ/],
  ]) {
    const first = engine.ask(question);
    assert.equal(first.intelligence.matched_faq?.id, id, question);
    const second = engine.ask(followUp, {previous_faq_id: id, previous_question: question});
    assert.equal(second.intelligence.matched_faq?.id, id, followUp);
    assert.match(second.answer, expected);
  }
});

test('unrelated questions do not inherit the current FAQ', () => {
  for (const question of ['What is the weather in London?', 'मुझे पिज़्ज़ा की रेसिपी बताओ', 'અમદાવાદનું હવામાન કેવું છે?']) {
    assert.equal(engine.ask(question, {previous_faq_id: 'fac-01'}).matched, false);
  }
});
