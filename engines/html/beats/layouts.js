// Bảng bố cục phụ của beat — tách từ engines/html/beats.js (PHẦN F2); beats.js vẫn là cửa vào và re-export.
import { factFlip, factQuote, titleKinetic, titleReveal } from './text.js';
import { num, vpos, wordsOf } from './kit.js';
import {
  compareOverlay, compareRace, compareStack, compareUnits, counterFlap, counterGauge, counterOdometer, counterUnits,
} from './data.js';
import { processDomino, processLoop, processNest } from './diagram.js';

const LAYOUT10 = {
  title: { kinetic: [titleKinetic, (P) => wordsOf(P.title).length >= 2 && wordsOf(P.title).length <= 9], reveal: [titleReveal, (P) => !!P.title] },
  counter: { odometer: [counterOdometer, (P) => Math.abs(num(P.to ?? P.value)) < 1e9], flap: [counterFlap, (P) => Math.abs(num(P.to ?? P.value)) < 1e9],
             units: [counterUnits, (P) => Math.abs(num(P.to ?? P.value)) > 0], gauge: [counterGauge, () => true] },
  compare: { race: [compareRace, (P) => vpos(P.left) && vpos(P.right) && Math.max(num(P.left.value), num(P.right.value)) > 0],
             units: [compareUnits, (P) => vpos(P.left) && vpos(P.right) && Math.max(num(P.left.value), num(P.right.value)) > 0],
             stack: [compareStack, (P) => vpos(P.left) && vpos(P.right) && Math.max(num(P.left.value), num(P.right.value)) > 0],
             overlay: [compareOverlay, (P) => vpos(P.left) && vpos(P.right) && Math.min(num(P.left.value), num(P.right.value)) > 0] },
  fact: { flip: [factFlip, (P) => !!P.text], quote: [factQuote, (P) => !!P.text && String(P.text).length <= 180] },
  process: { loop: [processLoop, (P) => (P.steps || []).length >= 3], nest: [processNest, (P) => (P.steps || []).length >= 2],
             domino: [processDomino, (P) => (P.steps || []).length >= 2] },
};
export const alt10 = (beat, c0, P) => { const e = (LAYOUT10[beat] || {})[P.layout]; return e && e[1](P) ? e[0](c0, P) : null; };
