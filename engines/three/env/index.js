// Phông cảnh điện ảnh quanh sa bàn (D-041). Bật từng video: `takes.T1.env: {kind:'museum'}` — số liệu ở config/environments.json
// (job.environments), ghi đè được ngay trong storyboard. Luật chuyển động: xem props/motion_laws.js — người đi có chân trụ,
// vật rơi theo trọng lực, máy móc quay đều; vật không có lý do chuyển động thì đứng yên.
import { envKit } from './kit.js';
import { home, sportlab } from './places_home.js';
import { fort, highway, moon } from './places_far.js';
import { rink } from './places_ice.js';
import { gym, museum, tunnel } from './places_in.js';
import { park, skyfall, stadium, testTrack, trail } from './places_out.js';
import { lightCfg } from '../props/soul.js';
import { atrium, circuit, golf, riverside, street } from './places_street.js';

export const PLACES = { museum, gym, tunnel, home, sportlab, moon, fort, highway, test_track: testTrack, park, trail, stadium, skyfall, rink, street_rain: street, street_snow: street, golf, atrium, circuit, riverside };
const isObj = (v) => v && typeof v === 'object' && !Array.isArray(v), merge = (a, b) => { const o = { ...a }; for (const [k, v] of Object.entries(b || {})) o[k] = isObj(v) && isObj(a && a[k]) ? merge(a[k], v) : v; return o; };

/** → {cfg, rig, light(lightRig), tick(giây, cam)}; dur = số giây của cả cú máy (đám đông đi đúng số nguyên vòng để video lặp mượt). */
export function buildEnv(ctx, P, { dur, base = 0 }) {
  const spec = typeof P.env === 'string' ? { kind: P.env } : P.env, all = (ctx.job && ctx.job.environments) || {}, raw = merge(merge(all.defaults || {}, all[spec.kind] || {}), spec), cfg0 = ctx.soul && raw.soul && raw.soul.over ? merge(raw, raw.soul.over) : raw, cfg = ctx.soul ? lightCfg(cfg0, ctx.soul) : cfg0, { THREE } = ctx;
  if (!PLACES[spec.kind]) throw new Error(`env: nơi '${spec.kind}' không có (có: ${Object.keys(PLACES).join(', ')})`);
  const root = new THREE.Group(); root.userData.noFrame = true; root.position.set(...(cfg.at || [0, (P.floor && P.floor.y) || 0, 0])); root.position.y += base; root.scale.setScalar(cfg.scale || 1); ctx.world.add(root);
  if (spec.spot) { const q = (cfg.spots || {})[spec.spot]; if (!q) throw new Error(`env: '${spec.kind}' không có góc '${spec.spot}' (có: ${Object.keys(cfg.spots || {}).join(', ')})`); root.position.x -= q[0] * root.scale.x; root.position.y -= (q[1] || 0) * root.scale.x; root.position.z -= q[2] * root.scale.x; }      // một nơi có nhiều góc: dời cả phòng để góc đó nằm ngay dưới sa bàn
  const E = envKit(ctx, root, cfg), S = cfg.sun || {}, lights = [];
  if (S.intensity) { const a = (S.az ?? 0) * Math.PI / 180, e = (S.el ?? 30) * Math.PI / 180, l = new THREE.DirectionalLight(ctx.C(S.color || '#ffe2b8'), S.intensity); l.position.set(Math.sin(a) * Math.cos(e) * 60, Math.sin(e) * 60, Math.cos(a) * Math.cos(e) * 60); l.castShadow = false; ctx.world.add(l, l.target); lights.push(l); }
  for (const q of cfg.lamps || []) { const l = new THREE.PointLight(ctx.C(q.color || '#ffd2a0'), q.intensity ?? 6, q.distance ?? 9, 2); l.position.set(...q.at); root.add(l); lights.push(l); }
  const live = PLACES[spec.kind](E, { dur, P, cfg }) || [], fog = E.S(cfg.fog.color), ticks = (Array.isArray(live) ? live : [live]).filter(Boolean);
  const beam = ctx.soul && { az: S.az, el: S.el, k: 1, ...(cfg.soul && cfg.soul.beam) }, A = beam ? (beam.az ?? 0) * Math.PI / 180 : 0, L = beam ? (beam.el ?? 25) * Math.PI / 180 : 0;      // hướng nắng để vẽ tia và hơi sáng
  return {
    cfg, root, rig: cfg.rig || null, lights, motes: ctx.soul && cfg.soul && cfg.soul.motes ? { ...(ctx.soul.motes || {}), ...cfg.soul.motes } : null,
    sun: beam && beam.k > 0 ? { sunDir: [Math.sin(A) * Math.cos(L), Math.sin(L), Math.cos(A) * Math.cos(L)], sunK: beam.k, sunCol: beam.color || S.color } : null,
    light: (lr) => ({ ...(lr || {}), hemi: cfg.hemi || (lr && lr.hemi), exposure: cfg.exposure ?? (lr && lr.exposure), fogExp: cfg.fog.density, fogLinear: fog, suppressGlobalKey: true }),
    tick: (t, cam, f) => { for (const k of ticks) k(t, cam, f); },
  };
}
