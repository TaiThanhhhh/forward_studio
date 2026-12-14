// PHẦN A2 — Chọn vật chính theo lời đọc & canh khung 9:16 tính cả nhân vật và overlay2d (cờ visual_fix_a).
// Tách thành module thuần để dễ unit test trong Node và dùng chung với main.js.

export const NON_HERO_TYPES = new Set([
  'lightlabel', 'ruler', 'arc', 'band', 'sign', 'text', 'glow', 'fx',
  'line', 'vector', 'divider', 'stripe', 'grid',
]);

export const CHARACTER_TYPES = new Set([
  'card2d', 'creature', 'adult', 'kid', 'child', 'horse', 'dog', 'cat',
  'feline', 'mannequin', 'runner', 'runner3d', 'human3d', 'scientist3d',
  'lifter', 'lifter3d',
]);

const STOPWORDS = new Set([
  'the', 'a', 'an', 'and', 'or', 'but', 'if', 'in', 'on', 'at', 'to', 'for',
  'of', 'with', 'from', 'by', 'as', 'is', 'are', 'was', 'were', 'be', 'been',
  'do', 'does', 'did', 'why', 'what', 'when', 'where', 'how', 'who', 'which',
  'this', 'that', 'these', 'those', 'it', 'its', 'you', 'your', 'we', 'our',
  'they', 'their', 'get', 'gets', 'got', 'can', 'could', 'would', 'should',
  'not', 'no', 'so', 'up', 'out', 'into', 'over', 'just', 'very', 'even',
]);

const SYNONYMS = {
  runner: ['athlete', 'marathoner', 'runnerf', 'jogger', 'sprinter', 'adult', 'person', 'human'],
  runners: ['athlete', 'marathoner', 'runnerf', 'jogger', 'sprinter', 'adult', 'person', 'human'],
  running: ['athlete', 'marathoner', 'runner', 'adult'],
  horseback: ['horse', 'rider', 'equine'],
  rider: ['horse', 'adult', 'person'],
  riders: ['horse', 'adult', 'person'],
  lung: ['lungs', 'body'],
  lungs: ['lungs', 'body'],
  stomach: ['stomach', 'body', 'belly'],
  diaphragm: ['diaphragm', 'body', 'lungs'],
  peritoneum: ['peritoneum', 'body', 'lining', 'membrane'],
  lining: ['peritoneum', 'body'],
  rib: ['ribs', 'body'],
  ribs: ['ribs', 'body'],
  water: ['bottle', 'water_drop', 'glass', 'drink', 'stomach'],
  drink: ['bottle', 'glass', 'stomach'],
  drinks: ['bottle', 'glass', 'stomach'],
  shoe: ['shoe', 'runner'],
};

export function stemEn(w) {
  const s = String(w || '').toLowerCase();
  if (s.length > 4 && s.endsWith('ies')) return s.slice(0, -3) + 'y';
  if (s.length > 4 && (s.endsWith('ches') || s.endsWith('shes') || s.endsWith('xes') || s.endsWith('sses'))) {
    return s.slice(0, -2);
  }
  if (s.length > 3 && s.endsWith('s') && !s.endsWith('ss') && !s.endsWith('us') && !s.endsWith('is')) {
    return s.slice(0, -1);
  }
  return s;
}

export function tokenizeText(text) {
  const raw = String(text || '').toLowerCase().replace(/[^a-z0-9_]+/g, ' ').trim();
  if (!raw) return [];
  return raw.split(/\s+/).filter((t) => t.length > 1 && !STOPWORDS.has(t));
}

function propKeywords(p) {
  const bag = new Set();
  const push = (val) => {
    if (!val) return;
    const s = String(val).toLowerCase().replace(/^(model|rig|svg|char|obj):/, '');
    for (const tok of s.split(/[^a-z0-9]+/)) {
      if (tok.length > 1) {
        bag.add(tok);
        bag.add(stemEn(tok));
      }
    }
  };
  push(p.id);
  push(p.type);
  push(p.draw);
  push(p.species);
  push(p.role);
  push(p.name);
  push(p.label);
  push(p.focus);
  if (Array.isArray(p.show)) p.show.forEach(push);
  if (Array.isArray(p.keywords)) p.keywords.forEach(push);
  return bag;
}

export function isCharacterProp(p) {
  if (!p || typeof p !== 'object') return false;
  const t = String(p.type || '').toLowerCase();
  if (CHARACTER_TYPES.has(t)) return true;
  if (p.species) return true;
  if (typeof p.draw === 'string' && p.draw.toLowerCase().startsWith('rig:')) return true;
  return false;
}

export function isThinDecorativeBox(box) {
  if (!box || box.isEmpty()) return false;
  const sx = Math.abs(box.max.x - box.min.x);
  const sy = Math.abs(box.max.y - box.min.y);
  const sz = Math.abs(box.max.z - box.min.z);
  const dims = [sx, sy, sz].sort((a, b) => a - b);
  return dims[0] < 0.012 && dims[1] < 0.012;
}

/**
 * Chọn prop chính (hero) cho `_applyFrameFill`.
 * Khi `visualFixA` bật: ưu tiên prop được nhắc trong lời đọc (vo) → nhân vật (card2d/creature) → hero/accent → prop đầu.
 * Không bao giờ chọn vạch mảnh, ruler, glow, lightlabel.
 */
export function pickHeroProp(props = [], vo = '', visualFixA = false) {
  const valid = (Array.isArray(props) ? props : []).filter(
    (p) => p && typeof p === 'object' && p.frame !== false && !p.decorative && !NON_HERO_TYPES.has(String(p.type || '').toLowerCase()),
  );
  if (!valid.length) return null;

  if (!visualFixA) {
    const pri = valid.find((p) => (p.role === 'hero' || p.role === 'answer' || p.hero === true) && p.id);
    if (pri) return pri;
    const acc = valid.find((p) => p.role === 'accent' && p.id);
    if (acc) return acc;
    return valid.find((p) => p.id) || null;
  }

  const voToks = tokenizeText(vo);
  if (voToks.length) {
    const voStems = new Set(voToks.map(stemEn));
    const expanded = new Set(voStems);
    for (const t of voToks) {
      expanded.add(t);
      const syns = SYNONYMS[t] || SYNONYMS[stemEn(t)];
      if (syns) syns.forEach((s) => { expanded.add(s); expanded.add(stemEn(s)); });
    }
    let best = null;
    let bestScore = 0;
    for (const p of valid) {
      if (p.edge_foreground || p.foreground_edge) continue;
      const kw = propKeywords(p);
      let score = 0;
      for (const k of kw) {
        if (voStems.has(k)) score += 3;
        else if (expanded.has(k)) score += 1.5;
      }
      if (p.focus && voStems.has(stemEn(p.focus))) score += 4;
      if (score > bestScore) {
        bestScore = score;
        best = p;
      }
    }
    if (best && bestScore > 0) return best;
  }

  // Không có prop nào khớp lời đọc → ưu tiên nhân vật (card2d hoặc creature)
  const charProp = valid.find((p) => isCharacterProp(p) && !p.edge_foreground && !p.foreground_edge);
  if (charProp) return charProp;

  const pri = valid.find((p) => (p.role === 'hero' || p.role === 'answer' || p.hero === true));
  if (pri) return pri;
  const acc = valid.find((p) => p.role === 'accent');
  if (acc) return acc;
  return valid[0] || null;
}

/**
 * Ước lượng hộp chiếu NDC của một object + mọi overlay2d neo vào nó, trả về { minX, maxX, minY, maxY }.
 */
export function projectBoxNDC(box, camera, THREE) {
  const v = new THREE.Vector3();
  let minX = 1e9, maxX = -1e9, minY = 1e9, maxY = -1e9;
  for (const x of [box.min.x, box.max.x]) {
    for (const y of [box.min.y, box.max.y]) {
      for (const z of [box.min.z, box.max.z]) {
        v.set(x, y, z).project(camera);
        minX = Math.min(minX, v.x);
        maxX = Math.max(maxX, v.x);
        minY = Math.min(minY, v.y);
        maxY = Math.max(maxY, v.y);
      }
    }
  }
  return { minX, maxX, minY, maxY };
}

export function includeOverlaysInNDC(ndc, overlayItems, objectOf, camera, THREE, W = 1080, H = 1920) {
  if (!Array.isArray(overlayItems) || !overlayItems.length) return ndc;
  const out = { ...ndc };
  for (const it of overlayItems) {
    if (!it || typeof it !== 'object') continue;
    let ax = (it.x ?? 0.5) * W;
    let ay = (it.y ?? 0.28) * H;
    if (it.of && typeof objectOf === 'function') {
      const obj = objectOf(it.of);
      if (obj) {
        obj.updateMatrixWorld(true);
        const b = new THREE.Box3().setFromObject(obj);
        if (!b.isEmpty()) {
          const pt = new THREE.Vector3((b.min.x + b.max.x) / 2, b.max.y, (b.min.z + b.max.z) / 2).project(camera);
          if (pt.z <= 1) {
            ax = (pt.x + 1) * 0.5 * W;
            ay = (1 - pt.y) * 0.5 * H;
          }
        }
      }
    }
    const off = it.offset || [0, -90];
    const cx = ax + (off[0] || 0);
    const cy = ay + (off[1] || 0);
    const isCircle = it.kind === 'circle' || it.kind === 'ring' || it.radius !== undefined || it.circle !== undefined;
    const radX = isCircle ? Number(it.radius ?? it.r ?? 120) : (it.text ? Math.min(340, String(it.text).length * 14 + 44) : 40);
    const radY = isCircle ? Number(it.radius ?? it.r ?? 120) : (it.text ? 42 : 40);
    const x0 = ((cx - radX) / W) * 2 - 1;
    const x1 = ((cx + radX) / W) * 2 - 1;
    const yTop = 1 - ((cy - radY) / H) * 2;
    const yBot = 1 - ((cy + radY) / H) * 2;
    out.minX = Math.min(out.minX, x0);
    out.maxX = Math.max(out.maxX, x1);
    out.minY = Math.min(out.minY, yBot);
    out.maxY = Math.max(out.maxY, yTop);
  }
  return out;
}
