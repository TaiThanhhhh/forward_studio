// Sa bàn "nhảy trong thang máy đang rơi" (tuần 12/01/2027): cabin kính trong giếng trời, các tầng nhà lướt qua đúng quãng đường rơi thật.
//   {type:'elevator_car', tracks:{ride (m, đi xuống bình thường), fall (giây kể từ lúc đứt cáp), brake (giây kể từ lúc má phanh cắn ray), lift (m, chân hở sàn), loose 0..1 (người lơ lửng),
//     hold 0..1 (nắm tay vịn), crouch 0..1 (nhún), look 0..1 (ngửa mặt nhìn cáp)}}     Neo: 'car'|'man'|'head'|'feet'|'shoe'|'cable'
// Quãng rơi = ½·g·t²; phanh hãm đều 1,6 g. Trong rơi tự do người và sàn cùng rơi, nên khoảng hở chỉ đổi đều (vận tốc tương đối không đổi).
import { SOLE, actor, blendFrom, clamp01, handTo, legTo, mix, snap, soft } from './actor_kit.js';
import { TAU, fallen, hsh, kit, tracksOf } from './diorama.js';

const G = 9.81, BRAKE = 1.6 * G, FLOOR = 3.6, wrap = (x, a, L) => a + (((x - a) % L) + L) % L;
/** Quãng cabin đã đi xuống (m) và tốc độ (m/s). */
export function carDrop(ride, fall, brake) {
  const v0 = G * Math.max(0, fall), tb = Math.min(Math.max(0, brake), v0 / BRAKE);
  return { y: ride + fallen(fall, G) + v0 * tb - 0.5 * BRAKE * tb * tb, v: v0 - BRAKE * tb };
}

export function elevatorCar(ctx, p) {
  const K = kit(ctx), { THREE } = K, T = tracksOf(p, { ride: 0, fall: 0, brake: 0, lift: 0, loose: 0, hold: 0, crouch: 0, look: 0 }), fps = ctx.fps || 30, W = 0.8, D = 0.72, H = 2.3;
  const steel = K.std('#a7adb8', { roughness: 0.28, metalness: 0.8, envMapIntensity: 1.2 }), dark = K.std('#2b2f38', { roughness: 0.5, metalness: 0.4 }), brass = K.std('#b98a45', { roughness: 0.32, metalness: 0.7, envMapIntensity: 1.1 }), wood = K.std('#7a5638', { roughness: 0.5 }), glass = new THREE.MeshStandardMaterial({ color: ctx.C('#cfe0f5'), roughness: 0.08, transparent: true, opacity: 0.13, depthWrite: false, envMapIntensity: 1.6 }), lampM = new THREE.MeshBasicMaterial({ color: ctx.C('#fff0cf'), fog: false }), car = K.group();
  // cabin: sàn đá, vách sau gỗ và cửa thép, hai vách kính, trần có đèn, tay vịn đồng, bảng nút
  K.put(K.box(2 * W, 0.12, 2 * D, 0.02), dark, car, 0, -0.065, 0); K.put(K.box(2 * W - 0.08, 0.02, 2 * D - 0.08, 0.004), K.std('#8f887c', { roughness: 0.35, envMapIntensity: 0.9 }), car, 0, 0.0, 0); K.put(K.box(2 * W, 0.16, 2 * D, 0.03), dark, car, 0, H + 0.08, 0);
  for (const x of [-0.42, 0, 0.42]) K.put(K.box(0.26, 0.02, 0.9, 0.006), lampM, car, x, H - 0.004, 0, false);
  for (const s of [-1, 1]) { K.put(K.box(0.3, H, 0.04, 0.008), wood, car, s * (W - 0.17), H / 2, -D + 0.02); K.put(K.box(0.47, H - 0.18, 0.03, 0.006), steel, car, s * 0.238, H / 2 - 0.09, -D + 0.015); for (const z of [-D + 0.03, D - 0.03]) K.put(K.box(0.05, H, 0.05, 0.01), steel, car, s * (W - 0.025), H / 2, z); K.put(K.box(0.012, H, 2 * D - 0.1, 0.003), glass, car, s * (W - 0.02), H / 2, 0, false); K.rod([s * 0.68, 0.94, -D + 0.08], [s * 0.68, 0.94, D - 0.1], 0.018, brass, car); for (const z of [-0.5, 0, 0.5]) K.rod([s * 0.68, 0.94, z], [s * (W - 0.02), 0.9, z], 0.01, brass, car); }
  K.put(K.box(0.97, 0.21, 0.016, 0.004), steel, car, 0, H - 0.1, -D + 0.008);                  // bịt khe trên cửa: tầng vụt qua khe hẹp làm hình nháy
  K.put(K.box(0.95, 0.09, 0.05, 0.01), steel, car, 0, H - 0.1, -D + 0.03); K.put(K.box(0.16, 0.62, 0.03, 0.01), steel, car, 0.62, 1.22, -D + 0.05); for (let i = 0; i < 10; i++) K.put(new THREE.CylinderGeometry(0.02, 0.02, 0.012, 20), i === 7 ? K.std('#f2a33a', { emissive: ctx.C('#f2a33a'), emissiveIntensity: 0.9 }) : brass, car, 0.585 + (i % 2) * 0.07, 1.42 - Math.floor(i / 2) * 0.09, -D + 0.07).rotation.x = Math.PI / 2;
  // dầm đỡ cáp trên nóc, bốn sợi cáp: đầu cáp đứt ở lại phía trên khi cabin rơi
  K.put(K.box(1.5, 0.14, 0.16, 0.02), steel, car, 0, H + 0.28, 0); K.put(new THREE.CylinderGeometry(0.17, 0.17, 0.12, 40), dark, car, 0, H + 0.44, 0).rotation.x = Math.PI / 2; const cables = [-0.12, -0.04, 0.04, 0.12].map((x, i) => { const c = K.group(car, x, H + 0.5, 0), m = K.std('#8f949e', { roughness: 0.45, metalness: 0.7 }); K.put(new THREE.CylinderGeometry(0.012, 0.012, 30, 10), m, c, 0, 15, 0); for (let k = 0; k < 5; k++) { const a = k / 5 * TAU + i; K.rod([0, 0.02, 0], [Math.cos(a) * 0.035, -0.07 - 0.03 * hsh(k, i), Math.sin(a) * 0.035], 0.004, m, c); } K.put(new THREE.CylinderGeometry(0.02, 0.02, 0.1, 12), dark, car, x, H + 0.4, 0); return c; }); cables.forEach((c) => c.traverse((o) => { o.userData.noFrame = true; }));
  // hai ray dẫn đứng yên theo toà nhà (nhìn như đứng yên vì trơn suốt chiều cao), má phanh kẹp ở đáy cabin
  for (const s of [-1, 1]) { const r = K.put(K.box(0.05, 60, 0.09, 0.006), steel, K.g, s * (W + 0.17), 0, 0), b = K.put(K.box(0.02, 60, 0.2, 0.004), dark, K.g, s * (W + 0.215), 0, 0); r.userData.noFrame = b.userData.noFrame = true; }
  const hotM = new THREE.MeshStandardMaterial({ color: ctx.C('#c9822e'), emissive: ctx.C('#ff7a1e'), emissiveIntensity: 0, roughness: 0.4, metalness: 0.4 }), shoes = []; for (const s of [-1, 1]) { K.put(K.box(0.12, 0.34, 0.3, 0.015), dark, car, s * (W + 0.05), 0.02, 0); for (const z of [-1, 1]) shoes.push({ s, z, m: K.put(K.box(0.075, 0.24, 0.05, 0.01), hotM, car, s * (W + 0.17), 0.02, 0) }); }
  const sparks = K.swarm(new THREE.CylinderGeometry(1, 1, 1, 5), new THREE.MeshBasicMaterial({ color: ctx.C('#ffc46a'), fog: false }), 140);
  // các tầng nhà: sàn, lan can, cửa hàng sáng đèn, người đứng ở lan can
  const N = 6, slabM = K.std('#8d94a4', { roughness: 0.7 }), under = new THREE.MeshBasicMaterial({ color: ctx.C('#ffe2b0'), fog: true }), wallM = K.std('#6a7288', { roughness: 0.8 }), rail = K.std('#c9ced8', { roughness: 0.3, metalness: 0.6 }), shopM = ['#d99b52', '#c9b08a', '#7f93c4', '#b8705a'].map((c) => new THREE.MeshBasicMaterial({ color: ctx.C(c), fog: true })), leaf = K.std('#5c7a50', { roughness: 0.9 }), pot = K.std('#8a5f48');
  const decks = Array.from({ length: N }, (_, k) => {
    const g = K.group(K.g), q = (geo, m, x, y, z) => K.put(geo, m, g, x, y, z, false); q(K.box(16, 0.34, 2.6, 0.02), slabM, 0, -0.2, -4.7); q(K.box(2.3, 0.2, 2.6, 0.02), slabM, 0, -0.12, -2.1); q(new THREE.BoxGeometry(15.6, 0.03, 0.16), under, 0, -0.39, -3.6); q(K.box(16, FLOOR - 0.34, 0.2, 0.01), wallM, 0, FLOOR / 2 - 0.1, -6.0);
    for (let i = 0; i < 5; i++) { const x = -6 + i * 3; q(new THREE.BoxGeometry(2.2, 2.3, 0.06), shopM[(i + k) % 4], x, 1.2, -5.86); q(K.box(2.4, 0.12, 0.14, 0.01), dark, x, 2.42, -5.82); for (const s of [-1.12, 0, 1.12]) q(K.box(0.07, 2.4, 0.1, 0.01), dark, x + s, 1.2, -5.83); }
    for (const s of [-1, 1]) { q(new THREE.CylinderGeometry(0.03, 0.03, 6.7, 12), rail, s * 4.6, 1.0, -3.45).rotation.z = Math.PI / 2; const gl = q(new THREE.BoxGeometry(6.7, 0.86, 0.02), glass, s * 4.6, 0.48, -3.45); gl.renderOrder = 2; for (let i = 0; i < 5; i++) q(new THREE.CylinderGeometry(0.02, 0.02, 1, 8), rail, s * (1.3 + i * 1.65), 0.5, -3.45); q(new THREE.CylinderGeometry(0.2, 0.15, 0.4, 18), pot, s * 1.7, 0.18, -3.9); for (let i = 0; i < 7; i++) q(new THREE.SphereGeometry(0.17, 10, 8), leaf, s * 1.7 + 0.16 * Math.cos(i * 2.4), 0.55 + 0.09 * i, -3.9 + 0.14 * Math.sin(i * 2.4)); }
    for (let i = 0; i < 2; i++) { const h = K.group(g, (i ? 1 : -1) * (2.5 + 1.4 * hsh(k, i)), -0.03, -3.8), a = actor(ctx, h, { shirt: ['#a85f2b', '#4c6a86', '#5b7058', '#8a4256', '#7a6a45'][(k * 2 + i) % 5] }); a.man.update(0); for (const A of [a.J.armL, a.J.armR]) { A.sh.rotation.set(-0.62, 0, A.side * 0.2); A.el.rotation.x = -0.75; } a.J.torso.rotation.x = 0.14; a.J.head.rotation.set(0.12, -h.position.x * 0.12, 0); }
    g.traverse((o) => { o.userData.noFrame = true; }); return g;
  });
  const h = K.group(car, 0.12, 0.012, -0.06), { man, J } = actor(ctx, h, { lead: true }); h.rotation.y = p.yaw ?? 0.32;
  const at = (f) => carDrop(T.ride(f), T.fall(f), T.brake(f));
  const update = (f) => {
    const s = at(f), lo = soft(T.loose(f)), cr = soft(T.crouch(f)), ho = soft(T.hold(f)), up = T.lift(f), t = f / fps, held = T.brake(f), fallT = T.fall(f);
    decks.forEach((g, k) => { g.position.y = wrap(k * FLOOR + s.y, -2 * FLOOR, N * FLOOR); }); cables.forEach((c, i) => { c.position.y = H + 0.5 + (fallT > 0 ? fallen(fallT, G) + 0.04 * i : 0); });
    man.update(0); J.root.position.set(0, mix(0.86, 0.66, cr), mix(-0.01, -0.09, cr)); J.torso.rotation.set(mix(0.02, 0.5, cr), 0, 0); J.head.rotation.set(mix(0, -0.42, cr) - 0.55 * soft(T.look(f)), 0, 0); legTo(J, J.legL, SOLE, 0.04, { roll: -0.1 }); legTo(J, J.legR, SOLE, -0.04, { roll: 0.1 });
    for (const A of [J.armL, J.armR]) { A.sh.rotation.set(mix(0.03, 0.75, cr), 0, A.side * mix(0.1, 0.3, cr)); A.el.rotation.x = mix(-0.18, -0.5, cr); }
    if (lo > 0) { const was = snap(J); J.root.position.set(0, 0.9, 0); J.root.rotation.set(0, 0, 0); J.torso.rotation.set(0.12, 0.06, 0); J.head.rotation.set(-0.06, 0.1, 0); [[J.legL, -0.5, 0.85, -0.16], [J.legR, -0.12, 0.62, 0.12]].forEach(([L, a, k, z]) => { L.hip.rotation.set(a, 0, z); L.knee.rotation.set(k, 0, 0); L.foot.rotation.set(0.45, 0, 0); }); [[J.armL, -0.5, -0.55, -0.95], [J.armR, -0.3, -0.7, 1.2]].forEach(([A, x, e, z]) => { A.sh.rotation.set(x, 0, z); A.el.rotation.x = e; }); blendFrom(J, was, lo); }
    h.position.y = 0.012 + up; if (ho > 0) { const was = snap(J); handTo(ctx, J, J.armR, [0.68, 0.965, 0.1], car, [0.6, -0.6, -0.6]); handTo(ctx, J, J.armL, [-0.42, 0.98 + up, 0.2], car, [-1, -0.5, -0.4]); blendFrom(J, was, ho); }
    const bite = held > 0 ? 1 : 0, slide = clamp01(s.v / 3); hotM.emissiveIntensity = 0.1 + 2.2 * bite * (slide > 0 ? 1 : Math.exp(-2.2 * Math.max(0, held - G * fallT / BRAKE))); shoes.forEach(({ s: q, z, m }) => { m.position.set(q * (W + 0.17), 0.02, z * mix(0.105, 0.072, clamp01(held * 12))); });
    for (let i = 0; i < 140; i++) { const q = i % 2 ? 1 : -1, u = (t * 2.6 + hsh(i, 1)) % 1, a = u * 0.38, vy = 1.4 + 2.6 * hsh(i, 2), vx = (hsh(i, 3) - 0.62) * 2.2, vz = (hsh(i, 4) - 0.4) * 2.6; sparks.set(i, [q * (W + 0.17 - vx * a * 0.4), 0.1 + vy * a - 4.9 * a * a, 0.08 + vz * a], [vz * 0.2, 0, -q * vx * 0.2], bite && slide > 0 ? [0.004 * (1 - u), 0.05 + 0.03 * vy * (1 - u), 0.004 * (1 - u)] : 1e-5); } sparks.done();                       // tia lửa văng ngược lên vì cabin đang lao xuống
  };
  update(0);
  const A = { car: [0, 1.2, 0], shoe: [W + 0.15, 0.08, 0.1], cable: [0, H + 0.6, 0] };
  const own = new Set(); h.traverse((o) => own.add(o)); K.g.traverse((o) => { if (o.isMesh && !own.has(o)) o.userData.noFrame = true; });      // khung hình canh theo người, không theo cabin
  return { g: K.g, noBlob: true, tick: update, anchorAt: (k, f) => ({ at: A[k] || [0.12, ({ head: 1.62, feet: 0.05 }[k] ?? 0.95) + T.lift(f ?? 0), -0.02], forward: [0, 0, 1] }) };
}
