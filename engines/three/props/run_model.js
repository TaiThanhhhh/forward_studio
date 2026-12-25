// Sa bàn "người chạy" (tuần 12/01/2027): trên máy chạy bộ hoặc ngoài đường; thân kính để thấy oxy đi từ phổi xuống đùi.
//   {type:'belt_runner', belt (true = máy chạy), ghost (true = thân kính), ph, shirt, tracks:{x (m đã chạy), go 0..1, o2 0..1 (oxy tới cơ), fuel 0..1 (năng lượng để dành trong cơ),
//     air 0..1 (hiện luồng khí), tilt (% dốc của máy), level 0..1 (hiện vạch thăng bằng)}}      Neo: 'man'|'head'|'legs'|'chest'|'front'|'deck'
// Ngoài đường: vạch khí đứng yên theo mặt đất và rẽ ra khi thân đi qua. Trên máy: thân không tiến lên nên khí quanh người đứng yên.
import { actor, clamp01, jointPath, linker, mix, soft } from './actor_kit.js';
import { TAU, hsh, integral, kit, limb, tracksOf } from './diorama.js';
import { JOG, applyGait, gait } from './motion_laws.js';
import { flow } from './sky_model.js';
import { treadmill } from './spin_model.js';

export function beltRunner(ctx, p) {
  const K = kit(ctx), { THREE } = K, T = tracksOf(p, { x: 0, go: 1, o2: 0, fuel: 1, air: 0, tilt: 0, level: 0 }), fps = ctx.fps || 30, belt = !!p.belt, UP = belt ? 0.17 : 0, REAR = -1.0, tip = K.group(K.g, 0, 0, REAR), base = K.group(tip, 0, 0, -REAR), h = K.group(base, 0, UP, 0), { man, J } = actor(ctx, h, { shirt: p.shirt, tone: p.skin }), mill = belt ? treadmill(K, base) : null, ph = p.ph ?? 0;
  let inside = null, shown = true; const link = linker(THREE);
  if (p.ghost) {
    const glass = new THREE.MeshStandardMaterial({ color: ctx.C('#c4cee6'), roughness: 0.25, transparent: true, opacity: 0.16, depthWrite: false, envMapIntensity: 1.2 }); man.update(0); h.traverse((o) => { if (o.isMesh) { o.material = glass; o.castShadow = false; o.renderOrder = 5; } });
    const lungM = K.std('#d98f8a', { roughness: 0.5, emissive: ctx.C('#5a2320') }), heartM = K.std('#b8432f', { roughness: 0.4, emissive: ctx.C('#5a1a10') }), pipe = K.std('#c9523a', { roughness: 0.45, emissive: ctx.C('#4a1810') }), mus = K.std('#ffffff', { roughness: 0.5, emissive: ctx.C('#000000') }), lobe = new THREE.SphereGeometry(0.062, 28, 22), Q = lobe.attributes.position; for (let i = 0; i < Q.count; i++) { const k = 1 - 0.42 * clamp01(Q.getY(i) / 0.062); Q.setX(i, Q.getX(i) * k); Q.setZ(i, Q.getZ(i) * k); } lobe.computeVertexNormals(); const lungs = [-1, 1].map((s) => { const m = K.put(lobe, lungM, J.torso, s * 0.062, 0.27, 0.0); m.scale.set(0.82, 1.55, 0.9); return m; }), heart = K.put(new THREE.SphereGeometry(0.04, 26, 20), heartM, J.torso, 0.012, 0.235, 0.055); heart.scale.set(0.95, 1.2, 0.9);
    for (const L of [J.legL, J.legR]) { limb(ctx, 0.066, 0.045, 0.34, mus, L.hip, 1.1, 0.35); limb(ctx, 0.05, 0.026, 0.24, mus, L.knee, 1.18, 0.25); } const nF = 34, grain = [J.legL, J.legR].map((L) => K.swarm(new THREE.SphereGeometry(1, 12, 9), new THREE.MeshStandardMaterial({ color: ctx.C('#ffc94a'), emissive: ctx.C('#f2a020'), emissiveIntensity: 0.7, roughness: 0.4 }), nF, L.hip));
    const ways = [[J.legL, -1], [J.legR, 1]].map(([L, s]) => jointPath(THREE, [[J.torso, [0.012, 0.25, 0.04]], [J.torso, [s * 0.02, 0.08, 0.0]], [J.root, [s * 0.05, 0.0, 0.0]], [L.hip, [0, -0.08, 0.012]], [L.hip, [0, -0.34, 0.01]], [L.knee, [0, -0.08, -0.03]], [L.knee, [0, -0.24, -0.03]]], K.g)), tubes = ways.map((w) => w.P.slice(1).map(() => K.put(new THREE.CylinderGeometry(0.0085, 0.0085, 1, 12), pipe))), nO = 44, beads = K.swarm(new THREE.SphereGeometry(1, 14, 10), new THREE.MeshStandardMaterial({ color: ctx.C('#9fd0ff'), emissive: ctx.C('#5aa4ff'), emissiveIntensity: 0.95, roughness: 0.3 }), nO * 2);
    const pump = integral((f) => mix(0.22, 0.62, T.o2(f)), fps), breath = integral((f) => mix(0.45, 0.95, T.o2(f)), fps), beat = integral((f) => mix(1.5, 2.6, T.o2(f)), fps), v = new THREE.Vector3(), low = new THREE.Color(ctx.C('#6b4a58')), high = new THREE.Color(ctx.C('#e0523a')), glowC = new THREE.Color(ctx.C('#7a1e10'));
    inside = (f) => {
      const o = clamp01(T.o2(f)), fu = clamp01(T.fuel(f)), d = pump(f), b = beat(f) % 1; mus.color.copy(low).lerp(high, soft(o)); mus.emissive.copy(glowC).multiplyScalar(0.15 + 0.85 * soft(o)); lungs.forEach((m) => { const k = 1 + mix(0.05, 0.13, o) * Math.sin(breath(f) * TAU); m.scale.set(0.82 * k, 1.55 * (1 + (k - 1) * 0.6), 0.9 * k); }); heart.scale.setScalar(1 + 0.12 * Math.exp(-7 * b)); K.g.updateMatrixWorld(true);
      ways.forEach((w, s) => { w.update(); tubes[s].forEach((m, i) => link(m, w.P[i], w.P[i + 1])); for (let i = 0; i < nO; i++) { const u = (i / nO + d * 0.9 + 0.3 * hsh(i, 1) / nO) % 1; w.at(u, v); beads.set(s * nO + i, [v.x + (hsh(i, 2) - 0.5) * 0.016, v.y, v.z + (hsh(i, 3) - 0.5) * 0.016], [0, 0, 0], hsh(i, 4) < mix(0.1, 1, o) ? 0.0135 * Math.min(1, (1 - u) * 6) + 1e-5 : 1e-5); } }); beads.done();                    // hạt oxy ít hay nhiều theo mức tim phổi đang cấp
      grain.forEach((g, s) => { for (let i = 0; i < nF; i++) { const a = hsh(i, 5 + s) * TAU, y = -0.05 - 0.27 * hsh(i, 7 + s), r = 0.064 - 0.03 * clamp01((-y - 0.12) / 0.2); g.set(i, [Math.cos(a) * r, y, Math.sin(a) * r], [0, 0, 0], 0.0125 * clamp01((fu * 1.15 - hsh(i, 9 + s)) * 9) + 1e-5); } g.done(); });
    };
  }
  const air = p.wind === false ? null : flow({ ...K, swarm: (g, m, n) => K.swarm(g, m, n, h) }, 340, '#cfe0ff', 0.8), lineM = new THREE.MeshBasicMaterial({ color: ctx.C('accent'), fog: false, transparent: true, opacity: 0 }), line = belt ? K.put(new THREE.BoxGeometry(0.012, 0.008, 2.35), lineM, K.g, 0.47, 0.152, 0.1, false) : null, strut = belt ? [-1, 1].map((s) => K.put(new THREE.CylinderGeometry(0.022, 0.022, 0.1, 16), K.std('#9aa0a8', { roughness: 0.3, metalness: 0.75 }), K.g, s * 0.36, 0.05, 0.98)) : [];
  if (line) line.userData.noFrame = true;
  const update = (f) => {
    const x = T.x(f), d = x + ph, go = clamp01(T.go(f)), a = Math.atan(T.tilt(f) / 100); man.update(0); applyGait(J, gait(d, JOG, { go })); if (belt) { mill(d); tip.rotation.x = -a; const y = 2 * Math.sin(a); strut.forEach((s) => { s.scale.y = (0.02 + y) / 0.1; s.position.y = (0.02 + y) / 2; }); lineM.opacity = clamp01(T.level(f)); line.visible = lineM.opacity > 0.01; } else { h.position.set(x, 0, 0); h.rotation.y = Math.PI / 2; }
    if (inside) inside(f); const on = clamp01(T.air(f)); if (air) { if (on > 0.01 || shown) air([0, 1.0, 0], belt ? 0 : d, belt ? 0.12 : 0.34, belt ? 0 : 150, { lo: -1.5, hi: 1.9, r1: 0.85, w: belt ? 0.0046 : 0.0056, on, axis: 'z' }); shown = on > 0.01; }
  };
  update(0); const Y = { man: 0.95, head: 1.62, legs: 0.62, chest: 1.2, front: 1.05, deck: 0.12 };
  return { g: K.g, noBlob: true, tick: update, anchorAt: (k, f) => ({ at: belt ? [k === 'deck' ? 0.4 : 0, (Y[k] ?? 0.95) + (k === 'deck' ? 0 : UP), k === 'deck' ? 0.85 : k === 'front' ? 0.45 : 0] : [T.x(f ?? 0) + (k === 'front' ? 0.5 : 0), Y[k] ?? 0.95, 0], forward: belt ? [0, 0, 1] : [1, 0, 0] }) };
}
