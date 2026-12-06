// Undervisited Radar checker (node22): node main.ts <input> <expected> <output>; exit 0 accepts, 1 rejects, 2 is the
// checker's own fault (an input or reference it cannot read).
//
// The answer: UTF-8 JSON (a leading byte-order mark and any JSON whitespace allowed), either {"ranked": [ids]} (other
// keys ignored) or the bare array [ids]. At most 10 ids, each a string, each once, each the id of a game in this
// snapshot whose visits are under 25,000. Anything else rejects the case.
//
// The score of picks L against the snapshot's breakouts T (the games under 25,000 visits whose visits reached 100,000
// within 30 days of the snapshot): a pick at rank i (1 = first) earns 1 / log2(i + 1) when it is a breakout, nothing
// when not; the sum is divided by 1 / log2(i + 1) summed over i = 1 .. max(|L|, min(|T|, 10)). So each correct pick
// counts, a correct pick counts more the higher it sits, and each wrong pick lowers the score. An empty list scores 1
// when T is empty, else 0; any pick scores 0 when T is empty. The case passes when the score is at least the case's
// bar (the reference's pass_at; 1 when the reference names none, as the sponsor's example does).
//
// The reference: {"ranked": [...], "breakouts": [...]?, "pass_at": n?, ...}. T is `breakouts`, else `ranked`.
import { readFileSync } from 'node:fs';

const [inPath, expPath, outPath] = process.argv.slice(2);
const reject = (why) => { process.stdout.write(`rejected: ${why}\n`); process.exit(1); };
const fault = (why) => { process.stdout.write(`checker fault: ${why}\n`); process.exit(2); };

let snapshot, expected;
try {
  snapshot = JSON.parse(readFileSync(inPath, 'utf8'));
  expected = JSON.parse(readFileSync(expPath, 'utf8'));
} catch (e) {
  fault(`cannot read the input or the reference (${e.message})`);
}
if (!snapshot || !Array.isArray(snapshot.games)) fault('the input has no games list');
const visits = new Map();
for (const g of snapshot.games) visits.set(String(g.id), Number(g.visits));
const truth = Array.isArray(expected?.breakouts) ? expected.breakouts : Array.isArray(expected?.ranked) ? expected.ranked : null;
if (truth === null) fault('the reference has no breakouts');
const bar = typeof expected.pass_at === 'number' ? expected.pass_at : 1;

let text;
try {
  text = new TextDecoder('utf-8', { fatal: true }).decode(readFileSync(outPath));
} catch {
  reject('the answer is missing or not valid UTF-8');
}
if (text.charCodeAt(0) === 0xfeff) text = text.slice(1);
let answer;
try {
  answer = JSON.parse(text);
} catch {
  reject('the answer is not JSON');
}
const picks = Array.isArray(answer) ? answer : answer !== null && typeof answer === 'object' && Array.isArray(answer.ranked) ? answer.ranked : null;
if (picks === null) reject('the answer is neither {"ranked": [...]} nor a JSON array');
if (picks.length > 10) reject(`${picks.length} picks, at most 10`);
const seen = new Set();
for (const [i, id] of picks.entries()) {
  if (typeof id !== 'string') reject(`pick ${i + 1} is not a string`);
  if (seen.has(id)) reject(`pick ${i + 1} repeats an earlier pick`);
  seen.add(id);
  if (!visits.has(id)) reject(`pick ${i + 1} is no game id of this snapshot`);
  if (!(visits.get(id) < 25000)) reject(`pick ${i + 1} has 25,000 visits or more`);
}

const T = new Set(truth);
let score;
if (picks.length === 0) score = T.size === 0 ? 1 : 0;
else {
  let gain = 0;
  picks.forEach((id, i) => { if (T.has(id)) gain += 1 / Math.log2(i + 2); });
  let ideal = 0;
  const n = Math.max(picks.length, Math.min(T.size, 10));
  for (let i = 0; i < n; i++) ideal += 1 / Math.log2(i + 2);
  score = gain / ideal;
}
const pass = score >= bar - 1e-9;
process.stdout.write(`score ${score.toFixed(4)}, bar ${bar}: ${pass ? 'pass' : 'fail'}\n`);
process.exit(pass ? 0 : 1);
