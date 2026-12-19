// PHẦN D3 — Thực thi động tác có tham số cho mọi prop/recipe/model (dữ liệu từ config/prop_actions.json).
// Dùng easing từ lib/motion với anticipation (lùi nhẹ trước) và overshoot (vượt rồi về), không thêm if/else tên hành động mới.

import { createSim } from './sim/index.js';

const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));

/** E4: hành động mô phỏng (kind "sim", hoặc pour khi bật sim_fx) — nhóm hạt đặt trong thế giới tại vị trí prop + offset. */
function runSim(ctx, item, spec, name, f, f0, fps, idx) {
  const kinds = ctx.job && ctx.job.sim_kinds;
  if (!kinds) return;
  const st = item._paState;
  st.sims = st.sims || {};
  let S = st.sims[idx];
  if (!S) {
    S = createSim(ctx, kinds, spec.sim_kind || name, spec, fps);
    if (!S) { st.sims[idx] = false; return; }
    (ctx.world || item.o.g.parent || item.o.g).add(S.g);
    st.sims[idx] = S;
  }
  if (!S) return;
  const g = item.o.g;
  g.updateMatrixWorld(true);
  const off = Array.isArray(spec.offset) ? spec.offset : [0, 0, 0];
  // điểm phát = offset trong hệ của prop (miệng bình nghiêng theo bình) → đổi sang hệ của nhóm cha (world có thể dời BASE)
  const p = new ctx.THREE.Vector3(off[0], off[1], off[2]);
  g.localToWorld(p);
  const parent = S.g.parent;
  if (parent && parent.worldToLocal) { parent.updateMatrixWorld(true); parent.worldToLocal(p); }
  S.g.position.copy(p);
  S.update(f - f0);
}

function easeWithAnticipOvershoot(MO, t, easeName = 'smooth', anticip = 0, overshoot = 0) {
  const u = clamp(t, 0, 1);
  if (anticip > 0 && u < 0.16) {
    const k = u / 0.16;
    return -anticip * Math.sin(k * Math.PI);
  }
  const u2 = anticip > 0 ? clamp((u - 0.16) / 0.84, 0, 1) : u;
  const fn = (MO && MO.M && MO.M[easeName]) || ((x) => x * x * (3 - 2 * x));
  let val = fn(u2);
  if (overshoot > 0 && u2 > 0.65 && u2 < 1.0) {
    const k = (u2 - 0.65) / 0.35;
    val += overshoot * Math.sin(k * Math.PI) * (1 - k * 0.5);
  }
  return val;
}

export function resolveActionFrame(act, fps, totalFrames, fOf) {
  if (typeof act.f === 'number') return act.f;
  if (act.at && typeof act.at === 'object') {
    if (typeof act.at.f === 'number') return act.at.f;
    if (typeof act.at.u === 'number') return act.at.u * Math.max(1, totalFrames - 1);
    if (typeof act.at.t === 'number') return act.at.t * fps;
  }
  if (typeof act.u === 'number') return fOf ? fOf({ u: act.u, shot: act.shot }) : act.u * Math.max(1, totalFrames - 1);
  if (typeof act.t === 'number') return act.t * fps;
  return 0;
}

export function applyPropActions(ctx, item, actions, f, fps, totalFrames, fOf = null) {
  if (!item || !item.o || !item.o.g || !Array.isArray(actions) || !actions.length) return;
  const { THREE, MO } = ctx;
  const g = item.o.g;
  const catalog = (ctx.job && ctx.job.prop_actions && ctx.job.prop_actions.actions) || {};

  // Lưu trạng thái gốc 1 lần
  if (!item._paState) {
    item._paState = {
      partsPos: Object.fromEntries(
        Object.entries(item.o.parts || {}).map(([k, ch]) => [k, [ch.position.x, ch.position.y, ch.position.z]]),
      ),
      stackClones: null,
      streamGroup: null,
    };
  }

  for (const rawAct of actions) {
    if (!rawAct || typeof rawAct !== 'object') continue;
    const name = String(rawAct.action || rawAct.name || rawAct.verb || '').toLowerCase();
    const def = catalog[name] || {};
    const spec = { ...def, ...rawAct };
    let kind = String(spec.kind || name).toLowerCase();
    const f0 = resolveActionFrame(spec, fps, totalFrames, fOf);
    // E4: pour/flow có sim_kind → dùng mô phỏng nước thật khi job bật sim_fx (tắt cờ → giữ dòng hạt cũ)
    if (kind === 'stream' && spec.sim_kind && ctx.job && ctx.job.sim_fx && ctx.job.sim_kinds) kind = 'sim';
    if (kind === 'sim') {
      if (spec.tilt_deg && f >= f0) {
        const tt = clamp((f - f0) / Math.max(1, Number(spec.dur_sec ?? 0.8) * fps));
        g.rotation.z += (Number(spec.tilt_deg) * Math.PI / 180) * Math.sin(Math.min(1, tt * 1.6) * Math.PI * 0.5);
      }
      // chỉ tham số do storyboard ghi mới ghi đè bảng sim (count/color mặc định của dòng hạt cũ không lọt vào)
      runSim(ctx, item, { ...rawAct, sim_kind: spec.sim_kind, offset: rawAct.offset ?? def.offset }, name, f, f0, fps,
        actions.indexOf(rawAct));
      continue;
    }
    const durF = Math.max(1, Number(spec.dur_frames ?? (Number(spec.dur_sec ?? spec.dur ?? 0.8) * fps)));
    if (f < f0) continue;
    const t = clamp((f - f0) / durF, 0, 1);
    const e = easeWithAnticipOvershoot(
      MO, t, spec.ease || 'smooth', Number(spec.anticipation || 0), Number(spec.overshoot || 0),
    );

    if (kind === 'path' && Array.isArray(spec.points) && spec.points.length >= 2) {
      const pts = spec.points.map((q) => new THREE.Vector3(q[0], q[1], q[2]));
      const curve = new THREE.CatmullRomCurve3(pts);
      const pt = curve.getPoint(clamp(e, 0, 1));
      g.position.copy(pt);
    } else if (kind === 'rotate') {
      const ax = spec.axis || 'y';
      const rad = (Number(spec.deg ?? 360) * Math.PI / 180) * e;
      if (ax === 'x') g.rotation.x += rad;
      else if (ax === 'z') g.rotation.z += rad;
      else g.rotation.y += rad;
    } else if (kind === 'scale_wave') {
      const amp = Number(spec.amp ?? 0.14);
      const freq = Number(spec.freq ?? 2.0);
      const s = 1 + amp * Math.sin(t * Math.PI * 2 * freq) * (1 - t * 0.25);
      g.scale.multiplyScalar(Math.max(0.1, s));
    } else if (kind === 'hop') {
      const h = Number(spec.height ?? 0.18);
      const bounces = Math.max(1, Number(spec.bounces ?? 2));
      const y = Math.abs(Math.sin(t * Math.PI * bounces)) * h * (1 - t * 0.5);
      g.position.y += y;
    } else if (kind === 'squash_vol') {
      // Giữ thể tích không đổi: sx * sy * sz = 1 → sx = sz = 1 / sqrt(sy)
      const amt = Number(spec.amount ?? 0.24);
      const sy = Math.max(0.45, 1.0 - amt * Math.sin(clamp(t, 0, 1) * Math.PI));
      const sxz = 1.0 / Math.sqrt(sy);
      g.scale.set(g.scale.x * sxz, g.scale.y * sy, g.scale.z * sxz);
    } else if (kind === 'scale_to') {
      const s0 = Number(spec.from ?? 0.1), s1 = Number(spec.to ?? 1.0);
      const s = Math.max(0.01, s0 + (s1 - s0) * e);
      g.scale.multiplyScalar(s);
    } else if (kind === 'hinge') {
      const partName = String(spec.part || 'lid');
      const target = (item.o.parts && item.o.parts[partName]) || g.getObjectByName(partName) || g;
      const fromD = Number(spec.from_deg ?? 0), toD = Number(spec.deg ?? -105);
      const rad = (fromD + (toD - fromD) * e) * Math.PI / 180;
      const ax = spec.axis || 'x';
      if (ax === 'y') target.rotation.y = rad;
      else if (ax === 'z') target.rotation.z = rad;
      else target.rotation.x = rad;
    } else if (kind === 'liquid') {
      const lv = Number(spec.from ?? 0.15) + (Number(spec.to ?? 0.85) - Number(spec.from ?? 0.15)) * clamp(e, 0, 1);
      if (item.o.set && item.o.set.liquid_level) item.o.set.liquid_level(lv);
      else if (item.o.set && item.o.set.water) item.o.set.water(lv);
      const liq = (item.o.parts && item.o.parts.liquid) || g.getObjectByName('stomach_liquid');
      if (liq) {
        liq.scale.y = Math.max(0.1, lv);
        liq.rotation.z = Math.sin((f / fps) * Math.PI * 5.0) * Number(spec.slosh ?? 0.22) * (1 - t * 0.2);
      }
    } else if (kind === 'shatter') {
      const spread = Number(spec.spread ?? 0.32) * clamp(e, 0, 1);
      const drop = Number(spec.drop ?? 0.18) * clamp(e * e, 0, 1);
      let idx = 0;
      g.children.forEach((ch) => {
        const ang = idx * 2.39996;
        ch.position.x += Math.cos(ang) * spread;
        ch.position.z += Math.sin(ang) * spread;
        ch.position.y -= drop;
        ch.rotation.x += spread * 2.2;
        idx++;
      });
    } else if (kind === 'melt') {
      const amt = clamp(Number(spec.amount ?? 0.65) * clamp(e, 0, 1), 0, 0.85);
      const sy = Math.max(0.15, 1.0 - amt);
      const sxz = 1.0 + amt * 0.85;
      g.scale.set(g.scale.x * sxz, g.scale.y * sy, g.scale.z * sxz);
    } else if (kind === 'emissive') {
      const col = new THREE.Color(spec.color || '#F2A33A');
      const inten = Number(spec.intensity ?? 0.65) * clamp(e, 0, 1);
      g.traverse((ch) => {
        if (ch.isMesh && ch.material && 'emissive' in ch.material) {
          ch.material.emissive = col;
          ch.material.emissiveIntensity = inten;
        }
      });
    } else if (kind === 'stream') {
      if (spec.tilt_deg) g.rotation.z += (Number(spec.tilt_deg) * Math.PI / 180) * Math.sin(t * Math.PI);
      if (!item._paState.streamGroup) {
        const sg = new THREE.Group();
        sg.name = 'prop_action_stream';
        const cnt = Math.min(36, Math.max(6, Number(spec.count ?? 18)));
        const mat = new THREE.MeshBasicMaterial({ color: spec.color || '#4ab7e8', transparent: true, opacity: 0.82 });
        const geo = new THREE.SphereGeometry(0.014, 8, 6);
        for (let k = 0; k < cnt; k++) {
          const m = new THREE.Mesh(geo, mat);
          sg.add(m);
        }
        g.add(sg);
        item._paState.streamGroup = sg;
      }
      const sg = item._paState.streamGroup;
      const pts = Array.isArray(spec.points) && spec.points.length >= 2
        ? spec.points.map((q) => new THREE.Vector3(q[0], q[1], q[2])) : null;
      const curve = pts ? new THREE.CatmullRomCurve3(pts) : null;
      sg.visible = t > 0.02 && t < 0.98;
      sg.children.forEach((m, idx) => {
        const ph = ((t * 2.5 + idx / sg.children.length) % 1.0);
        if (curve) {
          m.position.copy(curve.getPoint(ph));
        } else {
          // Dòng chảy rơi cong kiểu rót nước (pour)
          m.position.set(0.08 + ph * 0.12, 0.06 - ph * ph * 0.36, 0);
        }
      });
    } else if (kind === 'stack') {
      // C6 Count ramp: mỗi bước thêm một bản sao chồng lên
      const total = Math.max(2, Math.min(12, Number(spec.count ?? 5)));
      const stepY = Number(spec.step_y ?? 0.14);
      const stepX = Number(spec.step_x ?? 0.0);
      if (!item._paState.stackClones) {
        const clones = [];
        const baseSnap = g.clone(true);
        for (let k = 1; k < total; k++) {
          const cl = baseSnap.clone(true);
          cl.position.set(k * stepX, k * stepY, 0);
          cl.visible = false;
          g.add(cl);
          clones.push(cl);
        }
        item._paState.stackClones = clones;
      }
      const shown = Math.floor(clamp(t, 0, 0.9999) * total) + 1;
      item._paState.stackClones.forEach((cl, idx) => {
        cl.visible = (idx + 2) <= shown;
      });
    }
  }
}
