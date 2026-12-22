// Vật chính điện ảnh (mèo, giọt mưa, mưa đá, bàn tay) — tách từ engines/three/cinema.js (PHẦN F2); cinema.js vẫn là cửa vào và re-export.
import { HAS_DOM, clamp, cv, hsh, isCinema, lerp, pmat, rgb, smoothPts, sstep, texOf } from './kit.js';

// ---------- mèo (feline) ----------
// Trục: đầu về +x, lưng +y. Hai nửa thân (trước/sau) xoay quanh trục sống lưng độc lập → phản xạ lật mình đúng mô tả
// (nửa trước xoay trước với chân trước co, chân sau duỗi; rồi nửa sau theo) + gập eo (bend) + đuôi quay bù.
function tabbyCanvas(seed, base, stripe, belly) {
  const [c, g] = cv(512, 256);
  const [br, bg, bb] = rgb(base), [sr, sg, sb] = rgb(stripe), [lr, lg, lb] = rgb(belly);
  const img = g.createImageData(512, 256);
  for (let y = 0; y < 256; y++) for (let x = 0; x < 512; x++) {
    const u = x / 512, v = y / 256;                               // u quanh thân (0.5 = lưng), v dọc sống lưng
    const dors = Math.cos((u - 0.5) * Math.PI * 2) * 0.5 + 0.5;   // 1 ở lưng, 0 ở bụng
    const wav = Math.sin(v * 42 + Math.sin(u * 18 + seed) * 1.6 + hsh(Math.floor(v * 40), seed) * 2.0);
    const st = sstep(0.35, 0.8, wav) * sstep(0.25, 0.65, dors);
    const n = (hsh(x * 7 + y * 13, seed) - 0.5) * 18;
    const k = sstep(0.15, 0.45, dors);
    const i = (y * 512 + x) * 4;
    img.data[i] = clamp(lerp(lr, lerp(br, sr, st), k) + n, 0, 255);
    img.data[i + 1] = clamp(lerp(lg, lerp(bg, sg, st), k) + n, 0, 255);
    img.data[i + 2] = clamp(lerp(lb, lerp(bb, sb, st), k) + n, 0, 255);
    img.data[i + 3] = 255;
  }
  g.putImageData(img, 0, 0); return c;
}
function eyeCanvas() {
  const [c, g] = cv(128, 128);
  const gr = g.createRadialGradient(64, 64, 4, 64, 64, 64); gr.addColorStop(0, '#f6d36a'); gr.addColorStop(0.7, '#c88a2c'); gr.addColorStop(1, '#5a3a12');
  g.fillStyle = gr; g.fillRect(0, 0, 128, 128);
  g.fillStyle = '#050505'; g.beginPath(); g.ellipse(64, 64, 11, 40, 0, 0, Math.PI * 2); g.fill();
  return c;
}
function furCanvas(seed) {                                            // sợi lông: chấm nhỏ dày, alpha theo độ cao (alphaTest)
  const [c, g] = cv(256, 256); const img = g.createImageData(256, 256);
  for (let i = 0; i < 256 * 256; i++) { const v = Math.round(255 * Math.pow(hsh(i, seed), 0.8)); img.data.set([v, v, v, 255], i * 4); }
  g.putImageData(img, 0, 0); return c;
}
/**
 * Mèo tỉ lệ thật (dài ~0.5 m). Thân là MỘT ống liền dọc sống lưng, biến dạng mỗi frame:
 *   xoắn θ(x) nội suy giữa nửa sau (twist_rear) và nửa trước (twist_front) — đúng mô tả phản xạ lật mình (mỗi nửa thân xoay
 *   quanh trục riêng) — rồi gập eo (bend, gập về phía bụng). Chân/đầu/đuôi gắn vào khung của thân tại x của chúng.
 * Look cinema: lông vỏ nhiều lớp (shell fur) + sheen + vân mướp. Kênh: righting 0..1 (tự sinh cả chuỗi), twist_front,
 * twist_rear, bend, tuck_front, tuck_rear, reach, spread, flex, tail, tail_swing, head_turn, ears_back, crouch.
 */
export function feline(ctx, p = {}) {
  const { THREE } = ctx;
  const cin = isCinema(ctx);
  const root = new THREE.Group(); ctx.world.add(root);
  const body = new THREE.Group(); root.add(body);
  body.scale.setScalar(p.size ?? 1);
  const col = { base: '#9a8c7c', stripe: '#463b31', belly: '#e9dfcf', ...(typeof p.color === 'object' ? p.color : {}) };
  if (typeof p.color === 'string') col.base = ctx.C(p.color);
  const tt = HAS_DOM ? texOf(ctx, tabbyCanvas(p.seed ?? 3, col.base, col.stripe, col.belly), 1, 1) : null;
  if (tt) { tt.wrapS = THREE.RepeatWrapping; tt.wrapT = THREE.ClampToEdgeWrapping; }
  const sheenC = new THREE.Color('#d9ccb8');
  const FUR = { roughness: 0.95, sheen: 0.55, sheenRoughness: 0.85, sheenColor: sheenC, envMapIntensity: 0.6 };
  const fur = pmat(ctx, tt ? '#ffffff' : col.base, { ...FUR, ...(tt ? { map: tt } : {}) });
  const furPlain = pmat(ctx, col.base, FUR);
  const furLight = pmat(ctx, col.belly, { ...FUR, sheenColor: new THREE.Color('#ffffff') });
  const furDark = pmat(ctx, col.stripe, FUR);
  const pink = pmat(ctx, '#c98a86', { roughness: 0.45 });
  const mesh = (geo, m, parent, x = 0, y = 0, z = 0) => { const me = new THREE.Mesh(geo, m); me.position.set(x, y, z); me.castShadow = true; me.receiveShadow = true; parent.add(me); return me; };

  // ---- thân: ống tham số dọc x
  const NR = 46, NSg = 30, X0 = -0.215, X1 = 0.215;
  const PX = [-0.215, -0.2, -0.165, -0.125, -0.07, -0.01, 0.05, 0.1, 0.145, 0.185, 0.215];
  const PRY = [0.0, 0.058, 0.088, 0.097, 0.09, 0.084, 0.095, 0.1, 0.082, 0.056, 0.044];
  const PRZ = [0.0, 0.054, 0.077, 0.084, 0.077, 0.071, 0.077, 0.079, 0.066, 0.047, 0.039];
  const PYO = [0.0, 0.006, 0.012, 0.014, 0.006, -0.004, -0.004, -0.004, 0.012, 0.036, 0.052];
  const nv = NR * (NSg + 1), base = new Float32Array(nv * 3), uv = new Float32Array(nv * 2);
  for (let i = 0; i < NR; i++) {
    const v = i / (NR - 1), x = X0 + (X1 - X0) * v;
    const ry = Math.max(0, smoothPts(PX, PRY, x)), rz = Math.max(0, smoothPts(PX, PRZ, x)), yo = smoothPts(PX, PYO, x);
    for (let j = 0; j <= NSg; j++) {
      const a = (j / NSg) * Math.PI * 2, cy = Math.cos(a), sz = Math.sin(a);
      const k = i * (NSg + 1) + j, bellyK = cy < 0 ? 0.9 : 1;
      base.set([x, yo + ry * cy * bellyK, rz * sz], k * 3);
      uv.set([(0.5 + a / (Math.PI * 2)) % 1 + (j === NSg ? 1 : 0) * 0, v], k * 2);
    }
  }
  for (let i = 0; i < NR; i++) uv[(i * (NSg + 1) + NSg) * 2] = 1.5;      // đường nối UV cuối vòng (u = 0.5 + 1)
  const idx = [];
  for (let i = 0; i < NR - 1; i++) for (let j = 0; j < NSg; j++) {
    const a = i * (NSg + 1) + j, b = a + NSg + 1;
    idx.push(a, b, a + 1, b, b + 1, a + 1);
  }
  const torsoGeo = new THREE.BufferGeometry();
  const pos = new Float32Array(base);
  torsoGeo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  torsoGeo.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); torsoGeo.setIndex(idx); torsoGeo.computeVertexNormals();
  const torso = mesh(torsoGeo, fur, body); torso.frustumCulled = false;
  // lông vỏ (chỉ look cinema): K lớp đẩy theo pháp tuyến, alphaTest tăng dần → ngọn lông thưa
  const shells = [];
  if (cin && HAS_DOM && p.fur !== false) {
    const ft = texOf(ctx, furCanvas(p.seed ?? 3), 6, 3, false);
    const K = 6, H = p.fur_len ?? 0.012;
    for (let k = 1; k <= K; k++) {
      const g2 = new THREE.BufferGeometry();
      g2.setAttribute('position', new THREE.BufferAttribute(new Float32Array(pos.length), 3)); g2.setAttribute('uv', torsoGeo.attributes.uv);
      g2.setAttribute('normal', torsoGeo.attributes.normal); g2.setIndex(idx);
      const m2 = new THREE.MeshStandardMaterial({ map: tt, color: tt ? '#ffffff' : col.base, alphaMap: ft, alphaTest: 0.25 + 0.6 * (k / K), transparent: false,
        roughness: 0.9, envMapIntensity: ctx.look3d.env ?? 1 });
      m2.color.multiplyScalar(0.92 + 0.08 * k / K);
      const sm = new THREE.Mesh(g2, m2); sm.castShadow = false; sm.receiveShadow = true; sm.frustumCulled = false; sm.userData.ndSkip = true; body.add(sm);
      shells.push({ sm, off: H * k / K });
    }
  }

  // ---- khung biến dạng: xoắn θ(x) rồi gập φ(x) quanh gốc
  const st = { tf: 0, tr: 0, beta: 0 };
  const thetaAt = (x) => { const s = sstep(-0.075, 0.075, x); return (st.tr + (st.tf - st.tr) * s) * Math.PI / 180; };
  const phiAt = (x) => -(st.beta * Math.PI / 180) / 2 * clamp(x / 0.09, -1, 1);
  const xf = (x, y, z, out) => {                                          // điểm thân-cục bộ → thân đã biến dạng
    const th = thetaAt(x), c = Math.cos(th), s = Math.sin(th);
    const y1 = y * c - z * s, z1 = y * s + z * c;
    const ph = phiAt(x), cp = Math.cos(ph), sp = Math.sin(ph);
    out[0] = x * cp - y1 * sp; out[1] = x * sp + y1 * cp; out[2] = z1; return out;
  };
  const qTmp = new THREE.Quaternion(), qx = new THREE.Quaternion(), qz = new THREE.Quaternion(), AX = new THREE.Vector3(1, 0, 0), AZ = new THREE.Vector3(0, 0, 1);
  const anchors = [];
  const anchor = (x, y, z) => { const g = new THREE.Group(); body.add(g); anchors.push({ g, x, y, z }); return g; };
  const placeAnchors = () => {
    const o = [0, 0, 0];
    for (const a of anchors) {
      xf(a.x, a.y, a.z, o); a.g.position.set(o[0], o[1], o[2]);
      qx.setFromAxisAngle(AX, thetaAt(a.x)); qz.setFromAxisAngle(AZ, phiAt(a.x)); a.g.quaternion.copy(qTmp.copy(qz).multiply(qx));
    }
  };
  const deformTorso = () => {
    const o = [0, 0, 0];
    for (let k = 0; k < nv; k++) { xf(base[k * 3], base[k * 3 + 1], base[k * 3 + 2], o); pos.set(o, k * 3); }
    torsoGeo.attributes.position.needsUpdate = true; torsoGeo.computeVertexNormals();
    if (shells.length) {
      const n = torsoGeo.attributes.normal.array;
      for (const sh of shells) {
        const a = sh.sm.geometry.attributes.position.array;
        for (let k = 0; k < nv * 3; k++) a[k] = pos[k] + n[k] * sh.off;
        sh.sm.geometry.attributes.position.needsUpdate = true;
      }
    }
  };

  // ---- đầu
  const headA = anchor(0.2, 0.05, 0);
  const J = { head: new THREE.Group() }; J.head.position.set(0.055, 0.028, 0); headA.add(J.head);
  J.head.scale.setScalar(0.88);
  const skull = new THREE.SphereGeometry(0.052, 36, 24); skull.scale(1.05, 0.9, 1.0);
  mesh(skull, furPlain, J.head);
  const fore = new THREE.SphereGeometry(0.03, 20, 14); fore.scale(1.2, 0.6, 1.3); mesh(fore, furDark, J.head, 0.006, 0.03, 0);   // "chữ M" trán mướp
  for (const z of [-0.027, 0.027]) mesh(new THREE.SphereGeometry(0.031, 24, 16), furPlain, J.head, 0.02, -0.016, z);
  const muz = new THREE.SphereGeometry(0.024, 24, 16); muz.scale(1.0, 0.8, 1.15); mesh(muz, furLight, J.head, 0.045, -0.021, 0);
  mesh(new THREE.SphereGeometry(0.0072, 14, 10), pink, J.head, 0.067, -0.009, 0).scale.set(0.9, 0.7, 1.35);
  const chin = new THREE.SphereGeometry(0.016, 16, 12); mesh(chin, furLight, J.head, 0.036, -0.04, 0);
  J.ears = [];
  for (const sz of [-1, 1]) {
    const e = new THREE.Group(); e.position.set(-0.008, 0.038, sz * 0.027); J.head.add(e);
    const cg = new THREE.ConeGeometry(0.023, 0.05, 20, 1, false); cg.scale(1, 1, 0.42); cg.translate(0, 0.022, 0);
    mesh(cg, furPlain, e);
    const ig = new THREE.ConeGeometry(0.015, 0.035, 16); ig.scale(1, 1, 0.25); ig.translate(0.006, 0.018, 0); mesh(ig, pink, e);
    J.ears.push({ e, sz });
  }
  const et = HAS_DOM ? texOf(ctx, eyeCanvas(), 1, 1) : null;
  const eyeM = pmat(ctx, et ? '#ffffff' : '#d9a23a', { roughness: 0.06, clearcoat: 1, clearcoatRoughness: 0.02, ...(et ? { map: et } : {}) });
  for (const sz of [-1, 1]) {
    const eg = new THREE.SphereGeometry(0.0128, 24, 16); eg.rotateY(-Math.PI / 2);
    const em = mesh(eg, eyeM, J.head, 0.041, 0.007, sz * 0.023); em.rotation.y = sz * 0.5; em.scale.set(1, 0.92, 1);
    const lid = new THREE.SphereGeometry(0.0138, 20, 12, 0, Math.PI * 2, 0, Math.PI * 0.42); mesh(lid, furPlain, J.head, 0.04, 0.008, sz * 0.023).rotation.set(0, sz * 0.5, -0.35);
  }
  if (HAS_DOM) {
    const pts = [];
    for (const sz of [-1, 1]) for (let k = 0; k < 3; k++) {
      pts.push(new THREE.Vector3(0.056, -0.022 + k * 0.004, sz * 0.017), new THREE.Vector3(0.075 + k * 0.004, -0.018 - k * 0.008, sz * (0.055 + k * 0.004)));
    }
    const wl = new THREE.LineSegments(new THREE.BufferGeometry().setFromPoints(pts), new THREE.LineBasicMaterial({ color: '#d9d4ca', transparent: true, opacity: 0.35 }));
    wl.userData.ndSkip = true; J.head.add(wl);
  }

  // ---- chân: thon dần, đùi sau to (cơ), khớp tròn, bàn tròn
  // đoạn chân thon, hai đầu tròn (lathe: nửa cầu r0 → thân → nửa cầu r1), treo từ 0 xuống −len
  const seg = (r0, r1, len) => {
    const pts = [];
    for (let i = 0; i <= 8; i++) { const a = Math.PI / 2 - (i / 8) * Math.PI / 2; pts.push(new THREE.Vector2(r1 * Math.cos(a), -len - r1 * Math.sin(a))); }
    for (let i = 0; i <= 8; i++) { const a = (i / 8) * Math.PI / 2; pts.push(new THREE.Vector2(r0 * Math.cos(a), r0 * Math.sin(a))); }
    pts.sort((m, n) => m.y - n.y); pts[0].x = 0; pts[pts.length - 1].x = 0;
    return new THREE.LatheGeometry(pts, 20);
  };
  const LEG = p.legs || { f: [0.074, 0.072], r: [0.082, 0.074, 0.046] };
  const mkLeg = (x, y, z, front) => {
    const a = anchor(x, y, z);
    const hip = new THREE.Group(); a.add(hip);
    if (front) { const sb = new THREE.SphereGeometry(0.04, 20, 14); sb.scale(1.1, 1.3, 0.72); sb.translate(0, -0.012, 0); mesh(sb, fur, hip); mesh(seg(0.031, 0.02, LEG.f[0]), fur, hip); }
    else { const th = new THREE.SphereGeometry(0.047, 22, 16); th.scale(0.98, 1.3, 0.74); th.translate(0, -0.028, 0); mesh(th, fur, hip); mesh(seg(0.034, 0.02, LEG.r[0]), fur, hip); }
    const knee = new THREE.Group(); knee.position.set(0, -(front ? LEG.f[0] : LEG.r[0]), 0); hip.add(knee);
    mesh(seg(front ? 0.02 : 0.019, front ? 0.015 : 0.0135, front ? LEG.f[1] : LEG.r[1]), fur, knee);
    const ankle = new THREE.Group(); ankle.position.set(0, -(front ? LEG.f[1] : LEG.r[1]), 0); knee.add(ankle);
    if (!front) { mesh(seg(0.0135, 0.0125, LEG.r[2]), furPlain, ankle); }
    const pawG = new THREE.Group(); pawG.position.set(0, front ? 0 : -LEG.r[2], 0); ankle.add(pawG);
    const paw = new THREE.SphereGeometry(0.0165, 18, 12); paw.scale(1.35, 0.55, 1.0); paw.translate(0.008, -0.005, 0);
    mesh(paw, furLight, pawG);
    return { hip, knee, ankle, front };
  };
  J.legs = [mkLeg(0.1, -0.058, 0.047, true), mkLeg(0.1, -0.058, -0.047, true), mkLeg(-0.13, -0.045, 0.052, false), mkLeg(-0.13, -0.045, -0.052, false)];

  // ---- đuôi: ống mượt dọc đường cong (dựng lại khi dáng đổi)
  const tailA = anchor(-0.205, 0.035, 0);
  const tailM = new THREE.Mesh(new THREE.BufferGeometry(), furPlain); tailM.castShadow = true; tailA.add(tailM);
  const tipM = new THREE.Mesh(new THREE.SphereGeometry(0.0105, 14, 10), furDark); tipM.castShadow = true; tailA.add(tipM);
  let tailKey = '';
  const buildTail = (curl, swing) => {
    const k = `${curl.toFixed(2)}|${swing.toFixed(2)}`; if (k === tailKey) return; tailKey = k;
    const pts = []; let x = 0, y = 0, z = 0, ang = 0.2, yaw = 0;       // ang: góc ngẩng so với hướng −x (lên = +)
    for (let i = 0; i <= 8; i++) {
      pts.push(new THREE.Vector3(x, y, z));
      ang += curl * 0.16; yaw += swing * 0.12;
      const L = 0.036;
      x += -L * Math.cos(ang) * Math.cos(yaw); y += L * Math.sin(ang); z += L * Math.cos(ang) * Math.sin(yaw);
    }
    const curve = new THREE.CatmullRomCurve3(pts);
    const g = new THREE.TubeGeometry(curve, 40, 0.0135, 12, false);
    const prs = g.attributes.position, nrm = g.attributes.normal, P0 = new THREE.Vector3();
    for (let i = 0; i < prs.count; i++) {                                // thon dần về ngọn
      const t = Math.floor(i / 13) / 40, r = 1 - 0.38 * t;
      const cpt = curve.getPointAt(Math.min(1, t)); P0.set(prs.getX(i), prs.getY(i), prs.getZ(i)).sub(cpt).multiplyScalar(r).add(cpt);
      prs.setXYZ(i, P0.x, P0.y, P0.z);
    }
    g.computeVertexNormals(); void nrm;
    tailM.geometry.dispose(); tailM.geometry = g; tipM.position.copy(curve.getPointAt(1));
  };

  // ---- trạng thái + áp dáng (đọc giá trị khởi tạo từ tham số prop p: spread, crouch, reach… hoạt động ngay từ frame 0)
  const S = { righting: p.righting ?? null, twist_front: p.twist_front ?? 0, twist_rear: p.twist_rear ?? 0, bend: p.bend ?? 0,
    tuck_front: p.tuck_front ?? 0, tuck_rear: p.tuck_rear ?? 0, reach: p.reach ?? 0, spread: p.spread ?? 0, flex: p.flex ?? 0,
    tail: p.tail ?? 0.6, tail_swing: p.tail_swing ?? 0, head_turn: p.head_turn ?? 0, ears_back: p.ears_back ?? 0, crouch: p.crouch ?? 0 };
  const apply = () => {
    let { twist_front: tf, twist_rear: tr, bend, tuck_front: tkf, tuck_rear: tkr, reach, spread, flex, tail, tail_swing: tsw } = S;
    let reachF = reach, reachR = reach, ears = S.ears_back;
    if (S.righting !== null && S.righting !== undefined && S.righting >= 0) {   // < 0 = chưa bật (dùng twist_*)
      const r = clamp(S.righting);
      const a = sstep(0.06, 0.46, r), b = sstep(0.4, 0.84, r);
      tf = 180 * (1 - a); tr = 180 * (1 - b) + 14 * Math.sin(Math.PI * clamp(r / 0.46)) * (1 - b);
      tkf = Math.max(tkf, Math.sin(Math.PI * clamp((r - 0.04) / 0.5)) * 0.95);
      tkr = Math.max(tkr, Math.sin(Math.PI * clamp((r - 0.38) / 0.5)) * 0.9);
      reachR = Math.max(reachR, (1 - tkr) * sstep(0.02, 0.2, r) * (1 - sstep(0.85, 1, r)) + sstep(0.82, 1, r));
      reachF = Math.max(reachF, sstep(0.42, 0.7, r));
      bend = Math.max(bend, 34 * Math.sin(Math.PI * clamp(r / 0.9)));
      tsw = tsw + 1.4 * Math.sin(Math.PI * 2 * clamp(r / 0.9));
      ears = Math.max(ears, 0.6);
    }
    st.tf = tf; st.tr = tr; st.beta = bend;
    deformTorso(); placeAnchors();
    J.head.rotation.set(0, S.head_turn * Math.PI / 180, -0.15 + 0.2 * flex);
    J.ears.forEach(({ e, sz }) => { e.rotation.set(sz * (-0.22 - 0.5 * ears), 0, -0.85 * ears); });
    J.legs.forEach((L, i) => {
      const side = i % 2 ? -1 : 1;
      const tuck = L.front ? tkf : tkr, rc = L.front ? reachF : reachR;
      const relax = (1 - spread) * (1 - tuck);
      const swing = L.front ? (0.12 * rc + 1.15 * tuck + 0.75 * spread - 0.25 * flex)
        : (0.32 * relax - 0.1 * rc + 1.0 * tuck - 0.85 * spread + 0.35 * flex);
      L.hip.rotation.set(-side * (1.2 * spread + 0.05), 0, swing);
      const bendK = L.front ? (-2.1 * tuck - 0.45 * flex) : -(2.0 * tuck + 0.9 * flex + 0.5 * relax * (1 - 0.6 * rc));
      L.knee.rotation.set(0, 0, bendK);
      L.ankle.rotation.set(0, 0, L.front ? -0.3 * spread + 0.35 * flex : (0.95 * tuck + 0.6 * flex + 0.32 * relax));
    });
    buildTail(tail, tsw);
    body.position.y = -0.06 * (S.crouch + flex * 0.6);
  };
  apply();
  const set = {}; for (const k of Object.keys(S)) set[k] = (v) => { S[k] = v; };
  return { g: root, set, tick: () => apply(), joints: { headMesh: J.head } };
}

// ---------- giọt nước theo đường kính ----------
// d (mm): < 1 → cầu; 1–4.5 → đáy dẹt dần ("bánh hamburger"); bag 0..1 → phồng thành túi dù (màng mỏng + vành dày);
// burst 0..1 → túi biến mất, vành vỡ thành giọt con văng ra. shape: "tear" = hình giọt lệ (chỉ dùng làm lầm tưởng).
function dropProfile(THREE, d, bag, shape) {
  const pts = [];
  if (shape === 'tear') {
    for (let i = 0; i <= 40; i++) {
      const t = i / 40, th = -Math.PI / 2 + t * Math.PI;                  // từ đáy lên
      const r = t < 0.62 ? Math.cos(th) : Math.cos(th) * (1 - sstep(0.62, 1, t) * 0.55);
      const y = t < 0.62 ? Math.sin(th) : Math.sin(th) + sstep(0.62, 1, t) * 1.1;
      pts.push(new THREE.Vector2(Math.max(0, r * (1 - sstep(0.85, 1, t))), y));
    }
    pts[pts.length - 1].x = 0; return pts;
  }
  const k = clamp((d - 1) / 3.5);                                          // 0 cầu → 1 bánh dẹt
  if (bag <= 0.001) {
    for (let i = 0; i <= 48; i++) {
      const th = -Math.PI / 2 + (i / 48) * Math.PI;
      let x = Math.cos(th) * (1 + 0.12 * k), y = Math.sin(th) * (th > 0 ? 1 - 0.18 * k : 1 - 0.72 * k);
      if (th < 0 && Math.abs(x) < 0.75) y += 0.18 * k * (1 - (x / 0.75) ** 2) * sstep(0.6, 1, k + 0.4);   // đáy lõm nhẹ
      pts.push(new THREE.Vector2(Math.max(0, x), y));
    }
    pts[0].x = 0; pts[pts.length - 1].x = 0; return pts;
  }
  // túi: vỏ mỏng (ngoài lên → trong xuống) + vành dày ở đáy
  const w = 1.15 + 0.9 * bag, hgt = 0.35 + 2.1 * bag, th = 0.05 + 0.12 * (1 - bag);
  const n = 32;
  pts.push(new THREE.Vector2(w * 0.8, -0.18));
  pts.push(new THREE.Vector2(w * 1.02, -0.05));
  for (let i = 0; i <= n; i++) { const a = (i / n) * Math.PI / 2; pts.push(new THREE.Vector2(Math.max(0.0, w * Math.cos(a)), hgt * Math.sin(a))); }
  for (let i = n; i >= 0; i--) { const a = (i / n) * Math.PI / 2; pts.push(new THREE.Vector2(Math.max(0.0, (w - th) * Math.cos(a)), (hgt - th) * Math.sin(a))); }
  pts.push(new THREE.Vector2(w * 0.72, 0.02));
  pts.push(new THREE.Vector2(w * 0.8, -0.18));
  return pts;
}
export function raindrop(ctx, p = {}) {
  const { THREE } = ctx;
  const root = new THREE.Group(); ctx.world.add(root);
  const r = p.r ?? 0.1;
  const water = pmat(ctx, 'water', isCinema(ctx) ? { color: new THREE.Color('#d9eeff'), roughness: 0.04, transmission: 0.72, ior: 1.333,
    thickness: r * 1.6, attenuationColor: new THREE.Color('#9cd3ff'), attenuationDistance: r * 5, clearcoat: 1, clearcoatRoughness: 0.02,
    sheen: 0.85, sheenColor: new THREE.Color('#a8dcff'), envMapIntensity: 3.2, specularIntensity: 1, side: THREE.DoubleSide,
    iridescence: 0, emissive: new THREE.Color('#19446e'), emissiveIntensity: 0.65 } : {});
  const domeMat = water.clone ? water.clone() : water;
  const mesh = new THREE.Mesh(new THREE.SphereGeometry(r, 32, 20), domeMat); mesh.castShadow = false; root.add(mesh);
  const kids = [];
  for (let i = 0; i < 28; i++) {
    const fine = i >= 14, kr = r * (fine ? 0.05 + 0.05 * hsh(i, 4) : 0.11 + 0.12 * hsh(i, 3));
    const m = new THREE.Mesh(new THREE.SphereGeometry(kr, 16, 12), water); m.visible = false; root.add(m);
    kids.push({ m, fine, a: ((i % 14) / 14) * Math.PI * 2 + hsh(i, 1) * 0.45, v: (fine ? 1.35 : 0.85) + hsh(i, 2) * 0.85, dy: hsh(i, 5) });
  }
  const S = { d: p.d ?? 2, bag: p.bag ?? 0, burst: p.burst ?? 0, shape: p.shape || null, wobble: p.wobble ?? 0 };
  let key = '';
  const rebuild = () => {
    const kk = `${S.shape}|${Math.round(S.d * 20)}|${Math.round(S.bag * 40)}`;
    if (kk === key) return; key = kk;
    const prof = dropProfile(THREE, S.shape === 'sphere' ? 0.5 : S.d, S.shape ? 0 : S.bag, S.shape);
    const gg = new THREE.LatheGeometry(prof, 48); gg.scale(r, r, r); gg.computeVertexNormals();
    mesh.geometry.dispose(); mesh.geometry = gg;
  };
  const tick = (f) => {
    rebuild();
    const b = clamp(S.burst);
    if (isCinema(ctx) && domeMat.isMeshPhysicalMaterial) {             // túi phồng = màng nước mỏng; vỡ dần 0..0.32 thay vì tắt phụp 1 frame
      domeMat.thickness = r * (1.6 - 1.45 * clamp(S.bag)); domeMat.iridescence = 0.85 * clamp(S.bag); domeMat.iridescenceIOR = 1.33;
      domeMat.transparent = true; domeMat.opacity = 1 - sstep(0.02, 0.32, b);
    }
    mesh.visible = b < 0.32;
    const wob = S.wobble ? 1 + 0.04 * S.wobble * Math.sin(f * 0.9) : 1, str = 1 + b * 1.25;
    mesh.scale.set(wob * str, (2 - wob) * (1 + b * 0.45), wob * str);
    const ring = r * (1.15 + 0.9 * clamp(S.bag + 0.5));
    kids.forEach((k) => {
      k.m.visible = b >= 0.03;
      if (!k.m.visible) return;
      const rr = ring * ((k.fine ? 0.45 : 1.0) + 1.8 * b * k.v);
      const yOff = k.fine ? r * (0.9 - 2.6 * b * (0.4 + k.dy)) : -r * (0.18 + 2.0 * b * b * (0.55 + k.dy));
      k.m.position.set(Math.cos(k.a) * rr, yOff, Math.sin(k.a) * rr);
    });
  };
  tick(0);
  const set = {}; for (const k of Object.keys(S)) set[k] = (v) => { S[k] = v; };
  return { g: root, set, tick };
}

// ---------- mưa đá (hailstone) ----------
// Các vỏ băng lồng nhau như củ hành: vỏ chẵn = băng đục (bọt khí, trắng), vỏ lẻ = băng trong. grow 0..1 = viên lớn dần (vỏ ngoài
// cùng phồng từ bán kính vỏ trong ra bán kính của nó); cut 0..1 = mở một múi (tới 120°) để thấy các lớp. Mặt ngoài sần (nhiễu
// theo hướng, tất định). r = bán kính hiển thị khi grow = 1.
export function hailstone(ctx, p = {}) {
  const { THREE } = ctx;
  const root = new THREE.Group(); ctx.world.add(root);
  const r = p.r ?? 0.1, n = Math.max(2, Math.min(9, p.layers ?? 6));
  const clear = pmat(ctx, '#e9f3ff', isCinema(ctx) ? { roughness: 0.12, transmission: 0.92, ior: 1.31, thickness: r * 0.5, clearcoat: 1,
    clearcoatRoughness: 0.08, envMapIntensity: 2.0, side: THREE.DoubleSide, emissive: new THREE.Color('#0a1424') } : {});
  // vòng 26 (khán giả hail-r2 F7): lớp đục phải TRẮNG ĐỤC thật (không truyền sáng) để mặt cắt đọc ra vòng đục/trong như lát hành
  const milky = pmat(ctx, '#f6f8ff', isCinema(ctx) ? { roughness: 0.9, transmission: 0.0, sheen: 0.8,
    sheenColor: new THREE.Color('#ffffff'), envMapIntensity: 0.9, side: THREE.DoubleSide, emissive: new THREE.Color('#2e3545') } : {});
  const shells = [];
  for (let i = 0; i < n; i++) {
    const m = new THREE.Mesh(new THREE.SphereGeometry(1, 8, 6), (n - 1 - i) % 2 ? clear : milky); m.castShadow = i === n - 1; root.add(m);
    shells.push({ m, R: r * (0.16 + 0.84 * (i + 1) / n) * (i === n - 1 ? 1 : 0.94), key: '' });   // vỏ ngoài cùng = băng đục
  }
  const S = { grow: p.grow ?? 1, cut: p.cut ?? 0 };
  const geo = (sh, i, cut) => {
    const k = `${Math.round(cut * 40)}`;
    if (sh.key === k) return; sh.key = k;
    const open = clamp(cut) * Math.PI * 0.67;
    const gg = new THREE.SphereGeometry(1, 56, 36, open / 2, Math.PI * 2 - open);
    const pa = gg.attributes.position, v = new THREE.Vector3();
    for (let j = 0; j < pa.count; j++) {                                   // sần: nhiễu theo hướng (mạnh hơn ở vỏ ngoài)
      v.fromBufferAttribute(pa, j);
      const nz = Math.sin(v.x * 7.1 + i * 1.7) * Math.sin(v.y * 6.3 + i) * Math.sin(v.z * 5.7 + 2 * i);
      const outer = i === n - 1;                                          // chỉ vỏ ngoài sần; vỏ trong tròn, nằm gọn bên trong
      const bump = outer ? 1 + 0.03 + 0.03 * nz + 0.012 * Math.sin(v.x * 17 + v.z * 13 + i) : 1;
      pa.setXYZ(j, v.x * bump, v.y * bump, v.z * bump);
    }
    gg.computeVertexNormals(); sh.m.geometry.dispose(); sh.m.geometry = gg;
  };
  const tick = () => {
    const sN = clamp(S.grow) * n;
    let topVis = 0;
    shells.forEach((sh, i) => {
      geo(sh, i, S.cut);
      const prevR = i ? shells[i - 1].R : r * 0.08;
      const fr = clamp(sN - i);                                            // 0 = chưa có lớp này, 1 = đủ
      sh.m.visible = fr > 0.001 || i === 0;
      if (sh.m.visible) topVis = i;
      const rr = i === 0 ? Math.max(r * 0.05, sh.R * Math.max(0.3, fr)) : prevR + (sh.R - prevR) * fr;
      sh.m.scale.setScalar(rr);
    });
    // vòng 26: khi chưa bổ múi (cut ≈ 0), vỏ đang lộ ngoài cùng luôn là băng đục sần (không nhấp nháy trắng/thuỷ tinh như mắt kính)
    shells.forEach((sh, i) => { sh.m.material = S.cut < 0.02 && i === topVis ? milky : ((n - 1 - i) % 2 ? clear : milky); });
  };
  tick();
  return { g: root, set: { grow: (v) => { S.grow = v; }, cut: (v) => { S.cut = v; } }, tick };
}

// ---------- bàn tay ngửa (người thật, không ma-nơ-canh) ----------
export function hand(ctx, p = {}) {
  const { THREE } = ctx;
  const root = new THREE.Group(); ctx.world.add(root);
  const skin = pmat(ctx, p.skin || '#b98368', { roughness: 0.42, clearcoat: 0.45, clearcoatRoughness: 0.2, sheen: 0.45, sheenRoughness: 0.5, sheenColor: new THREE.Color('#ffd7c2') });
  const sleeve = pmat(ctx, p.sleeve || '#182230', { roughness: 0.88, sheen: 0.4 });
  const palm = new THREE.SphereGeometry(1, 40, 24); palm.scale(0.044, 0.013, 0.05);
  const pm = new THREE.Mesh(palm, skin); pm.castShadow = true; pm.receiveShadow = true; root.add(pm);
  const heel = new THREE.Mesh(new THREE.SphereGeometry(0.028, 24, 16), skin); heel.position.set(0, -0.004, 0.036); heel.scale.set(1.35, 0.55, 1); root.add(heel);
  const fingers = [[-0.032, 0.052, 0.0088, 0.84, 0.06], [-0.011, 0.058, 0.0094, 1, 0.02], [0.01, 0.056, 0.0092, 0.95, -0.02], [0.029, 0.048, 0.008, 0.78, -0.06]];
  const curl = p.curl ?? 0.28;
  // tuần 27: đầu ngón (đốt xa + đầu ngón cái) dùng vật liệu riêng + lưới mịn hơn để `wrinkle` có chỗ tạo nếp (chỉ khi dùng)
  const wantsWrinkle = p.wrinkle !== undefined || (Array.isArray(p.keys) && p.keys.some((k) => k && k.wrinkle !== undefined));
  const tipSkin = wantsWrinkle ? skin.clone() : skin;
  const baseSkin = skin.color.clone();
  const joints = [], tips = [], pullG = [];
  fingers.forEach(([x, z0, r, k, sp], fi) => {
    let parent = root, z = -z0 + 0.008;
    const lens = [0.036 * k, 0.024 * k, 0.017 * k];
    for (let j = 0; j < 3; j++) {
      const jg = new THREE.Group(); jg.position.set(j ? 0 : x, j ? 0 : 0.002, j ? -lens[j - 1] : z);
      jg.rotation.set(curl * (0.22 + 0.24 * j), j ? 0 : sp, 0); parent.add(jg); joints.push([jg, j]);
      if (j === 0 && fi === 1) pullG.push([jg, jg.position.z]);
      const tip = wantsWrinkle && j === 2;
      const gg = new THREE.CapsuleGeometry(r * (1 - 0.12 * j), lens[j], tip ? 10 : 6, tip ? 40 : 14); gg.rotateX(Math.PI / 2); gg.translate(0, 0, -lens[j] / 2);
      const me = new THREE.Mesh(gg, tip ? tipSkin : skin); me.castShadow = true; jg.add(me); parent = jg;
      if (tip) tips.push({ g: gg, r: r * (1 - 0.24), len: lens[j], seed: fi * 1.7 });
    }
  });
  const th = new THREE.Group(); th.position.set(-0.042, -0.002, 0.018); th.rotation.set(0.28, 0.62, 0.18); root.add(th);
  const tBase = new THREE.CapsuleGeometry(0.012, 0.028, 6, 14); tBase.rotateX(Math.PI / 2); tBase.translate(0, 0, -0.016); th.add(new THREE.Mesh(tBase, skin));
  const tTip = new THREE.CapsuleGeometry(0.0095, 0.024, wantsWrinkle ? 10 : 6, wantsWrinkle ? 40 : 14); tTip.rotateX(Math.PI / 2); tTip.translate(0, 0.004, -0.044);
  th.add(new THREE.Mesh(tTip, tipSkin));
  if (wantsWrinkle) tips.push({ g: tTip, r: 0.0095, len: 0.024, seed: 9.1 });
  // nếp nhăn do nước: rãnh dọc lõm vào ở mặt đệm (+y, lòng bàn tay ngửa), đệm ngón xẹp nhẹ, da tái — hình học thật
  tips.forEach((t) => {
    const pos = t.g.attributes.position;
    t.base = Float32Array.from(pos.array); t.nrm = Float32Array.from(t.g.attributes.normal.array);
    t.g.boundingBox = null; t.g.computeBoundingBox(); t.z0 = t.g.boundingBox.min.z; t.z1 = t.g.boundingBox.max.z;
  });
  const setWrinkle = (w) => {
    const W = Math.max(0, Math.min(1, Number(w) || 0));
    tips.forEach((t) => {
      const pos = t.g.attributes.position, a = pos.array;
      for (let i = 0; i < pos.count; i++) {
        const bx = t.base[i * 3], by = t.base[i * 3 + 1], bz = t.base[i * 3 + 2];
        const nx = t.nrm[i * 3], ny = t.nrm[i * 3 + 1], nz = t.nrm[i * 3 + 2];
        const pad = Math.max(0, ny) ** 0.7 * 0.8 + 0.2;                                   // mặt đệm nhăn rõ, mu ngón nhẹ
        const along = (bz - t.z0) / Math.max(1e-6, t.z1 - t.z0);                          // 0 = đầu ngón, 1 = khớp
        const reach = Math.max(0, 1 - Math.max(0, along - 0.15) / 0.85) ** 0.6;           // nếp tập trung ở đầu ngón
        // rãnh chạy dọc ngón (theo x ngang ngón), uốn lượn nhẹ theo chiều dài — giống nếp nhăn thật, không dồn về chóp
        const ridge = 0.5 + 0.5 * Math.sin((bx / t.r) * 9.5 + 1.3 * Math.sin(bz * 420 + t.seed) + t.seed);
        const d = -W * t.r * (0.05 + 0.2 * pad * reach * ridge ** 1.6);
        a[i * 3] = bx + nx * d; a[i * 3 + 1] = by + ny * d; a[i * 3 + 2] = bz + nz * d;
      }
      pos.needsUpdate = true; t.g.computeVertexNormals();
    });
    if (tipSkin !== skin) tipSkin.color.copy(baseSkin).lerp(new THREE.Color('#d8b3a6'), 0.45 * W);
  };
  const setCurl = (v) => joints.forEach(([jg, j]) => { jg.rotation.x = Number(v) * (0.22 + 0.24 * j); });
  // kéo duỗi ngón trỏ dọc trục (bẻ khớp): tối đa ~8 mm, ngón vẫn dính vào bàn tay
  const setPull = (v) => pullG.forEach(([jg, z0]) => { jg.position.z = z0 - 0.008 * Math.max(0, Math.min(1, Number(v) || 0)); });
  if (p.wrinkle) setWrinkle(p.wrinkle);
  if (p.pull) setPull(p.pull);
  // arm_len (m, mặc định 1.1 như cũ): cảnh cận tay dùng ống tay ngắn để máy tự canh nhắm vào bàn tay, không vào ống tay áo
  const armL = Math.max(0.12, Number(p.arm_len ?? 1.1));
  const arm = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05 + 0.018 * armL / 1.1, armL, 24), sleeve);
  arm.rotation.x = Math.PI / 2 + 0.08; arm.position.set(0, -0.055 * armL / 1.1, 0.06 + armL / 2); root.add(arm);
  const wrist = new THREE.Mesh(new THREE.CylinderGeometry(0.032, 0.036, 0.08, 20), skin); wrist.rotation.x = Math.PI / 2; wrist.position.set(0, -0.004, 0.07); root.add(wrist);
  return { g: root, set: { curl: setCurl, pull: setPull, ...(wantsWrinkle ? { wrinkle: setWrinkle } : {}) } };
}
