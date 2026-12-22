import { callout, chat_prompt, code_terminal, fact, title } from './beats/text.js';
import { checklist, drop, fork, process, split, timeline, ui_mock } from './beats/diagram.js';
import { compare, counter, graph, hero_stat, meter, scale, units } from './beats/data.js';
import { scene } from './beats/scene.js';
import { outro } from './beats/outro.js';
import { dossier, geo_map, invisible_fx, xray_cutaway } from './beats/explain.js';

export const BEATS = { title, drop, counter, compare, graph, process, scale, callout, fact, scene, outro, units, timeline, split, meter, dossier, xray_cutaway, hero_stat, code_terminal, chat_prompt, fork, ui_mock, checklist, invisible_fx, geo_map };

// ---- công cụ nội bộ (KHÔNG cho storyboard dùng): bảng xem đạo cụ theo look — scripts/icon_sheet.py
function catalog(c0, P) {
  const names = P.names || [], cols = P.cols || 5;
  return {
    cues: [], texts: [],
    draw(c) {
      const cw = (c.W - 80) / cols, ch = 214;
      if (P.title) c.text(P.title, c.W / 2, 92, { size: 40, font: 'mono', quiet: true, enter: 'none', role: 'dim', weight: 700 });
      names.forEach((n, i) => {
        const x = 40 + (i % cols + 0.5) * cw, y = 140 + Math.floor(i / cols) * ch + 80;
        c.icon(n, { x, y, s: 66, p: 0.6, role: undefined });
        c.text(typeof n === 'string' ? n : 'parts', x, y + 108, { size: 24, font: 'mono', quiet: true, enter: 'none', role: 'dim', weight: 600 });
      });
    },
  };
}
export const TOOLS = { catalog };
