// Beat kết — tách từ engines/html/beats.js (PHẦN F2); beats.js vẫn là cửa vào và re-export.
import { names, tagY } from './kit.js';

export function outro(c0, P) {
  return {
    cues: [{ f: 2, name: 'pop' }], texts: names(P.next_prefix, P.teaser, P.follow),
    draw(c) {
      const yb = c.K.header(c, { kicker: P.next_prefix, title: P.teaser, size: 92 }, c.k(1, 12));
      const botNeed = P.follow ? 120 : 36, availH = Math.max(200, c.A.bottom - botNeed - yb - 24);
      const s = Math.min(124, availH * 0.36), cy = yb + 24 + availH * 0.48;
      const a = c.f * 0.05;                            // vòng lặp: mũi tên chạy vòng (video nối về đầu)
      c.draw([{ k: 'arc', x: 0, y: 0, r: 1, a0: a, a1: a + 4.6, role: 'accent', w: 1.3 }, { k: 'poly', role: 'accent', pts: [[Math.cos(a + 4.6) * 1.0 - Math.sin(a + 4.6) * 0.22, Math.sin(a + 4.6) + Math.cos(a + 4.6) * 0.22], [Math.cos(a + 4.6) * 1.22, Math.sin(a + 4.6) * 1.22], [Math.cos(a + 4.6) * 0.78, Math.sin(a + 4.6) * 0.78]] }],
             { x: c.A.cx, y: cy, s: s * c.EASE.out(c.k(4, 10)) + 0.01, seed: 4 });
      if (P.follow) c.K.tag(c, P.follow, c.A.cx, tagY(c, cy + s + 98), c.k(12, 9));
    },
  };
}
