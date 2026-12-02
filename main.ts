// Stack the Moon — entry program for the make.fun bounty
// "The agent builds a game from one prompt"
// (post-x-the-agent-builds-a-game-from-20261202-0800).
//
// The entry itself is the X post named in POST.json: a short video of an
// AI agent building a tiny one-tap stacking game from a single prompt,
// posted natively on X. This program's only job is to hand that address
// to the grader: read POST.json from the repository root, check that its
// url really is an X post address, and write the same address, in
// canonical form, to /output/POST.json. Both grader runs therefore write
// identical bytes, and a placeholder or malformed address fails loudly
// here instead of slipping through as a silent invalid entry.
//
// Outside the grader, MAKEFUN_BOT_DIR and MAKEFUN_OUTPUT_DIR stand in for
// /bot and /output:
//   mkdir -p out && MAKEFUN_BOT_DIR=. MAKEFUN_OUTPUT_DIR=out node main.ts

import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';

const BOT_DIR = process.env.MAKEFUN_BOT_DIR ?? '/bot';
const OUTPUT_DIR = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';

function fail(message: string): never {
  console.error(`POST.json: ${message}`);
  process.exit(1);
}

// Accept the address shapes X itself hands out: x.com or twitter.com,
// an optional www. or mobile. prefix, either <handle>/status/<id> or the
// handle-less i/web/status/<id>, and any query or fragment after the id.
function canonicalPostUrl(raw: string): string {
  const match = raw.trim().match(
    /^https?:\/\/(?:www\.|mobile\.)?(?:x\.com|twitter\.com)\/(?:([A-Za-z0-9_]{1,15})\/status|i\/web\/status)\/(\d+)(?:[/?#].*)?$/,
  );
  if (!match) fail(`"${raw}" is not an X post address`);
  const [, handle, id] = match;
  return handle
    ? `https://x.com/${handle}/status/${id}`
    : `https://x.com/i/web/status/${id}`;
}

let postText: string;
try {
  postText = readFileSync(join(BOT_DIR, 'POST.json'), 'utf8');
} catch (err) {
  fail(`could not be read from ${BOT_DIR}: ${(err as Error).message}`);
}

let post: unknown;
try {
  post = JSON.parse(postText);
} catch {
  fail('is not valid JSON');
}
if (typeof post !== 'object' || post === null || Array.isArray(post)) {
  fail('must be a JSON object like {"url": "https://x.com/<handle>/status/<id>"}');
}
const url = (post as { url?: unknown }).url;
if (typeof url !== 'string' || url.length === 0) {
  fail('must carry a non-empty "url" string');
}

const canonical = canonicalPostUrl(url);
mkdirSync(OUTPUT_DIR, { recursive: true });
writeFileSync(join(OUTPUT_DIR, 'POST.json'), JSON.stringify({ url: canonical }) + '\n');
console.log(`POST.json: ${canonical}`);
