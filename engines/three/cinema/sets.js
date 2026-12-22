// Bối cảnh điện ảnh ban đêm — tách từ engines/three/cinema.js (PHẦN F2); cinema.js vẫn là cửa vào và re-export.
import { volumetricSpotlight } from '../props.js';
import { HAS_DOM, TEX, cv, emis, hsh, instanced, lerp, mergeGeometries, pmat, radialCanvas, speckle, sstep, texOf } from './kit.js';

function concreteTex(ctx, seed, base) {
  const key = `conc${seed}${base}`; if (TEX[key]) return TEX[key];
  if (!HAS_DOM) return null;
  const [c, g] = cv(512, 512); g.fillStyle = base; g.fillRect(0, 0, 512, 512);
  speckle(g, 512, 512, seed, 2600, 0.07, 3);
  for (let i = 0; i < 40; i++) {                                 // vệt mưa chảy dọc, loang bẩn
    const x = hsh(i, seed + 9) * 512, len = 60 + hsh(i, seed + 8) * 240, y = hsh(i, seed + 7) * 512;
    const gr = g.createLinearGradient(x, y, x, y + len); gr.addColorStop(0, 'rgba(0,0,0,0.10)'); gr.addColorStop(1, 'rgba(0,0,0,0)');
    g.fillStyle = gr; g.fillRect(x, y, 3 + hsh(i, seed + 6) * 8, len);
  }
  g.strokeStyle = 'rgba(0,0,0,0.28)'; g.lineWidth = 2;               // mạch tấm
  for (let k = 0; k <= 4; k++) { g.beginPath(); g.moveTo(0, k * 128); g.lineTo(512, k * 128); g.stroke(); }
  g.beginPath(); g.moveTo(256, 0); g.lineTo(256, 512); g.stroke();
  return (TEX[key] = c);
}
function asphaltCanvas(seed) {
  const [c, g] = cv(512, 512); g.fillStyle = '#1a1b1e'; g.fillRect(0, 0, 512, 512);
  speckle(g, 512, 512, seed, 9000, 0.12, 2);
  return c;
}
function puddleCanvas(seed) {                                      // roughnessMap: vũng nước = trơn (tối) → phản chiếu
  const [c, g] = cv(512, 512); g.fillStyle = '#a0a0a0'; g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 22; i++) {
    const x = hsh(i, seed) * 512, y = hsh(i, seed + 1) * 512, r = 20 + hsh(i, seed + 2) * 70;
    const gr = g.createRadialGradient(x, y, 0, x, y, r); gr.addColorStop(0, 'rgba(10,10,10,0.95)'); gr.addColorStop(0.7, 'rgba(30,30,30,0.6)'); gr.addColorStop(1, 'rgba(160,160,160,0)');
    g.fillStyle = gr; g.beginPath(); g.ellipse(x, y, r * 1.6, r, hsh(i, seed + 3) * 3, 0, Math.PI * 2); g.fill();
  }
  speckle(g, 512, 512, seed + 5, 4000, 0.15, 2);
  return c;
}
function tileCanvas(seed, base) {
  const [c, g] = cv(256, 256); g.fillStyle = base; g.fillRect(0, 0, 256, 256); speckle(g, 256, 256, seed, 1200, 0.08, 2);
  g.strokeStyle = 'rgba(0,0,0,0.35)'; g.lineWidth = 2;
  for (let k = 0; k <= 4; k++) { g.beginPath(); g.moveTo(0, k * 64); g.lineTo(256, k * 64); g.stroke(); g.beginPath(); g.moveTo(k * 64, 0); g.lineTo(k * 64, 256); g.stroke(); }
  return c;
}

// ---------- cửa sổ có phòng bên trong (interior mapping, instanced) ----------
// Mỗi cửa sổ là một mặt phẳng; shader bắn tia vào một hộp phòng ảo phía sau kính → thấy tường/sàn/trần + đèn trần +
// rèm, đổi phối cảnh đúng khi máy di chuyển (thứ làm mặt tiền "thật" khi camera bay dọc toà nhà).
// iData = (seed, lit 0/1, tông 0..1: ấm → TV lạnh, rèm 0..1)
function windowMaterial(ctx, { w, h, depth = 3.2, fog = 0.012, fogCol = '#05070c', kind = 'home' }) {
  const { THREE } = ctx;
  return new THREE.ShaderMaterial({
    uniforms: { uSize: { value: new THREE.Vector2(w, h) }, uDepth: { value: depth }, uFogD: { value: fog },
      uFogCol: { value: new THREE.Color(ctx.C(fogCol)) }, uClinic: { value: kind === 'clinic' ? 1 : 0 } },
    vertexShader: `attribute vec4 iData; varying vec3 vO; varying vec3 vCam; varying vec4 vData; varying float vDist;
      void main(){
        mat4 m = modelMatrix;
        #ifdef USE_INSTANCING
          m = modelMatrix * instanceMatrix;
        #endif
        vec4 wp = m * vec4(position, 1.);
        vO = position; vCam = (inverse(m) * vec4(cameraPosition, 1.)).xyz; vData = iData;
        vec4 mv = viewMatrix * wp; vDist = -mv.z; gl_Position = projectionMatrix * mv; }`,
    fragmentShader: `uniform vec2 uSize; uniform float uDepth, uFogD, uClinic; uniform vec3 uFogCol;
      varying vec3 vO; varying vec3 vCam; varying vec4 vData; varying float vDist;
      float h1(float n){ return fract(sin(n*127.1)*43758.5453); }
      void main(){
        vec3 o = vO; vec3 d = normalize(o - vCam); d.z = min(d.z, -1e-3);
        vec2 hs = uSize * .5;
        vec3 rmin = vec3(-hs.x*1.9, -hs.y*1.55, -uDepth), rmax = vec3(hs.x*1.9, hs.y*1.35, 0.);
        vec3 t1 = (rmin - o) / d, t2 = (rmax - o) / d, tf = max(t1, t2);
        float t = min(min(tf.x, tf.y), tf.z); vec3 p = o + d * t;
        float seed = vData.x, lit = vData.y, tint = vData.z, cur = vData.w;
        vec3 warm = mix(vec3(1., .58, .27), vec3(1., .80, .60), tint);
        if (tint > .86) warm = vec3(.50, .66, 1.);
        if (uClinic > .5) warm = vec3(.86, .95, 1.);
        vec3 col;
        if (tf.z <= min(tf.x, tf.y)) {
          col = mix(vec3(.58,.53,.47), vec3(.42,.40,.38), h1(seed*3.1));
          if (uClinic > .5) col = vec3(.62,.72,.72);
          vec2 q = p.xy;
          if (abs(q.x - (h1(seed) - .5) * hs.x) < hs.x * .18 && abs(q.y - hs.y * .3) < hs.y * .12) col *= .72;   // tranh nhỏ
          if (q.y < rmin.y + hs.y * .55 && abs(q.x - (h1(seed*5.) - .5) * hs.x) < hs.x * 1.1) col = vec3(.16,.12,.10) + h1(seed*7.) * .08; // sofa
        } else if (tf.y <= tf.x) {
          col = p.y < 0. ? vec3(.30,.21,.15) : vec3(.78,.75,.70);
          if (uClinic > .5 && p.y < 0.) col = vec3(.55,.6,.6);
        } else {
          col = vec3(.50,.46,.42) * .8;
        }
        vec3 L = vec3((h1(seed*2.)-.5)*hs.x, rmax.y - .05, -uDepth * .45);
        float att = 1. / (1. + 1.8 * dot(p - L, p - L));
        col *= lit > .5 ? warm * (.30 + 2.9 * att) : vec3(.018, .022, .03);
        float cx = abs(o.x) / hs.x;
        float curtain = step(.15, cur) * smoothstep(.62 - cur * .35, .66 - cur * .35, cx);
        col = mix(col, (lit > .5 ? warm * vec3(.95, .72, .55) * .62 : vec3(.025)), curtain * .93);
        float fr = pow(1. - abs(d.z), 4.);
        vec3 refl = mix(vec3(.015, .02, .035), vec3(.07, .08, .11), clamp(o.y / hs.y * .5 + .5, 0., 1.));
        col = mix(col, refl, .10 + .75 * fr);
        float fg = 1. - exp(-uFogD * uFogD * vDist * vDist);
        gl_FragColor = vec4(mix(col, uFogCol, fg), 1.);
      }`,
  });
}

// ---------- mặt tiền ----------
/**
 * Mặt tiền nhiều tầng. Toạ độ: mặt trước tại z = o.z, tâm bề ngang x = o.x, sàn đường y = 0.
 * Tầng k (1 = trệt) có mặt sàn y = floorY(k): trệt 0, tầng k ≥ 2: gh + (k-2)·fh. Ban công ở các bay `balcony_bays`.
 */
export function facade(ctx, parent, o = {}) {
  const { THREE } = ctx;
  const seed = o.seed ?? 3, floors = o.floors ?? 10, fh = o.fh ?? 3.0, gh = o.gh ?? 4.2, bays = o.bays ?? 5, bw = o.bay_w ?? 3.4;
  const W = bays * bw, H = gh + (floors - 1) * fh + (o.parapet === false ? 0 : 0.9), z0 = o.z ?? 0, x0 = (o.x ?? 0) - W / 2;
  const root = new THREE.Group(); parent.add(root);
  const floorY = (k) => (k <= 1 ? 0 : gh + (k - 2) * fh);
  const bayX = (b) => x0 + (b + 0.5) * bw;
  const wallCol = o.color || ['#4b4640', '#3f4246', '#5a4a3e', '#3c3a37'][seed % 4];
  const ct = concreteTex(ctx, seed, wallCol);
  const wallMat = pmat(ctx, ct ? '#ffffff' : wallCol, { roughness: 0.93, ...(ct ? { map: texOf(ctx, ct, W / 6, H / 6) } : {}) });
  const depth = o.depth ?? 12;
  const box = (w, h, d, x, y, z) => { if (w <= 0 || h <= 0) return; const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), wallMat); m.position.set(x, y, z); m.castShadow = true; m.receiveShadow = true; root.add(m); };
  if (o.clinic) {                                    // chừa lỗ cho phòng khám 3D thật: tấm mặt tiền 0.4 m quanh lỗ + khối sau phòng
    const hx = x0 + (o.clinic.bay + 0.5) * bw, hw = bw - 0.4, hh = 2.85, t = 0.4;
    box(hx - hw / 2 - x0, H, t, (x0 + hx - hw / 2) / 2, H / 2, z0 - t / 2);
    box(x0 + W - (hx + hw / 2), H, t, (hx + hw / 2 + x0 + W) / 2, H / 2, z0 - t / 2);
    box(hw, H - hh, t, hx, hh + (H - hh) / 2, z0 - t / 2);
    box(W, H, depth - 4.2, x0 + W / 2, H / 2, z0 - 4.2 - (depth - 4.2) / 2);
  } else box(W, H, depth, x0 + W / 2, H / 2, z0 - depth / 2);
  const trim = pmat(ctx, '#2a2a2b', { roughness: 0.6, metalness: 0.4 });
  const ledge = pmat(ctx, '#6a645c', { roughness: 0.85 });
  // gờ sàn giữa các tầng + mái
  const bands = [];
  for (let k = 2; k <= floors; k++) bands.push([x0 + W / 2, floorY(k) - 0.08, z0 + 0.07]);
  bands.push([x0 + W / 2, H - 0.12, z0 + 0.1]);
  instanced(ctx, new THREE.BoxGeometry(W + 0.2, 0.16, 0.16), ledge, bands, root);
  const balcB = new Set(o.balcony_bays ?? [1, 3]);
  const wins = [], doors = [], frames = [], sills = [], acs = [];
  const ww = o.win_w ?? 1.5, wh = o.win_h ?? 1.7;
  for (let k = 2; k <= floors; k++) {
    for (let b = 0; b < bays; b++) {
      const id = k * 31 + b * 7 + seed * 101;
      const lit = hsh(id, 1) < (o.lit ?? 0.45) ? 1 : 0;
      const data = [hsh(id, 2) * 100, lit, hsh(id, 3), hsh(id, 4)];
      if (balcB.has(b)) {
        const dw = 1.2, dh = 2.25;
        doors.push({ t: [bayX(b), floorY(k) + dh / 2 + 0.05, z0 + 0.012], d: data, w: dw, h: dh });
        frames.push([bayX(b), floorY(k) + dh / 2 + 0.05, z0 + 0.03, 0, 0, 0, dw / ww, dh / wh, 1]);
      } else {
        wins.push({ t: [bayX(b), floorY(k) + 0.95 + wh / 2, z0 + 0.012], d: data });
        frames.push([bayX(b), floorY(k) + 0.95 + wh / 2, z0 + 0.03, 0, 0, 0, 1, 1, 1]);
        sills.push([bayX(b), floorY(k) + 0.9, z0 + 0.08]);
        if (hsh(id, 5) < (o.ac ?? 0.3)) acs.push([bayX(b) + (hsh(id, 6) > 0.5 ? 0.5 : -0.5) * ww, floorY(k) + 0.45, z0 + 0.26]);
      }
    }
  }
  const mkWins = (list, w, h, kind = 'home') => {
    if (!list.length) return;
    const geo = new THREE.PlaneGeometry(w, h);
    const arr = new Float32Array(list.length * 4); list.forEach((x, i) => arr.set(x.d, i * 4));
    geo.setAttribute('iData', new THREE.InstancedBufferAttribute(arr, 4));
    const m = windowMaterial(ctx, { w, h, fog: o.fog ?? 0.012, kind });
    const im = instanced(ctx, geo, m, list.map((x) => x.t), root, false); im.receiveShadow = false;
    im.userData.ndInstanced = true;
  };
  mkWins(wins, ww, wh); mkWins(doors, 1.2, 2.25);
  // khung cửa (4 thanh + đố giữa)
  const fw = 0.07;
  const fgeo = mergeGeometries([
    new THREE.BoxGeometry(ww + fw * 2, fw, 0.08).translate(0, wh / 2, 0), new THREE.BoxGeometry(ww + fw * 2, fw, 0.08).translate(0, -wh / 2, 0),
    new THREE.BoxGeometry(fw, wh, 0.08).translate(-ww / 2, 0, 0), new THREE.BoxGeometry(fw, wh, 0.08).translate(ww / 2, 0, 0),
    new THREE.BoxGeometry(0.04, wh, 0.05).translate(0, 0, 0)]);
  instanced(ctx, fgeo, trim, frames, root);
  if (sills.length) instanced(ctx, new THREE.BoxGeometry(ww + 0.25, 0.07, 0.2), ledge, sills, root);
  if (acs.length) {
    const acMat = pmat(ctx, '#8c8f92', { roughness: 0.5, metalness: 0.3 });
    instanced(ctx, new THREE.BoxGeometry(0.8, 0.55, 0.32), acMat, acs, root);
    instanced(ctx, new THREE.CylinderGeometry(0.2, 0.2, 0.02, 20).rotateX(Math.PI / 2), pmat(ctx, '#2c2e30', { roughness: 0.6 }),
      acs.map((a) => [a[0] + 0.12, a[1], a[2] + 0.165]), root, false);
  }
  // ban công: bản sàn + lan can thanh đứng
  const slabs = [], rails = [];
  const bd = o.balcony_d ?? 1.15, bwid = o.balcony_w ?? 2.6;
  for (let k = 2; k <= floors; k++) for (const b of balcB) {
    slabs.push([bayX(b), floorY(k) - 0.06, z0 + bd / 2]);
    rails.push([bayX(b), floorY(k), z0 + bd]);
  }
  if (slabs.length) {
    instanced(ctx, new THREE.BoxGeometry(bwid, 0.14, bd), ledge, slabs, root);
    const n = 15, parts = [new THREE.BoxGeometry(bwid, 0.05, 0.05).translate(0, 1.05, 0)];
    for (let i = 0; i <= n; i++) parts.push(new THREE.BoxGeometry(0.022, 1.0, 0.022).translate(-bwid / 2 + i * bwid / n, 0.52, 0));
    for (const s of [-1, 1]) {
      parts.push(new THREE.BoxGeometry(0.05, 0.05, bd).translate(s * bwid / 2, 1.05, -bd / 2));
      for (let i = 1; i < 6; i++) parts.push(new THREE.BoxGeometry(0.022, 1.0, 0.022).translate(s * bwid / 2, 0.52, -i * bd / 6));
    }
    instanced(ctx, mergeGeometries(parts), pmat(ctx, '#1c1d1f', { roughness: 0.35, metalness: 0.75 }), rails, root);
  }
  // tầng trệt: cửa hàng kính sáng + mái hiên vải
  const shops = [], shutters = [];
  if (o.storefront !== false) {
    for (let b = 0; b < bays; b++) {
      if (o.clinic && o.clinic.bay === b) continue;
      const id = b * 13 + seed * 7;
      if (hsh(id, 9) < (o.shop_open ?? 0.25)) shops.push({ t: [bayX(b), 1.75, z0 + 0.012], d: [hsh(id, 2) * 100, 1, 0.1 + hsh(id, 3) * 0.3, 0.6] });
      else shutters.push([bayX(b), 1.45, z0 + 0.03]);
    }
    mkWins(shops, bw - 0.6, 2.6);
    if (shutters.length) {                                          // cửa cuốn kim loại gợn ngang (đêm: cửa hàng đã đóng)
      let st = null;
      if (HAS_DOM) {
        const [c, g] = cv(64, 256); g.fillStyle = '#5b5e62'; g.fillRect(0, 0, 64, 256);
        for (let y = 0; y < 256; y += 8) { g.fillStyle = 'rgba(255,255,255,0.10)'; g.fillRect(0, y, 64, 2); g.fillStyle = 'rgba(0,0,0,0.28)'; g.fillRect(0, y + 5, 64, 3); }
        speckle(g, 64, 256, seed + 3, 500, 0.12, 2); st = texOf(ctx, c, 3, 6);
      }
      instanced(ctx, new THREE.PlaneGeometry(bw - 0.5, 2.9), pmat(ctx, st ? '#ffffff' : '#55585c', { roughness: 0.55, metalness: 0.6, ...(st ? { map: st } : {}) }), shutters, root, false);
      instanced(ctx, new THREE.BoxGeometry(bw - 0.3, 0.32, 0.3), pmat(ctx, '#3a3c3f', { roughness: 0.5, metalness: 0.6 }), shutters.map((t) => [t[0], 3.02, z0 + 0.15]), root);
    }
    const awn = pmat(ctx, ['#3a1d1d', '#1d2a22', '#22283a'][seed % 3], { roughness: 0.9, side: THREE.DoubleSide, sheen: 0.4 });
    const ag = new THREE.PlaneGeometry(bw - 0.3, 1.3).rotateX(-Math.PI / 2 + 0.45);
    instanced(ctx, ag, awn, shops.map((s) => [s.t[0], 3.45, z0 + 0.6]), root);
  }
  // phòng khám (tầng trệt): phòng 3D thật sau kính + biển đèn gắn tường
  let clinic = null;
  if (o.clinic) clinic = clinicRoom(ctx, root, { x: bayX(o.clinic.bay), z: z0, w: bw - 0.4, text: o.clinic.text || 'VET' });
  // ống thoát nước dọc mép
  const pipe = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, H, 10), trim);
  pipe.position.set(x0 + 0.25, H / 2, z0 + 0.12); root.add(pipe);
  return { root, W, H, x0, z0, floorY, bayX, clinic, top: H };
}

/** Phòng khám tầng trệt: hộp phòng thật (thấy cả người/vật đặt bên trong), kính trong, đèn trần, bàn khám, biển hộp đèn. */
function clinicRoom(ctx, parent, { x, z, w, text }) {
  const { THREE } = ctx;
  const g = new THREE.Group(); g.position.set(x, 0, z); parent.add(g);
  const D = 3.6, H = 3.2;
  const inner = pmat(ctx, '#8fa3a3', { roughness: 0.85, side: THREE.BackSide });
  const room = new THREE.Mesh(new THREE.BoxGeometry(w, H, D), inner); room.position.set(0, H / 2, -D / 2 - 0.01); room.receiveShadow = true; g.add(room);
  // cắt mặt trước của hộp: thay bằng kính → che mặt trước của BackSide bằng cách đẩy hộp ra sau (mặt trước nằm sau kính)
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(w, D), pmat(ctx, '#8b9495', { roughness: 0.35 }));
  floor.rotation.x = -Math.PI / 2; floor.position.set(0, 0.01, -D / 2); floor.receiveShadow = true; g.add(floor);
  const table = new THREE.Group(); table.position.set(0.2, 0, -1.6); g.add(table);
  // inox xước, ít phản chiếu: kim loại bóng (0.85) soi môi trường ấm của phố đêm thành mặt bàn nâu đỏ và bóng tiếp xúc
  // dưới con mèo đọc thành vũng máu (vòng 26) — giữ bàn khám xám lạnh dưới đèn phòng khám
  const steel = pmat(ctx, '#c4ccd1', { roughness: 0.45, metalness: 0.3, envMapIntensity: 0.45 });
  const top = new THREE.Mesh(new THREE.BoxGeometry(1.4, 0.06, 0.7), steel); top.position.y = 0.88; top.castShadow = true; top.receiveShadow = true; table.add(top);
  for (const sx of [-0.6, 0.6]) for (const sz of [-0.28, 0.28]) {
    const l = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.025, 0.86, 10), steel); l.position.set(sx, 0.43, sz); table.add(l);
  }
  const lamp = new THREE.Mesh(new THREE.CylinderGeometry(0.35, 0.45, 0.12, 24), emis(ctx, '#e8f4ff', 3)); lamp.position.set(0.2, H - 0.1, -1.6); g.add(lamp);
  const pl = new THREE.PointLight('#dbeaff', 6, 0, 2); pl.position.set(0.2, H - 0.4, -1.4); pl.castShadow = true; pl.shadow.mapSize.set(512, 512); g.add(pl);
  const glass = new THREE.Mesh(new THREE.PlaneGeometry(w, 2.7), pmat(ctx, '#ffffff', { roughness: 0.04, transmission: 0.92, thickness: 0.02,
    ior: 1.5, transparent: true, opacity: 0.35, envMapIntensity: 1.4 }));
  glass.position.set(0, 1.4, 0.02); g.add(glass);
  const fr = pmat(ctx, '#202224', { roughness: 0.4, metalness: 0.6 });
  for (const sx of [-w / 2, w / 2]) { const b = new THREE.Mesh(new THREE.BoxGeometry(0.08, 2.8, 0.1), fr); b.position.set(sx, 1.4, 0.04); g.add(b); }
  const tb = new THREE.Mesh(new THREE.BoxGeometry(w, 0.1, 0.1), fr); tb.position.set(0, 2.78, 0.04); g.add(tb);
  // biển hộp đèn gắn tường (thuộc bối cảnh → hợp lệ; KHÔNG phải bảng chữ trôi nổi)
  const sign = new THREE.Group(); sign.position.set(0, 3.55, 0.18); g.add(sign);
  const box = new THREE.Mesh(new THREE.BoxGeometry(1.9, 0.62, 0.22), pmat(ctx, '#15181a', { roughness: 0.5 })); sign.add(box);
  if (ctx.textPlane) {
    const tp = ctx.textPlane({ text, px: 180, color: '#dff6ff', w: 1024, h: 320, weight: '700', font: ctx.labelFont || ctx.job.font_family }, 1.6, 0.5, sign, 0.18, 0, 0.115);
    tp.material.color.setScalar(2.2); tp.material.fog = false;
    delete tp.userData.text;                                         // biển bối cảnh: không thuộc chữ cần đọc của QA
  }
  const cross = new THREE.Group(); cross.position.set(-0.62, 0, 0.115); sign.add(cross);
  const cm = emis(ctx, '#53e0a6', 2.6);
  cross.add(new THREE.Mesh(new THREE.PlaneGeometry(0.34, 0.11), cm)); cross.add(new THREE.Mesh(new THREE.PlaneGeometry(0.11, 0.34), cm));
  if (ctx.glow) ctx.glow('#bff0ff', 2.4, sign, 0, 0, 0.3, 0.35);
  return { g, table: { x: x + 0.2, y: 0.91, z: z - 1.6 }, door: { x, z: z + 0.3 } };
}

// ---------- phố ----------
/** Vỉa hè (z: z0 → z0+sw), lề, mặt đường ướt (→ z0+sw+rd), vỉa hè đối diện. Đèn natri ở `lamps` (toạ độ x). */
export function street(ctx, parent, o = {}) {
  const { THREE } = ctx;
  const seed = o.seed ?? 5, x0 = o.x0 ?? -40, x1 = o.x1 ?? 40, z0 = o.z ?? 0, sw = o.sidewalk ?? 3.2, rd = o.road ?? 7.5, L = x1 - x0;
  const root = new THREE.Group(); parent.add(root);
  const tc = HAS_DOM ? tileCanvas(seed, '#5d5a55') : null;
  const swMat = pmat(ctx, tc ? '#9a9690' : '#3e3c39', { roughness: 0.55, ...(tc ? { map: texOf(ctx, tc, L / 2.4, sw / 2.4) } : {}) });
  const swalk = new THREE.Mesh(new THREE.BoxGeometry(L, 0.15, sw), swMat); swalk.position.set((x0 + x1) / 2, 0.075, z0 + sw / 2); swalk.receiveShadow = true; root.add(swalk);
  const curb = new THREE.Mesh(new THREE.BoxGeometry(L, 0.17, 0.25), pmat(ctx, '#77736d', { roughness: 0.6 })); curb.position.set((x0 + x1) / 2, 0.085, z0 + sw); curb.receiveShadow = true; root.add(curb);
  const ac = HAS_DOM ? asphaltCanvas(seed) : null, pc = HAS_DOM ? puddleCanvas(seed) : null;
  const road = new THREE.Mesh(new THREE.PlaneGeometry(L, rd + 40), pmat(ctx, ac ? '#ffffff' : '#18191c', {
    roughness: 0.42, clearcoat: o.wet === false ? 0 : 0.75, clearcoatRoughness: 0.08,
    ...(ac ? { map: texOf(ctx, ac, L / 6, (rd + 40) / 6) } : {}), ...(pc ? { roughnessMap: texOf(ctx, pc, L / 9, (rd + 40) / 9, false) } : {}) }));
  road.rotation.x = -Math.PI / 2; road.position.set((x0 + x1) / 2, 0, z0 + sw + (rd + 40) / 2); road.receiveShadow = true; root.add(road);
  const dash = []; for (let x = x0; x < x1; x += 6) dash.push([x, 0.005, z0 + sw + rd / 2, -Math.PI / 2, 0, 0]);
  instanced(ctx, new THREE.PlaneGeometry(3, 0.14), pmat(ctx, '#bdb7a8', { roughness: 0.6 }), dash, root, false);
  // đèn đường natri
  const lamps = [];
  const lampCol = o.lamp_color || '#ffad5e';
  const pole = pmat(ctx, '#1b1c1e', { roughness: 0.45, metalness: 0.7 });
  const glowT = HAS_DOM ? texOf(ctx, radialCanvas('255,190,120'), 1, 1) : null;
  (o.lamps || [-14, 0, 14]).forEach((lx, i) => {
    const lz = z0 + sw - 0.45, hgt = 6.2;
    const pm = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.1, hgt, 12), pole); pm.position.set(lx, hgt / 2, lz); pm.castShadow = true; root.add(pm);
    const arm = new THREE.Mesh(new THREE.BoxGeometry(0.08, 0.08, 1.5), pole); arm.position.set(lx, hgt - 0.05, lz + 0.7); root.add(arm);
    const head = new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.14, 0.7), pole); head.position.set(lx, hgt - 0.12, lz + 1.35); root.add(head);
    const lens = new THREE.Mesh(new THREE.PlaneGeometry(0.34, 0.6), emis(ctx, lampCol, 4.5)); lens.rotation.x = Math.PI / 2; lens.position.set(lx, hgt - 0.2, lz + 1.35); root.add(lens);
    const sp = new THREE.SpotLight(lampCol, o.lamp_intensity ?? 110, 0, 0.95, 0.65, 2);
    sp.position.set(lx, hgt - 0.25, lz + 1.35); sp.target.position.set(lx, 0, lz + 1.6); root.add(sp); root.add(sp.target);
    sp.castShadow = i < (o.lamp_shadows ?? 2); sp.shadow.mapSize.set(1024, 1024); sp.shadow.bias = -0.0004; sp.shadow.radius = 4;
    if (ctx.glow) ctx.glow(lampCol, 1.6, root, lx, hgt - 0.28, lz + 1.35, 0.85);
    volumetricSpotlight(ctx, { parent: root, x: lx, y: 0, z: lz + 1.5, rTop: 0.16, rBot: 2.3, h: hgt - 0.3, color: lampCol, opacity: o.cone ?? 0.05, pool: true });
    if (glowT) {                                               // vệt phản chiếu trên mặt đường ướt (kéo dài về phía máy)
      const rm = new THREE.Mesh(new THREE.PlaneGeometry(1.1, 6.5), new THREE.MeshBasicMaterial({ map: glowT, color: new THREE.Color(lampCol).multiplyScalar(0.9),
        transparent: true, opacity: 0.55, depthWrite: false, blending: THREE.AdditiveBlending, fog: false }));
      rm.rotation.x = -Math.PI / 2; rm.position.set(lx, 0.012, lz + 4.6); rm.userData.ndSkip = true; root.add(rm);
    }
    lamps.push({ x: lx, y: hgt, z: lz + 1.35 });
  });
  // cây trên vỉa hè (bóng tối, ánh đèn hắt)
  const leaf = pmat(ctx, '#1a2619', { roughness: 0.95 }), bark = pmat(ctx, '#20170f', { roughness: 0.95 });
  (o.trees || []).forEach((tx, i) => {
    const t = new THREE.Group(); t.position.set(tx, 0, z0 + sw - 1.1); root.add(t);
    const tr = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.14, 3.2, 8), bark); tr.position.y = 1.6; tr.castShadow = true; t.add(tr);
    for (let k = 0; k < 7; k++) {
      const r = 0.7 + hsh(i * 9 + k, seed) * 0.6;
      const m = new THREE.Mesh(new THREE.IcosahedronGeometry(r, 1), leaf);
      m.position.set((hsh(k, i + 1) - 0.5) * 1.6, 3.4 + hsh(k, i + 2) * 1.4, (hsh(k, i + 3) - 0.5) * 1.4); m.castShadow = true; t.add(m);
    }
  });
  return { root, lamps, top: z0 + sw };
}

/** Thành phố xa: khối nhà có cửa sổ sáng (emissive) mờ trong sương + trăng. */
export function skyline(ctx, parent, o = {}) {
  const { THREE } = ctx;
  const seed = o.seed ?? 8, z = o.z ?? -90, x0 = o.x0 ?? -120, x1 = o.x1 ?? 120;
  const root = new THREE.Group(); parent.add(root);
  let winTex = null;
  if (HAS_DOM) {
    const [c, g] = cv(256, 512); g.fillStyle = '#000'; g.fillRect(0, 0, 256, 512);
    for (let r = 0; r < 64; r++) for (let k = 0; k < 16; k++) if (hsh(r * 17 + k, seed) < 0.22) {
      const a = 0.4 + hsh(r * 3 + k, seed + 1) * 0.6; g.fillStyle = `rgba(255,${170 + Math.round(hsh(r + k, seed + 2) * 60)},110,${a})`; g.fillRect(k * 16 + 4, r * 8 + 2, 7, 4);
    }
    winTex = texOf(ctx, c, 1, 1);
  }
  let x = x0, i = 0;
  while (x < x1 && i < 80) {
    const w = 8 + hsh(i, seed) * 14, h = 20 + hsh(i, seed + 3) * 70, d = 10 + hsh(i, seed + 5) * 10;
    const mat = new THREE.MeshStandardMaterial({ color: '#07080b', roughness: 0.9, ...(winTex ? { emissive: '#ffffff', emissiveMap: winTex, emissiveIntensity: 0.9 } : {}) });
    if (winTex) { mat.emissiveMap = winTex.clone(); mat.emissiveMap.repeat.set(w / 16, h / 32); mat.emissiveMap.offset.set(hsh(i, seed + 7), hsh(i, seed + 8)); mat.emissiveMap.needsUpdate = true; }
    const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat); b.position.set(x + w / 2, h / 2, z - hsh(i, seed + 9) * 40); root.add(b);
    x += w + hsh(i, seed + 11) * 3; i++;
  }
  if (o.moon !== false && ctx.glow) {
    const mp = o.moon || [-30, 70, z - 60];
    const disc = new THREE.Mesh(new THREE.CircleGeometry(3.2, 32), emis(ctx, '#e9eefc', 1.6)); disc.position.set(...mp); disc.userData.billboard = true; root.add(disc);
    ctx.glow('#9fb4ff', 30, root, mp[0], mp[1], mp[2] + 1, 0.4);
  }
  return { root };
}

// ---------- mưa + mây ----------
/** Trường mưa: các vệt thẳng (LineSegments) rơi theo frame trong hộp `box` [[x0,y0,z0],[x1,y1,z1]]. update(f). */
export function rainField(ctx, parent, o = {}) {
  const { THREE } = ctx;
  const [[ax, ay, az], [bx, by, bz]] = o.box || [[-10, 0, -2], [10, 20, 14]];
  const n = o.n ?? 2500, len = o.len ?? 0.55, v = o.speed ?? 9, fps = ctx.fps || 30;
  const pos = new Float32Array(n * 6), base = [];
  for (let i = 0; i < n; i++) base.push([ax + hsh(i, 1) * (bx - ax), hsh(i, 2), az + hsh(i, 3) * (bz - az), 0.8 + hsh(i, 4) * 0.4]);
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const m = new THREE.LineBasicMaterial({ color: new THREE.Color(o.color || '#c9d8ff').multiplyScalar(o.bright ?? 1.1), transparent: true, opacity: o.opacity ?? 0.38, depthWrite: false });
  const ls = new THREE.LineSegments(geo, m); ls.frustumCulled = false; ls.userData.ndSkip = true; parent.add(ls);
  const H = by - ay;
  const update = (f) => {
    const t = f / fps;
    for (let i = 0; i < n; i++) {
      const [x, ph, z, k] = base[i];
      const y = ay + ((((ph * H) - t * v * k) % H) + H) % H;
      pos.set([x, y, z, x - 0.02, y - len * k, z], i * 6);
    }
    geo.attributes.position.needsUpdate = true;
  };
  update(0);
  return { ls, update };
}
/** Tầng mây: các mặt phẳng ngang nhiễu fbm (alpha), mặt dưới hắt ánh cam của thành phố. */
export function cloudDeck(ctx, parent, o = {}) {
  const { THREE } = ctx;
  if (!HAS_DOM) return { root: new THREE.Group() };
  const root = new THREE.Group(); parent.add(root);
  const y0 = o.y ?? 140, layers = o.layers ?? 8, span = o.span ?? 400, seed = o.seed ?? 4;
  for (let l = 0; l < layers; l++) {
    const [c, g] = cv(512, 512); const img = g.createImageData(512, 512);
    const noise = (x, y, s) => { const xi = Math.floor(x), yi = Math.floor(y), xf = x - xi, yf = y - yi;
      const a = hsh(xi * 57 + yi * 131, s), b = hsh((xi + 1) * 57 + yi * 131, s), cc = hsh(xi * 57 + (yi + 1) * 131, s), d = hsh((xi + 1) * 57 + (yi + 1) * 131, s);
      const u = xf * xf * (3 - 2 * xf), v = yf * yf * (3 - 2 * yf); return lerp(lerp(a, b, u), lerp(cc, d, u), v); };
    for (let y = 0; y < 512; y++) for (let x = 0; x < 512; x++) {
      let a = 0, amp = 0.5, fq = 4 / 512;
      for (let k = 0; k < 5; k++) { a += amp * noise(x * fq, y * fq, seed + l * 7 + k); amp *= 0.5; fq *= 2; }
      const al = sstep(0.38, 0.78, a) * 0.85; const i = (y * 512 + x) * 4;
      img.data[i] = 255; img.data[i + 1] = 255; img.data[i + 2] = 255; img.data[i + 3] = Math.round(al * 255);
    }
    g.putImageData(img, 0, 0);
    const t = texOf(ctx, c, 2, 2);
    const under = new THREE.Color(o.under || '#ff9a5a').multiplyScalar(0.035 + 0.012 * (layers - l));
    const m = new THREE.MeshBasicMaterial({ map: t, color: under.add(new THREE.Color('#151a26')), transparent: true, opacity: 0.55, depthWrite: false, side: THREE.DoubleSide, fog: true });
    const p = new THREE.Mesh(new THREE.PlaneGeometry(span, span), m); p.rotation.x = -Math.PI / 2; p.rotation.z = l * 0.7;
    p.position.set((l % 3 - 1) * 13, y0 + l * (o.gap ?? 4), -20 + (l % 2) * 9); p.userData.ndSkip = true; root.add(p);
  }
  return { root };
}

// ---------- bộ bối cảnh cho stage ----------
/** set "apartment_night": chung cư + hàng xóm + phố + thành phố xa. Trả {root, base, info} cho stage.js. */
export function apartmentNight(ctx, o = {}) {
  const { THREE } = ctx;
  const root = new THREE.Group(); ctx.world.add(root);
  const floors = o.floors ?? 10, bays = o.bays ?? 5, bw = o.bay_w ?? 3.4;
  const main = facade(ctx, root, { x: 0, z: 0, floors, bays, bay_w: bw, seed: o.seed ?? 3, lit: o.lit ?? 0.45, balcony_bays: o.balcony_bays ?? [1, 3], fog: o.fog });
  const W = main.W;
  facade(ctx, root, { x: -W / 2 - 9, z: -0.4, floors: floors - 2, bays: 5, bay_w: 3.6, seed: (o.seed ?? 3) + 4, lit: 0.35, balcony_bays: [], fog: o.fog });
  const right = facade(ctx, root, { x: W / 2 + 8.5, z: -0.2, floors: Math.max(4, floors - 4), bays: 5, bay_w: 3.4, seed: (o.seed ?? 3) + 9, lit: 0.4,
    balcony_bays: [2], fog: o.fog, clinic: o.clinic ? (typeof o.clinic === 'object' ? o.clinic : { bay: o.clinic_bay ?? 1, text: o.clinic_text || 'VET' }) : null });
  const st = street(ctx, root, { x0: -60, x1: 60, z: 0, lamps: o.lamps || [-15, -2, 11, 24, 37], trees: o.trees || [-9, 6, 30], seed: o.seed ?? 5 });
  skyline(ctx, root, { z: -70, seed: 8 });
  // dãy nhà đối diện (sau lưng máy khi quay ngược) — thấp hơn, tối hơn
  // vòng 26: `opposite: false` bỏ dãy đối diện — cho góc lùi xa nhìn trọn mặt tiền (dãy này luôn sau lưng máy, chỉ che)
  if (o.opposite !== false) {
    const opp = facade(ctx, root, { x: 0, z: 14.5, floors: 6, bays: 12, bay_w: 3.5, seed: 21, lit: 0.3, balcony_bays: [], fog: o.fog, storefront: true });
    opp.root.rotation.y = Math.PI; opp.root.position.set(0, 0, 14.5 * 2 + 0.0);
  }
  const rain = o.rain ? rainField(ctx, root, { box: o.rain.box || [[-12, 0, -1], [12, 32, 12]], n: o.rain.n ?? 2600, speed: 9, len: 0.5, opacity: o.rain.opacity ?? 0.32 }) : null;
  const info = { floorY: main.floorY, bayX: main.bayX, height: main.H, W, clinic: right.clinic };
  return { root, base: 0, info, tick: (f) => { if (rain) rain.update(f); }, frame: { elev: 6, margin: 1.1 } };
}
/** set "rain_street": phố mưa ban đêm (một mặt tiền thấp) + tầng mây ở độ cao `cloud_y` + mưa. */
export function rainStreet(ctx, o = {}) {
  const { THREE } = ctx;
  const root = new THREE.Group(); ctx.world.add(root);
  facade(ctx, root, { x: 0, z: 0, floors: o.floors ?? 6, bays: 8, bay_w: 3.4, seed: o.seed ?? 12, lit: 0.42, balcony_bays: [2, 5], fog: o.fog });
  street(ctx, root, { x0: -60, x1: 60, z: 0, lamps: o.lamps || [-10, 4, 18], trees: [-4, 12], seed: o.seed ?? 6 });
  skyline(ctx, root, { z: -60, seed: 4, moon: false });
  const clouds = cloudDeck(ctx, root, { y: o.cloud_y ?? 160, layers: o.cloud_layers ?? 5, gap: o.cloud_gap ?? 4, span: 600 });
  const rain = rainField(ctx, root, { box: o.rain_box || [[-9, 0, -1], [9, o.rain_top ?? 40, 12]], n: o.rain_n ?? 3200, speed: o.rain_speed ?? 9, len: 0.6, opacity: 0.36 });
  const rainHigh = o.high_rain === false ? null : rainField(ctx, root, { box: [[-14, 40, -6], [14, o.cloud_y ?? 160, 16]], n: 2600, speed: 9, len: 1.2, opacity: 0.26 });
  // luồng gió bốc lên trong mây dông (mưa đá): vệt sáng đi LÊN (speed âm), đuôi ở dưới — set_opts.updraft {box, n, speed, len, opacity}
  const U = o.updraft;
  const up = U ? rainField(ctx, root, { box: U.box || [[-6, o.cloud_y ?? 160, -4], [6, (o.cloud_y ?? 160) + 300, 10]], n: U.n ?? 4000,
    speed: -(U.speed ?? 14), len: U.len ?? 2.2, opacity: U.opacity ?? 0.3, color: U.color || '#b9c9ff' }) : null;
  return { root, base: 0, info: { cloudY: o.cloud_y ?? 160 }, tick: (f) => { rain.update(f); if (rainHigh) rainHigh.update(f); if (up) up.update(f); }, frame: { elev: 6 }, clouds };
}
