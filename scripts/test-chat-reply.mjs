import assert from 'node:assert/strict';
import test from 'node:test';
import { parseChatReply } from '../src/utils/chatReply.js';

test('a direct answer and actions render as separate blocks', () => {
  assert.deepEqual(parseChatReply('**E-waste.**\r\n\r\n- Keep batteries intact.\r\n- Check local collection.'), [
    { type: 'paragraph', text: '**E-waste.**' },
    { type: 'unordered', items: ['Keep batteries intact.', 'Check local collection.'] },
  ]);
});

test('numbered steps and paragraphs retain their order', () => {
  assert.deepEqual(parseChatReply('1. Reduce\n2. Reuse\n\nCheck local\ncollection rules.'), [
    { type: 'ordered', items: ['Reduce', 'Reuse'] },
    { type: 'paragraph', text: 'Check local collection rules.' },
  ]);
});

test('HTML remains literal text and empty answers add no blocks', () => {
  assert.deepEqual(parseChatReply('<img src=x onerror=alert(1)>'), [
    { type: 'paragraph', text: '<img src=x onerror=alert(1)>' },
  ]);
  assert.deepEqual(parseChatReply('  \n '), []);
});
