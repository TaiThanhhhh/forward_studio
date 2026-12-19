// PHẦN E3 — Chuyển động máy có tên dựng từ dữ liệu config/camera_moves.json (nhúng vào job.camera_moves khi shot dùng
// `camera: {move, ...}`). KHÔNG có if/else theo tên move: mỗi move khai `mode` (orbit | slide | rig | follow) + keyframe
// tương đối; file này chỉ biết các mode hình học. `handheld` là lớp rung phụ cộng thêm sau khi tính camera của frame.

const deg = (a) => (a * Math.PI) / 180;

/** Spec của move (bảng nhúng trong job); tên lạ → fallback của bảng. */
export function moveSpec(table, name) {
  const T = table || {};
  const nm = name || T.default_move || 'push_in';
  return (T.moves && T.moves[nm]) || T.fallback || { mode: 'orbit', keys: [{ u: 0, az: 0, el: 0, d: 1 }] };
}

/** Lens mặc định: film_day dùng film_lens (50–85 mm, macro 100 mm), còn lại lens của move (cũ: 50, macro_slide 85). */
export function lensFor(spec, filmDay) {
  if (filmDay && spec.film_lens !== undefined) return spec.film_lens;
  return spec.lens ?? 50;
}

const keyFrame = (k, prevF, OFF, N) => {
  if (k.u !== undefined) return OFF + Math.round(k.u * (N - 1));
  if (k.frames !== undefined) return Math.min(OFF + N - 1, prevF + Math.max(1, Math.round(k.frames)));
  return prevF;
};
const easeOf = (k, shotEase) => (k.ease === true ? shotEase : (typeof k.ease === 'string' ? k.ease : undefined));
const withEase = (o, e) => (e === undefined ? o : { ...o, ease: e });

/** Điểm neo của nhân vật `from` cho mode rig (mắt, vai, hai tay, chiều cao, hướng nhìn về vật). */
export function rigAnchors(THREE, fromIt, lookC) {
  if (!fromIt || !fromIt.o || !fromIt.o.g) return null;
  const g = fromIt.o.g;
  g.updateMatrixWorld(true);
  const bb = new THREE.Box3().setFromObject(g);
  if (bb.isEmpty()) return null;
  const sz = bb.getSize(new THREE.Vector3()), h = Math.max(0.05, sz.y);
  const cx = (bb.min.x + bb.max.x) / 2, cz = (bb.min.z + bb.max.z) / 2;
  const eye = new THREE.Vector3(cx, bb.max.y - h * 0.065, cz);
  const J = fromIt.o.joints || (fromIt.o.creature && fromIt.o.creature.joints) || null;
  const hm = J && J.headMesh;
  if (hm && hm.getWorldPosition) hm.getWorldPosition(eye);
  const shoulder = eye.clone(); shoulder.y -= h * 0.12;
  const slots = fromIt.o.slots || (fromIt.o.creature && fromIt.o.creature.slots) || {};
  const hp = ['hand_r', 'hand_l'].map((s) => slots[s]).filter((n) => n && n.getWorldPosition)
    .map((n) => n.getWorldPosition(new THREE.Vector3()));
  const hands = hp.length ? hp.reduce((a, b) => a.add(b), new THREE.Vector3()).multiplyScalar(1 / hp.length) : null;
  const tgt = new THREE.Vector3(lookC[0], lookC[1], lookC[2]);
  const fwd = tgt.clone().sub(eye); fwd.y = 0;
  if (fwd.lengthSq() < 1e-8) fwd.set(0, 0, 1);
  fwd.normalize();
  const side = new THREE.Vector3(fwd.z, 0, -fwd.x);
  return { eye, shoulder, hands, handPts: hp, h, fwd, side };
}

/**
 * Dựng keyframe camera của move. E = { THREE, lookC, tb (Box3), spanR, d0, az0, el0, camFov, OFF, N, ease, CAM,
 *   ptAt(az, el, d, c?), rig (rigAnchors | null), centerAt(F) (mode follow) }.
 * Trả về { keys, focus? } — keys cùng dạng {f, pos, look, fov, ease?} mà MO.camFromKeys đọc.
 */
export function buildKeys(spec, E) {
  const { OFF, N, camFov, lookC, d0, az0, el0, ease, CAM = {} } = E;
  const mode = spec.mode || 'orbit';
  const fEnd = OFF + N - 1;
  const lookAt = (k) => (k.look_dy ? [lookC[0], lookC[1] + k.look_dy * E.spanR, lookC[2]] : lookC);
  const orbitKeys = (ks, center = null, dUnit = null) => {
    let prev = OFF;
    return ks.map((k) => {
      const f = keyFrame(k, prev, OFF, N); prev = f;
      const el = k.el_min !== undefined ? Math.max(k.el_min, el0 + (k.el ?? 0)) : el0 + (k.el ?? 0);
      const dd = dUnit !== null ? (k.d ?? 1) * dUnit : d0 * (k.d ?? 1);
      const lk = center || lookAt(k);
      return withEase({ f, pos: E.ptAt(az0 + (k.az ?? 0), el, dd, lk), look: lk, fov: k.fov_k ? camFov * k.fov_k : camFov },
        easeOf(k, ease));
    });
  };
  if (mode === 'orbit' && spec.orbit) {
    const o = spec.orbit, n = Math.max(2, o.n ?? 4), ang = CAM.angle ?? o.angle ?? 75;
    const dA = o.d_from ?? 1, dB = o.d_to ?? 1;
    const us = Array.from({ length: n }, (_, i) => i / (n - 1));
    return {
      keys: us.map((u) => ({
        f: OFF + Math.round(u * (N - 1)),
        pos: E.ptAt(az0 - ang * 0.5 + ang * u, el0 + Math.sin(u * Math.PI) * (o.el_wave ?? 0), d0 * (dA - (dA - dB) * u)),
        look: lookC,
        fov: camFov,
        ease,
      })),
    };
  }
  if (mode === 'slide') {
    const tb = E.tb;
    const topY = CAM.look ? lookC[1] : (!tb || tb.isEmpty() ? lookC[1] : tb.max.y);
    const slideD = CAM.dist ?? Math.max(0.32, E.spanR * 0.65);
    const slideSpan = CAM.span ?? slideD * 0.34;
    const lk = [lookC[0], topY, lookC[2]];
    let prev = OFF;
    const keys = (spec.keys || []).map((k) => {
      const f = keyFrame(k, prev, OFF, N); prev = f;
      const p = k.pos || [0, 0.2, 0.8], l = k.look || [0, 0.04];
      return withEase({
        f,
        pos: [lk[0] + slideSpan * p[0], topY + slideD * p[1], lk[2] + slideD * p[2]],
        look: [lk[0] + slideSpan * l[0], topY + slideD * l[1], lk[2]],
        fov: camFov,
      }, easeOf(k, ease));
    });
    return { keys, focus: slideD * 0.85 };
  }
  if (mode === 'rig') {
    const R = E.rig;
    const anchor = spec.anchor || 'eye';
    if (anchor === 'hands') {
      // Tay đang làm việc = tay gần vật `of` nhất (≤ 0.35 × chiều cao người) — khung chứa tay đó + vật; không có vật gần
      // tay → khung chứa cả hai tay. (Điểm giữa hai tay đang bê đồ là khoảng trống — không nhắm vào đó.)
      const unit = R ? R.h : Math.max(0.6, E.spanR * 3);
      let c = lookC, extent = E.spanR;
      if (R && R.handPts && R.handPts.length) {
        const T = new E.THREE.Vector3(...lookC);
        const near = R.handPts.map((p) => [p, p.distanceTo(T)]).sort((a, b) => a[1] - b[1])[0];
        const pts = near[1] <= 0.35 * R.h ? [near[0], T] : R.handPts;
        const bb = new E.THREE.Box3().setFromPoints(pts);
        const cc = bb.getCenter(new E.THREE.Vector3()), sz = bb.getSize(new E.THREE.Vector3());
        c = [cc.x, cc.y, cc.z];
        extent = Math.max(sz.x, sz.y, sz.z, 0.08 * R.h);
      }
      const tv = Math.tan((camFov * Math.PI) / 360), th = tv * 9 / 16;
      const fit = (extent * 1.5) / (2 * th);                  // đủ xa để cả vùng làm việc lọt chiều ngang 9:16
      const ks = (spec.keys || []).map((k) => ({ ...k, d: Math.max(k.d ?? 0.3, fit / unit) }));
      return { keys: orbitKeys(ks, c, unit) };
    }
    if (!R) return { keys: orbitKeys((E.fallback && E.fallback.keys) || [{ u: 0, d: 1 }, { u: 1, az: 8, d: 0.92, ease: true }]) };
    const base = anchor === 'shoulder' ? R.shoulder : R.eye;
    let prev = OFF;
    const keys = (spec.keys || []).map((k) => {
      const f = keyFrame(k, prev, OFF, N); prev = f;
      const pos = base.clone()
        .addScaledVector(R.fwd, (k.fwd ?? 0) * R.h)
        .addScaledVector(R.side, (k.side ?? 0) * R.h);
      pos.y += (k.up ?? 0) * R.h;
      return withEase({ f, pos: [pos.x, pos.y, pos.z], look: lookC, fov: camFov }, easeOf(k, ease));
    });
    return { keys };
  }
  if (mode === 'follow' && typeof E.centerAt === 'function') {
    const n = Math.max(2, spec.samples ?? 6);
    const az = CAM.azim ?? (az0 + (spec.az ?? 0)), el = CAM.elev ?? (spec.el ?? el0), dd = d0 * (spec.d ?? 1);
    const keys = Array.from({ length: n }, (_, i) => {
      const f = OFF + Math.round((i / (n - 1)) * (N - 1));
      const c = E.centerAt(f);
      return withEase({ f, pos: E.ptAt(az, el, dd, c), look: c, fov: camFov }, i ? 'linear' : undefined);
    });
    return { keys };
  }
  const ks = spec.keys || (E.fallback && E.fallback.keys) || [];
  const out = orbitKeys(ks);
  if (!out.length) out.push({ f: OFF, pos: E.ptAt(az0, el0, d0), look: lookC, fov: camFov }, { f: fEnd, pos: E.ptAt(az0 + 8, el0, d0 * 0.92), look: lookC, fov: camFov, ease });
  return { keys: out };
}

/** Khoảng frame (tuyệt đối) mà move đánh dấu `blur: true` chạy nhanh nhất (crash_zoom) — main.js luôn nhoè ở đây. */
export function blurWindow(spec, keys) {
  if (!spec || !spec.blur || !Array.isArray(spec.keys)) return null;
  const i = spec.keys.findIndex((k) => k.frames !== undefined);
  if (i < 1 || !keys[i] || !keys[i - 1]) return null;
  return [keys[i - 1].f, keys[i].f];
}

/** Cấu hình rung tay: camera.handheld (true | object) hoặc move có khối handheld; null nếu không dùng. */
export function handheldSpec(table, spec, CAM) {
  const base = (table && table.handheld) || {};
  const own = spec && spec.handheld;
  const req = CAM && CAM.handheld;
  if (!own && !req) return null;
  return { ...base, ...(own || {}), ...(req && typeof req === 'object' ? req : {}), seed: (req && req.seed) ?? (CAM && CAM.seed) ?? 7 };
}

const wob = (t, f, ph) => 0.6 * Math.sin(t * f * 2 * Math.PI + ph) + 0.3 * Math.sin(t * f * 2.31 * 2 * Math.PI + ph * 1.7)
  + 0.1 * Math.sin(t * f * 5.13 * 2 * Math.PI + ph * 2.9);

/** Độ lệch rung tay tại frame F (thuần, tất định theo seed): {dp:[x,y,z], dl:[x,y,z], roll} theo đơn vị × dist. */
export function handheldOffset(F, hh, fps = 30, kickFrames = [], dist = 1) {
  const t = F / fps, s = Number(hh.seed ?? 7), f = Number(hh.freq ?? 1.1);
  let boost = 1;
  const last = kickFrames.filter((k) => k <= F).reduce((a, b) => Math.max(a, b), -Infinity);
  if (Number.isFinite(last)) boost += (hh.beat_boost ?? 1.6) * Math.exp(-(F - last) / Math.max(1, hh.beat_decay_frames ?? 7));
  const A = (hh.amp ?? 0.008) * dist * boost;
  return {
    dp: [wob(t, f, s * 1.3) * A, wob(t, f * 0.9, s * 2.1) * A * 0.7, wob(t, f * 0.7, s * 3.7) * A * 0.4],
    dl: [wob(t, f * 1.1, s * 4.3) * A * 0.5, wob(t, f * 0.8, s * 5.9) * A * 0.5, 0],
    roll: wob(t, f * 0.6, s * 7.1) * (hh.rot_deg ?? 0.35) * boost,
  };
}

/** Cộng lớp rung tay vào camera đã tính của frame (trả về bản mới, không sửa đối tượng gốc). */
export function applyHandheld(cam, F, hh, fps, kickFrames) {
  if (!hh || !cam || !cam.pos || !cam.look) return cam;
  const dist = Math.hypot(cam.pos[0] - cam.look[0], cam.pos[1] - cam.look[1], cam.pos[2] - cam.look[2]) || 1;
  const o = handheldOffset(F, hh, fps, kickFrames, dist);
  return {
    ...cam,
    pos: cam.pos.map((v, i) => v + o.dp[i]),
    look: cam.look.map((v, i) => v + o.dl[i]),
    roll: (cam.roll || 0) + o.roll,
  };
}

export const _test = { deg };
