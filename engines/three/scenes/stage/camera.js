// Camera: khoá, move có tên, tự căn khung — tách từ stage.js (PHẦN F2), chạy đúng một lần lúc dựng cảnh.
import * as CM from '../../camera_moves.js';
import { throughKeys } from '../../minimal_studio.js';

// Khoá camera của shot
export function planCamera({ P, ctx, realF, BASE, fovOfKey, byIdItem, items, THREE, apply, S, OFF, boxNoFx, lensToFov, deg, N, physOn, SET, pose,
  MO }) {
  // ---- camera: mảng khoá, object có tên `move` (WP-3), hoặc tự căn khung dọc quanh mọi prop
  let camDist = 3, camFov = 38;
  let camLensMm = null, camAperture = null, camFocusSpec = null, camFocusPull = null;
  let keys;
  const CAM_OBJ = P.camera && !Array.isArray(P.camera) && typeof P.camera === 'object' ? P.camera : null;
  const CAM_TABLE = (ctx.job && ctx.job.camera_moves) || null;
  let CAM_BLUR = null, CAM_HH = null;              // E3: cửa sổ nhoè bắt buộc (crash_zoom) + lớp rung tay
  if (Array.isArray(P.camera) && P.camera.length) {
    keys = P.camera.map((k) => ({ ...k, f: realF(k), pos: k.pos && [k.pos[0], k.pos[1] + BASE, k.pos[2]], look: k.look && [k.look[0], k.look[1] + BASE, k.look[2]],
      fov: fovOfKey(k, 38), lens: k.lens, path: k.path && k.path.map((q) => [q[0], q[1] + BASE, q[2]]) })).sort((a, b) => a.f - b.f);
    const k0 = keys[0];
    camDist = k0.pos && k0.look ? Math.hypot(...k0.pos.map((v, i) => v - k0.look[i])) : (k0.orbit ? k0.orbit.r ?? 2 : Math.hypot(...(k0.offset || [0, 0.3, 1.5])));
    camFov = k0.fov;
    camLensMm = k0.lens ?? null;
  } else if (CAM_OBJ) {
    // Object camera: { move (config/camera_moves.json: push_in…macro_slide, pov, over_shoulder, hands_ecu, follow_lock, crash_zoom,
    //   handheld, snap_tilt), of, from, lens, aperture, focus, focus_pull, ease, dist, elev, azim, angle, span, handheld }
    const tgtIt = (CAM_OBJ.of && byIdItem[CAM_OBJ.of]) || items.find((it) => it.o.g && it.p.frame !== false) || null;
    const tb = new THREE.Box3(), tc = new THREE.Vector3(0, BASE, 0), tsz = new THREE.Vector3(0.5, 0.5, 0.5);
    if (tgtIt && tgtIt.o.g) {
      apply(S(OFF)); ctx.world.updateMatrixWorld(true);
      boxNoFx(tgtIt.o.g, tb);
      if (!tb.isEmpty()) { tb.getCenter(tc); tb.getSize(tsz); }
      // B5: mục tiêu là prop `body` → nhắm tâm cơ quan focus (hoặc camera.organ), không nhắm hộp bao vỏ thân (đỉnh đầu)
      const organName = CAM_OBJ.organ || tgtIt.p.focus;
      const organPos = organName && tgtIt.o.getOrganWorldPos ? tgtIt.o.getOrganWorldPos(organName) : null;
      if (organPos) {
        const oe = tgtIt.o.organs && tgtIt.o.organs[String(organName).toLowerCase()];
        const ob = new THREE.Box3();
        if (oe && oe.g) boxNoFx(oe.g, ob);
        tc.copy(organPos);
        if (!ob.isEmpty()) { ob.getSize(tsz); tb.copy(ob); } else tb.makeEmpty();
      }
    }
    const lookC = CAM_OBJ.look ? [CAM_OBJ.look[0], CAM_OBJ.look[1] + BASE, CAM_OBJ.look[2]] : [tc.x, tc.y, tc.z];
    // PHẦN E3: move có tên đọc từ config/camera_moves.json (job.camera_moves) — không if/else theo tên move ở đây
    // `camera.keys` (tuỳ chọn) thay keyframe tương đối của move có tên cho riêng shot này — vd. "Let's zoom in" = đẩy chậm
    // rồi lao vào màn hình đúng cuối câu (vòng 2 tuần 27). Không khai keys = giữ nguyên move trong config.
    const MV0 = CM.moveSpec(CAM_TABLE, CAM_OBJ.move);
    const MV = Array.isArray(CAM_OBJ.keys) && CAM_OBJ.keys.length ? { ...MV0, mode: MV0.mode || 'orbit', keys: CAM_OBJ.keys } : MV0;
    const filmDay = String(P.segment_look || '').toLowerCase() === 'film_day' && Boolean(P.film_look);
    camLensMm = CAM_OBJ.lens ?? CM.lensFor(MV, filmDay);
    camFov = CAM_OBJ.fov ?? lensToFov(camLensMm);
    camAperture = CAM_OBJ.aperture ?? MV.aperture ?? (filmDay ? 2.4 : null);
    camFocusSpec = CAM_OBJ.focus ?? (CAM_OBJ.of ? `prop:${CAM_OBJ.of}` : null);
    camFocusPull = Array.isArray(CAM_OBJ.focus_pull) ? CAM_OBJ.focus_pull : null;
    const ease = CAM_OBJ.ease || 'sine'; // luật #2: inOutSine mặc định
    const spanR = Math.max(0.15, Math.max(tsz.x, tsz.y, tsz.z));
    // Luật #1: vật hero chiếm 1/3–1/2 chiều cao khung dọc → tính khoảng cách mặc định theo FOV
    const vt = Math.tan((camFov * Math.PI) / 360);
    const dAuto = (Math.max(tsz.y, tsz.x * 1.4, 0.2) / (0.42 * 2 * vt)) + spanR * 0.4;
    const d0 = CAM_OBJ.dist ?? dAuto;
    const az0 = CAM_OBJ.azim ?? 18, el0 = CAM_OBJ.elev ?? MV.elev ?? 14;
    const ptAt = (az, el, dd, c = lookC) => [
      c[0] + dd * Math.sin(deg(az)) * Math.cos(deg(el)),
      c[1] + dd * Math.sin(deg(el)),
      c[2] + dd * Math.cos(deg(az)) * Math.cos(deg(el)),
    ];
    const fromIt = CAM_OBJ.from ? byIdItem[CAM_OBJ.from] : (MV.mode === 'rig' ? items.find((it) => it.o.creature || it.o.joints) : null);
    const centerAt = (Fs) => {
      if (!tgtIt || !tgtIt.o.g) return lookC;
      apply(S(Fs)); ctx.world.updateMatrixWorld(true);
      const bb = new THREE.Box3(); boxNoFx(tgtIt.o.g, bb);
      const cc = bb.isEmpty() ? new THREE.Vector3(...lookC) : bb.getCenter(new THREE.Vector3());
      return [cc.x, cc.y, cc.z];
    };
    const built = CM.buildKeys(MV, {
      THREE, lookC, tb, spanR, d0, az0, el0, camFov, OFF, N, ease, CAM: CAM_OBJ, ptAt, centerAt,
      rig: MV.mode === 'rig' ? CM.rigAnchors(THREE, fromIt, lookC) : null, fallback: CAM_TABLE && CAM_TABLE.fallback,
    });
    keys = (ctx.look3d || {}).studio ? throughKeys(built.keys) : built.keys;
    if (built.focus !== undefined && CAM_OBJ.focus === undefined) camFocusSpec = built.focus;   // macro: nét ngay mặt trượt
    CAM_BLUR = CM.blurWindow(MV, keys);
    CAM_HH = CM.handheldSpec(CAM_TABLE, MV, CAM_OBJ);
    camDist = d0;
  } else {
    const box = new THREE.Box3(), tmp = new THREE.Box3(), cards = [];
    const samples = physOn ? [0, 0.25, 0.5, 0.75, 1] : [0, 0.5, 1];      // vật lý: vật bay/nảy giữa shot cũng phải lọt khung
    for (const f of samples.map((s) => S(OFF + Math.round(s * (N - 1))))) {
      apply(f).forEach((a) => cards.push(a));
      ctx.world.updateMatrixWorld(true);
      items.forEach((it) => { if (it.p.frame !== false && it.o.g && it.o.g.visible) { boxNoFx(it.o.g, tmp); if (!tmp.isEmpty()) box.union(tmp); } });
    }
    for (const a of cards) box.union(new THREE.Box3(new THREE.Vector3(a.x - 0.45 * a.s * 2.25 / 2, a.y, a.z - 0.1), new THREE.Vector3(a.x + 0.45 * a.s * 2.25 / 2, a.y + a.s * 2.25, a.z + 0.1)));
    if (box.isEmpty()) box.set(new THREE.Vector3(-0.5, BASE, -0.5), new THREE.Vector3(0.5, BASE + 1, 0.5));
    const PRESETS = {
      three_quarter: { elev: 18, azim: 32, orbit: 6 },
      diorama: { elev: 25, azim: 34, orbit: 7 },
      side: { elev: 12, azim: 52, orbit: 4 },
      hero_low: { elev: 7, azim: -20, orbit: 5 },
      front: { elev: 10, azim: 0, orbit: 6 },
      ecu_macro: { elev: 8, azim: 18, orbit: 4, margin: 0.82, fov: 32, push: 0.14 },
      low_hero: { elev: 4, azim: -24, orbit: 10, margin: 1.04, fov: 35, push: 0.12 },
      tracking_low: { elev: 7, azim: 42, orbit: 5, margin: 0.94, fov: 36, push: 0.10 },
      over_shoulder: { elev: 12, azim: -48, orbit: 6, margin: 1.0, fov: 36, push: 0.10 },
      dolly_zoom: { elev: 11, azim: 14, orbit: 5, margin: 1.02, fov: 30, fovEnd: 44, push: 0.22 },
    };
    const PF = P.frame || {};
    const pr = (PF.preset && PRESETS[PF.preset]) || {};
    // Nếu không ép preset/azim/elev → luân phiên góc máy điện ảnh tất định theo thứ tự shot (ctx.job.index / shot)
    let autoVar = {};
    if (!PF.preset && PF.azim === undefined && PF.elev === undefined) {
      const rawIdx = ctx.job && ctx.job.index;
      let idx = null;
      if (typeof rawIdx === 'number' && Number.isFinite(rawIdx)) idx = Math.abs(Math.floor(rawIdx));
      else if (Array.isArray(rawIdx) && typeof rawIdx[0] === 'number') idx = Math.abs(Math.floor(rawIdx[0]));
      else if (ctx.job && typeof ctx.job.shot === 'string') {
        const m = ctx.job.shot.match(/(\d+)/);
        if (m) idx = parseInt(m[1], 10);
      }
      if (idx !== null) {
        const AUTO_ANGLES = ['low_hero', 'three_quarter', 'tracking_low', 'over_shoulder', 'ecu_macro', 'diorama'];
        autoVar = PRESETS[AUTO_ANGLES[idx % AUTO_ANGLES.length]] || {};
      }
    }
    // Nếu nhân vật chạy dọc trục -Z (quay lưng khỏi máy) và chưa ép góc → tự xoay 3/4 để thấy dáng + mặt thay vì nhìn lưng
    let smartAz = {};
    if (PF.azim === undefined && !pr.azim && !autoVar.azim && !((SET && SET.frame) || {}).azim) {
      const away = items.some((it) => {
        if (!it.o.creature || it.keys.length < 2) return false;
        const a = pose(it, 0).at, b = pose(it, N - 1).at;
        return (b[2] - a[2]) < -0.5 && Math.abs(b[0] - a[0]) < 0.6;
      });
      if (away) smartAz = { azim: 34, elev: 16 };
    }
    // Tôn trọng Grid 3 tầng (Zone C phụ đề ở đáy 9:16): tự tăng footroom khi captions bật để chân nhân vật/bệ diorama ở trên y = 1280
    const captionsOn = ctx.job.captions_on !== false;
    const gridStage = (ctx.job.layout_grid && ctx.job.layout_grid.stage) || [390, 1240];
    const Href = ctx.job.height || 1920;
    const defFoot = captionsOn ? Math.max(0.22, Math.min(0.32, (Href - (gridStage[1] || 1240)) / Href - 0.06)) : 0;
    const defHead = captionsOn ? 0.16 : 0.2;
    const F = { elev: 10, azim: 0, margin: 1.15, push: 0.08, orbit: 6, fov: 38, headroom: defHead, footroom: defFoot,
      ...((SET && SET.frame) || {}), ...autoVar, ...smartAz, ...pr, ...PF };
    const hr = Math.max(0, Math.min(0.4, F.headroom || 0));
    const fr = Math.max(0, Math.min(0.4, F.footroom || 0));
    if (hr + fr > 0) {
      const hgt = box.max.y - box.min.y;
      const denom = Math.max(0.35, 1 - hr - fr);
      box.max.y += hgt * hr / denom;
      box.min.y -= hgt * fr / denom;
    }
    const c = box.getCenter(new THREE.Vector3()), sz = box.getSize(new THREE.Vector3());
    const vt = Math.tan(F.fov * Math.PI / 360), ht = vt * 9 / 16;
    const d = Math.max((sz.x / 2) / ht, (sz.y / 2) / vt) * F.margin + sz.z / 2;
    const followIt = F.follow ? items.find((it) => it.id === F.follow) : null;
    const c0 = followIt ? new THREE.Vector3(...pose(followIt, 0).at).setY(c.y) : c;
    const c1 = followIt ? new THREE.Vector3(...pose(followIt, N - 1).at).setY(c.y - sz.y * 0.02) : new THREE.Vector3(c.x, c.y - sz.y * 0.02, c.z);
    const at = (center, az, dd) => [center.x + dd * Math.sin(deg(az)) * Math.cos(deg(F.elev)), center.y + dd * Math.sin(deg(F.elev)), center.z + dd * Math.cos(deg(az)) * Math.cos(deg(F.elev))];
    const fovEnd = F.fovEnd !== undefined ? F.fovEnd : (F.fov - 1);
    keys = [{ f: OFF, pos: at(c0, F.azim - F.orbit / 2, d), look: [c0.x, c0.y, c0.z], fov: F.fov },
      { f: OFF + N - 1, pos: at(c1, F.azim + F.orbit / 2, d * (1 - F.push)), look: [c1.x, c1.y, c1.z], fov: fovEnd, ease: 'smooth' }];
    camDist = d; camFov = F.fov;
    // ---- vòng 21 + B5: frame.dive {of, part, u, dist, fov} hoặc inside_view nhắm vào cơ quan focus của prop `body`
    const bodyFocusIt = !F.dive && P.inside_view ? items.find((it) => it.o && it.o.getOrganWorldPos && it.p.focus) : null;
    const DV = F.dive || (bodyFocusIt ? { of: bodyFocusIt.id, part: bodyFocusIt.p.focus, u: 0.45, dist: 0.52, fov: 30 } : null);
    const diveIt = DV && DV.of ? items.find((it) => it.id === DV.of) : null;
    if (diveIt && diveIt.o.g) {
      const fEnd = OFF + N - 1, fStart = OFF + Math.round(Math.max(0.05, Math.min(0.95, DV.u ?? 0.62)) * (N - 1));
      apply(S(fEnd)); ctx.world.updateMatrixWorld(true);
      const bb = new THREE.Box3(); boxNoFx(diveIt.o.g, bb);
      if (!bb.isEmpty() && fEnd > fStart) {
        const part = DV.part || 'head', cc = bb.getCenter(new THREE.Vector3()), sz = bb.getSize(new THREE.Vector3());
        const FR = { head: 0.86, eye: 0.88, top: 0.98, brain: 0.92, chest: 0.66, heart: 0.64, belly: 0.5, center: 0.5, thigh: 0.3, feet: 0.05 };
        let P0 = new THREE.Vector3(cc.x, bb.min.y + sz.y * (FR[part] ?? 0.5), cc.z);
        const organPos = diveIt.o.getOrganWorldPos ? diveIt.o.getOrganWorldPos(part) : null;
        if (organPos) P0.copy(organPos);
        const headish = !organPos && ['head', 'eye', 'brain', 'top'].includes(part);
        const hm = diveIt.o.joints && diveIt.o.joints.headMesh;       // con vật/người thủ tục: đầu thật (không đoán theo hộp)
        let rH = sz.y * 0.09;                                          // bán kính đầu ≈ 1/11 chiều cao (người nộm)
        if (hm && headish) { hm.getWorldPosition(P0); const hb = new THREE.Box3().setFromObject(hm), hs = hb.getSize(new THREE.Vector3()); if (!hb.isEmpty()) rH = Math.max(hs.x, hs.y, hs.z) / 2; }
        const endPos = new THREE.Vector3(...keys[keys.length - 1].pos), dir = endPos.clone().sub(P0).normalize();
        if (part === 'eye') P0.add(dir.clone().multiplyScalar(rH * 0.85));   // mắt nằm trên mặt đầu hướng về máy
        const fovEnd = DV.fov ?? Math.max(18, F.fov * 0.72), lens = Math.tan(13.5 * Math.PI / 180) / Math.tan(fovEnd * Math.PI / 360);
        const unit = headish ? rH : sz.y * 0.12;                      // thân: theo chiều cao vật (ngực ≈ nửa thân trên lọt khung)
        const mult = { eye: 3.0, head: 5.5, brain: 5.0, top: 5.5, chest: 4.0, heart: 3.5, belly: 4.0, center: 6.0, thigh: 3.2, feet: 4.0 }[part] ?? 5;
        const dist = DV.dist ?? Math.max(0.05, unit * mult * lens);
        const pos = P0.clone().add(dir.multiplyScalar(dist)), mid = MO.camFromKeys(keys, fStart, { creep: 0 });
        keys = [keys[0], { f: fStart, pos: [...mid.pos], look: [...mid.look], fov: mid.fov, ease: 'smooth' },
          { f: fEnd, pos: [pos.x, pos.y, pos.z], look: [P0.x, P0.y, P0.z], fov: fovEnd, ease: 'easeIn' }];
      }
    }
  }
  return { camDist, camFov, keys, CAM_HH, camFocusPull, camAperture, camLensMm, camFocusSpec, CAM_BLUR };
}
