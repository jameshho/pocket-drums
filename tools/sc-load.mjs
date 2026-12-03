#!/usr/bin/env node
// Prints the one line that loads tools/score-capture.js on a YouTube watch page in the
// browser pane (run it with the JavaScript tool). The page can't fetch the file from the
// local server (YouTube's CSP and the pane block it), so score-capture.js saves itself in
// youtube.com's storage the first time it is pasted; this line runs that saved copy if it is
// this version of the file, and otherwise answers "paste", meaning: paste the whole file once.
//   node tools/sc-load.mjs
import { readFileSync } from 'node:fs';

const src = readFileSync(new URL('./score-capture.js', import.meta.url), 'utf8');
// the text the page sees as String(scInit): from "function scInit" to the "}" before ")();"
const fn = src.slice(src.indexOf('function scInit'), src.lastIndexOf('})();') + 1);
let h = 0x811c9dc5;
for (let i = 0; i < fn.length; i++) h = Math.imul(h ^ fn.charCodeAt(i), 0x01000193);
const v = (h >>> 0).toString(16);
console.log(`(c=>c?.h==='${v}'?(0,eval)((window.scTT??=trustedTypes.createPolicy('sc',{createScript:s=>s})).createScript(c.s)):'paste tools/score-capture.js')(JSON.parse(localStorage.scCapture||'null'))`);
