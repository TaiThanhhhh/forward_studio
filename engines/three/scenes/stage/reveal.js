// Mặt cắt, X-ray và tách lớp — tách từ stage.js (PHẦN F2), chạy đúng một lần lúc dựng cảnh.
import * as CIN from '../../cinema.js';

// X-ray, mặt cắt bổ và exploded view
export function buildReveals({ THREE, items, P, byIdItem, fOf, ctx, MO, FPS }) {
  // VIỆC 10 (inside_view): chất liệu viền sáng Fresnel X-ray cho từng prop (`look: "xray"`) và mặt cắt bổ (`cutaway: {of, plane, u}`)
  const applyXrayLook = (root, colHex) => {
    const xCol = new THREE.Color(colHex || '#5cd6ff');
    const xMat = new THREE.ShaderMaterial({
      uniforms: { uCol: { value: xCol } },
      vertexShader: 'varying vec3 vN, vV; void main(){ vec4 mv = modelViewMatrix * vec4(position,1.); vN = normalize(normalMatrix * normal); vV = normalize(-mv.xyz); gl_Position = projectionMatrix * mv; }',
      fragmentShader: 'uniform vec3 uCol; varying vec3 vN, vV; void main(){ float f = pow(1. - abs(dot(normalize(vN), normalize(vV))), 2.1); gl_FragColor = vec4(uCol * (0.35 + f * 1.4), clamp(0.14 + f * 0.78, 0.12, 0.92)); }',
      transparent: true,
      depthWrite: false,
      side: THREE.DoubleSide,
    });
    root.traverse((o) => {
      if (!o.isMesh) return;
      if (o.userData && (o.userData.isFilament || o.userData.isCore)) return;
      o.material = xMat;
      o.castShadow = false;
    });
  };
  items.forEach((it) => {
    if (it.o.g && it.p && String(it.p.look || '').toLowerCase() === 'xray') {
      applyXrayLook(it.o.g, it.p.xray_color || '#5cd6ff');
    }
  });

  let CUTAWAY = null;
  if (P.cutaway && typeof P.cutaway === 'object') {
    const cw = P.cutaway;
    const tgt = (cw.of && byIdItem[cw.of]) || items.find((x) => x.o.g && !x.o.worldSpace);
    if (tgt && tgt.o.g) {
      const ax = cw.plane === 'x' ? 'x' : cw.plane === 'y' ? 'y' : 'z';
      const nVec = ax === 'x' ? new THREE.Vector3(-1, 0, 0) : ax === 'y' ? new THREE.Vector3(0, -1, 0) : new THREE.Vector3(0, 0, -1);
      const plane = new THREE.Plane(nVec, 10.0);
      const [u0, u1] = Array.isArray(cw.u) ? cw.u : [0.12, 0.78];
      const f0 = fOf({ u: u0, shot: cw.shot }), f1 = Math.max(f0 + 4, fOf({ u: u1, shot: cw.shot }));
      const capCol = new THREE.Color(cw.color || '#F2A33A');
      tgt.o.g.traverse((o) => {
        if (!o.isMesh || !o.material) return;
        const mats = Array.isArray(o.material) ? o.material : [o.material];
        const cloned = mats.map((m) => {
          const cm = m.clone();
          cm.clippingPlanes = [plane];
          cm.clipShadows = true;
          cm.side = THREE.DoubleSide;
          return cm;
        });
        o.material = Array.isArray(o.material) ? cloned : cloned[0];
      });
      // Vòng mặt cắt tô màu sáng ngay tại mặt phẳng cắt để thấy rõ ranh giới vỏ ↔ bên trong
      const sliceRing = new THREE.Mesh(
        new THREE.TorusGeometry(0.18, 0.012, 12, 48),
        new THREE.MeshBasicMaterial({ color: capCol, side: THREE.DoubleSide }),
      );
      if (ax === 'x') sliceRing.rotation.y = Math.PI / 2;
      else if (ax === 'y') sliceRing.rotation.x = Math.PI / 2;
      sliceRing.userData.noFrame = true;
      ctx.world.add(sliceRing);
      CUTAWAY = { tgt, ax, plane, f0, f1, sliceRing };
    }
  }
  const applyCutaway = (fs) => {
    if (!CUTAWAY) return;
    const { tgt, ax, plane, f0, f1, sliceRing } = CUTAWAY;
    tgt.o.g.updateMatrixWorld(true);
    const box = new THREE.Box3().setFromObject(tgt.o.g);
    if (box.isEmpty()) return;
    const sz = box.getSize(new THREE.Vector3());
    const cen = box.getCenter(new THREE.Vector3());
    const t = Math.max(0, Math.min(1, (fs - f0) / Math.max(1, f1 - f0)));
    const e = MO.M.sine(t);
    const hi = ax === 'x' ? box.max.x : ax === 'y' ? box.max.y : box.max.z;
    const lo = ax === 'x' ? cen.x : ax === 'y' ? cen.y : cen.z;
    const pos = hi + (lo - hi) * e;
    plane.constant = pos;
    const rad = Math.max(0.05, (ax === 'y' ? Math.min(sz.x, sz.z) : ax === 'x' ? Math.min(sz.y, sz.z) : Math.min(sz.x, sz.y)) * 0.48);
    sliceRing.scale.setScalar(rad / 0.18);
    sliceRing.position.set(ax === 'x' ? pos : cen.x, ax === 'y' ? pos : cen.y, ax === 'z' ? pos : cen.z);
    sliceRing.visible = t > 0.02;
  };

  // Move `explode` (exploded view, luật #18: tách lớp theo trục, tối đa 4 nhãn leader line ở 2 bên ngoài vật)
  let EXPLODE = null;
  if (P.explode && typeof P.explode === 'object') {
    const ex = P.explode;
    const axisIdx = ex.axis === 'x' ? 0 : ex.axis === 'z' ? 2 : 1;
    const [u0, u1] = ex.u || [0.15, 0.88];
    const f0 = fOf({ u: u0, shot: ex.shot }), f1 = Math.max(f0 + 4, fOf({ u: u1, shot: ex.shot }));
    const hold = ex.hold ?? 0.55;
    const spread = ex.spread ?? 0.22;
    const staggerF = Math.max(1, Math.round((ex.stagger_sec ?? 0.18) * FPS));
    let parts = [];
    if (Array.isArray(ex.of)) {
      parts = ex.of.map((id) => byIdItem[id] && byIdItem[id].o.g).filter(Boolean);
    } else {
      const targetIt = (ex.of && byIdItem[ex.of]) || items.find((it) => it.o.g && it.p.frame !== false);
      if (targetIt && targetIt.o.g) {
        const root = targetIt.o.g.children.length === 1 && targetIt.o.g.children[0].children.length > 1
          ? targetIt.o.g.children[0] : targetIt.o.g;
        parts = [...root.children];
      }
    }
    const basePos = parts.map((ch) => [ch.position.x, ch.position.y, ch.position.z]);
    const resolvePartIdx = (partRef, fallback) => {
      if (typeof partRef === 'string') {
        const found = parts.findIndex((ch) => ch && ch.name === partRef);
        if (found >= 0) return found;
      }
      return Math.min(Math.max(0, Number(partRef ?? fallback) || 0), Math.max(0, parts.length - 1));
    };
    const exLabels = (ex.labels || []).slice(0, 4).map((lb, li) => {
      const explicitSide = lb.side === 'left' || lb.side === -1 ? -1 : (lb.side === 'right' || lb.side === 1 ? 1 : null);
      const side = explicitSide ?? (li % 2 === 0 ? 1 : -1);
      const ll = CIN.lightlabel(ctx, { lines: [lb.text || ''], color: lb.color || '#F2A33A', size: lb.size || 0.075 });
      return { lb, ll, side, explicitSide, partIdx: resolvePartIdx(lb.part, li) };
    });
    EXPLODE = { parts, basePos, axisIdx, f0, f1, hold, spread, staggerF, exLabels, reassemble: ex.reassemble !== false };
  }
  const applyExplode = (fs, cam) => {
    if (!EXPLODE || !EXPLODE.parts.length) return;
    const { parts, basePos, axisIdx, f0, f1, hold, spread, staggerF, exLabels, reassemble } = EXPLODE;
    const nP = parts.length;
    const durIn = Math.max(6, (f1 - f0) * (reassemble ? 0.34 : 0.65));
    const fOut = f0 + (f1 - f0) * Math.max(0.45, Math.min(0.85, hold));
    const durOut = Math.max(4, f1 - fOut); // ra cảnh nhanh hơn vào (luật #8)
    for (let i = 0; i < nP; i++) {
      const ch = parts[i], b = basePos[i];
      const rank = i - (nP - 1) / 2;
      const tIn = MO.M.easeOut(Math.max(0, Math.min(1, (fs - (f0 + i * staggerF)) / durIn)));
      let k = tIn;
      if (reassemble && fs > fOut) {
        const rev = (nP - 1 - i) * Math.max(1, Math.round(staggerF * 0.6));
        const tOut = MO.M.easeIn(Math.max(0, Math.min(1, (fs - (fOut + rev)) / durOut)));
        k = Math.max(0, tIn * (1 - tOut));
      }
      ch.position.set(
        b[0] + (axisIdx === 0 ? rank * spread * k : 0),
        b[1] + (axisIdx === 1 ? rank * spread * k : 0),
        b[2] + (axisIdx === 2 ? rank * spread * k : 0),
      );
    }
    if (exLabels.length && cam) {
      // Vòng 29 (WP-1): neo nhãn vào TÂM BOUNDING-BOX THẾ GIỚI của từng bộ phận & kéo ngang ra mép ngoài,
      // tuyệt đối không neo vào gốc (0,0,0) gây hai đường leader-line cắt chéo chữ X!
      const wp = new THREE.Vector3(), sz = new THREE.Vector3(), bb = new THREE.Box3();
      const cPos = cam.pos, cLk = cam.look;
      const fw = [cLk[0] - cPos[0], cLk[1] - cPos[1], cLk[2] - cPos[2]];
      const fl = Math.hypot(...fw) || 1; fw[0] /= fl; fw[1] /= fl; fw[2] /= fl;
      let rt = [-fw[2], 0, fw[0]]; const rl = Math.hypot(...rt) || 1; rt = rt.map((v) => v / rl);
      // Tính tâm chung toàn vật để khi tách trục X chọn đúng phía ngoài không cắt chéo
      const wholeBox = new THREE.Box3();
      parts.forEach((p0) => { if (p0) { p0.updateMatrixWorld(true); wholeBox.expandByObject(p0); } });
      const wholeCen = wholeBox.getCenter(new THREE.Vector3());
      exLabels.forEach(({ lb, ll, side: defSide, explicitSide, partIdx }, li) => {
        const ch = parts[partIdx];
        if (!ch) return;
        ch.updateMatrixWorld(true);
        bb.setFromObject(ch);
        if (bb.isEmpty()) { ch.getWorldPosition(wp); sz.set(0.1, 0.1, 0.1); }
        else { bb.getCenter(wp); bb.getSize(sz); }
        let side = defSide;
        if (explicitSide === null && axisIdx === 0) {
          const dxCam = (wp.x - wholeCen.x) * rt[0] + (wp.z - wholeCen.z) * rt[2];
          if (Math.abs(dxCam) > 0.015) side = dxCam >= 0 ? 1 : -1;
        }
        const tRev = Math.max(0, Math.min(1, (fs - (f0 + (li + 1) * staggerF)) / Math.max(4, FPS * 0.3)));
        const tHide = reassemble && fs > fOut - 4 ? Math.max(0, 1 - (fs - (fOut - 4)) / 6) : 1;
        ll.g.visible = tRev * tHide > 0.02;
        if (ll.set && ll.set.reveal) ll.set.reveal(tRev);
        if (ll.set && ll.set.opacity) ll.set.opacity(tHide);
        const halfR = Math.min(0.18, Math.max(0.03, Math.max(sz.x, sz.z) * 0.42));
        const anc = [wp.x + rt[0] * halfR * side, wp.y, wp.z + rt[2] * halfR * side];
        const lat = (lb.dist ?? Math.max(0.11, halfR * 0.7 + 0.065)) * side;
        const dy = lb.dy ?? 0.0;
        const off = [anc[0] + rt[0] * lat, anc[1] + dy, anc[2] + rt[2] * lat];
        ll.place(anc, off, lb.scale ?? 0.30, side < 0 ? rt.map((v) => -v) : null);
      });
    }
  };
  return { applyExplode, applyCutaway };
}
