// Sa bàn "chạy hay đi bộ dưới mưa" (tuần 12/01/2027).
//   {type:'rain_lane', run (true = chạy, false = đi), rig (true = đường thử có giàn phun), from, to (m), cut (m, chỗ đứng lúc mưa bị "dừng hình"), suit (màu đồ nỉ), ph,
//     tracks:{x (m), go, rain (giây mưa đã rơi: dốc 1 = thật, 0 = dừng hình), wet 0..1, wind (m/s, gió thổi cùng chiều chạy: giọt rơi xiên), top 0..1 (tô giọt rơi trên đầu), front 0..1 (tô giọt trước mặt)}}   Neo: 'man'|'head'|'front'|'top'|'feet'
// Hai nguồn ướt: giọt rơi xuống đầu và vai (nhiều hay ít tuỳ số giây), và giọt treo sẵn trước mặt mà thân quét qua (nhiều hay ít chỉ tuỳ quãng đường).
import { actor, clamp01, mix } from './actor_kit.js';
import { TAU, dress, hsh, kit, tracksOf } from './diorama.js';
import { JOG, WALK, applyGait, gait } from './motion_laws.js';

const TOP = 2.9, V = 8, BODY = { x: 0.15, z: 0.25, y: 1.72 }, wrap = (x, L) => ((x % L) + L) % L;
/** Giọt i có bị thân quét mất không khi mưa đứng yên: mọi giọt trong thể tích thân đi qua từ `cut` tới `x`, đi nhanh hay chậm đều thế. */
export const swept = (dx, y, z, x, cut) => dx > cut - BODY.x && dx < x + BODY.x && y < BODY.y && Math.abs(z) < BODY.z;
export const drop = (i, from, to, rain, w = 0.42) => [mix(from, to, hsh(i, 1)), wrap(hsh(i, 2) * TOP - V * rain, TOP), (hsh(i, 3) * 2 - 1) * w];

export function rainLane(ctx, p) {
  const K = kit(ctx), { THREE } = K, T = tracksOf(p, { x: 0, go: 1, rain: 0, wet: 0, top: 0, front: 0, wind: 0 }), fps = ctx.fps || 30, from = p.from ?? -3, to = p.to ?? 3, cut = p.cut ?? from, ph = p.ph ?? 0, h = K.group(), { man, J } = actor(ctx, h, { shirt: p.shirt }), law = p.run ? JOG : WALK; h.rotation.y = Math.PI / 2;
  if (p.suit) { dress(ctx, man, 'jump', { color: p.suit, trim: p.suit, gear: false }); h.traverse((c) => { if (c.isMesh) c.castShadow = true; }); }
  // vải thấm nước thì sẫm và bóng hơn
  const seen = new Set(), cloth = []; J.torso.children.concat(J.root.children, J.armL.sh.children, J.legL.hip.children).forEach((c) => { const m = c.isMesh && c.visible && c.material; if (m && m.bumpMap && !seen.has(m)) { seen.add(m); cloth.push({ m, c: m.color.clone(), r: m.roughness }); } });
  if (p.rig) {
    const steel = K.std('#8d929b', { roughness: 0.35, metalness: 0.7 }), pipe = K.std('#52618c', { roughness: 0.4, metalness: 0.4 }), wetM = K.std('#3a3f4a', { roughness: 0.16, metalness: 0.1, envMapIntensity: 1.5 }), L = to - from, cx = (from + to) / 2, own = [];
    own.push(K.put(K.box(L + 0.6, 0.02, 1.0, 0.006), wetM, K.g, cx, 0.008, 0)); for (const s of [-1, 1]) own.push(K.put(K.box(L + 0.6, 0.024, 0.045, 0.004), K.std('#d8d4c8'), K.g, cx, 0.012, s * 0.5));
    own.push(K.rod([from - 0.3, TOP + 0.12, 0], [to + 0.3, TOP + 0.12, 0], 0.035, pipe)); for (let i = 0; i <= L / 0.5; i++) { const x = from + i * 0.5; own.push(K.put(new THREE.CylinderGeometry(0.018, 0.045, 0.09, 16), steel, K.g, x, TOP + 0.05, 0)); }
    for (const x of [from - 0.3, to + 0.3]) own.push(K.rod([x, 0, -0.62], [x, TOP + 0.12, -0.62], 0.03, steel), K.rod([x, TOP + 0.12, -0.62], [x, TOP + 0.12, 0], 0.024, steel)); for (const [x, c] of [[from + 0.05, '#7f9a5a'], [to - 0.05, '#c98f2e']]) own.push(K.put(K.box(0.06, 0.026, 0.98, 0.004), K.std(c), K.g, x, 0.013, 0)); own.forEach((o) => { o.userData.noFrame = true; });
  }
  const n = p.n ?? (p.rig ? 520 : 0), basic = (c, o) => new THREE.MeshBasicMaterial({ color: ctx.C(c), transparent: true, opacity: o, depthWrite: false, fog: false }), geo = new THREE.SphereGeometry(1, 10, 8), pale = n ? K.swarm(geo, basic('#cfe0f8', 0.62), n) : null, mark = n ? K.swarm(geo, basic('#ffb63e', 1), n) : null, cool = n ? K.swarm(geo, basic('#6fa8ff', 1), n) : null;
  const nS = 26, splash = K.swarm(geo, basic('#dbe8fb', 0.85), nS), nF = 36, spray = K.swarm(geo, basic('#dbe8fb', 0.75), nF);
  const update = (f) => {
    const x = T.x(f), go = clamp01(T.go(f)), rain = T.rain(f), vr = Math.max(0, (T.rain(f + 0.5) - T.rain(f - 0.5)) * fps), v = Math.max(0.2, (T.x(f + 0.5) - T.x(f - 0.5)) * fps), d = x + ph, still = vr < 0.02, w = clamp01(T.wet(f)), mt = clamp01(T.top(f)), mf = clamp01(T.front(f)), wind = T.wind(f), slant = [0, 0, p.tracks && p.tracks.wind ? Math.atan((wind - v * go) / V) * clamp01(vr) : 0];
    man.update(0); h.position.x = x; applyGait(J, gait(d, law, { go })); if (p.run) J.torso.rotation.x += 0.08 * go; cloth.forEach((q) => { q.m.color.copy(q.c).multiplyScalar(1 - 0.5 * w); q.m.roughness = mix(q.r, 0.42, w); });
    if (n) {
      const long = mix(0.013, 0.085, clamp01(vr)), thin = mix(0.0125, 0.0052, clamp01(vr));
      for (let i = 0; i < n; i++) {
        const [x0, y, z] = drop(i, from, to, rain), dx = wind ? from + wrap(x0 - from + wind * (TOP - y) / V, to - from) : x0, near = Math.abs(z) < BODY.z, over = near && Math.abs(dx - x) < 0.17, gone = still ? swept(dx, y, z, x, cut) && dx < x + 0.13 : over && y < 1.66; let k = 0;
        if (!gone && over && y >= 1.66 && mt > 0.02) k = 2; else if (!gone && near && y < BODY.y && dx > x + 0.13 && dx < to - 0.1 && mf > 0.02) k = 1;
        const at = [dx, y, z]; let s = gone ? 1e-5 : 1; if (gone && still && y > 0.92 && y < 1.68 && dx > cut) { at[0] = x + (y > 1.45 ? 0.1 : 0.135) + 0.012 * hsh(i, 6); at[2] = z * (y > 1.45 ? 0.32 : 0.55); s = 0.72; k = mf > 0.02 ? 1 : 0; }      // giọt bị quét thì dính lại trước ngực
        const sz = [thin * s, long * s, thin * s], big = sz.map((q) => q * 1.35); pale.set(i, at, slant, k ? 1e-5 : sz); mark.set(i, at, slant, k === 1 ? big : 1e-5); cool.set(i, at, slant, k === 2 ? big : 1e-5);
      } pale.done(); mark.done(); cool.done();
    }
    // giọt vỡ trên đầu và vai; nước bắn dưới gót mỗi lần đặt chân
    for (let i = 0; i < nS; i++) { const per = 0.3, k = Math.floor(rain / per + hsh(i, 1)), u = (rain / per + hsh(i, 1) - k) * per, head = i % 2, a = hsh(i + k * 7, 2) * TAU, s = 0.4 + 0.7 * hsh(i + k * 3, 3), x0 = x + 0.04 + (head ? 0.05 : 0.04) * Math.cos(a), z0 = head ? 0.05 * Math.sin(a) : (i % 4 < 2 ? 1 : -1) * 0.17, y0 = J.root.position.y + (head ? 0.86 : 0.57); splash.set(i, [x0 + Math.cos(a) * s * u, y0 + 1.1 * u - 4.9 * u * u, z0 + Math.sin(a) * s * u], [0, 0, 0], still || (p.rig && (x < from || x > to)) ? 1e-5 : 0.0062 * (1 - u / per)); } splash.done();
    for (let i = 0; i < nF; i++) { const side = Math.floor(i / 12) % 3, half = law.S / 2, k = Math.floor(d / half) - side, u = (d - k * half) / v, a = hsh(i + k * 5, 1) * TAU, s = (p.run ? 1 : 0.45) * (0.5 + 1.1 * hsh(i + k, 2)), up = (p.run ? 1.6 : 0.8) * (0.5 + 0.7 * hsh(i + k, 3)), y = 0.02 + up * u - 4.9 * u * u, foot = ((k % 2) + 2) % 2 ? -0.09 : 0.09; spray.set(i, [k * half - ph + law.zo + law.S * law.duty / 2 + Math.cos(a) * s * u, y, -foot + Math.sin(a) * s * u], [0, 0, 0], go > 0.6 && y > 0.005 && !still ? 0.0095 : 1e-5); } spray.done();
  };
  update(0);
  const H = { man: 0.95, head: 1.62, front: 1.15, top: 1.95, feet: 0.1 };
  return { g: K.g, noBlob: true, tick: update, anchorAt: (k, f) => ({ at: [T.x(f ?? 0) + (k === 'front' ? 0.35 : 0), H[k] ?? 0.95, 0], forward: [1, 0, 0] }) };
}
