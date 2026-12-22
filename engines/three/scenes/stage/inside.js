// Nhận biết shot bên trong cơ thể/vật và nền mô của nó — tách từ engines/three/scenes/stage.js (PHẦN F2); stage.js vẫn là cửa vào và re-export.


export function isInsideShotSpec(P) {
  if (!P || typeof P !== 'object') return false;
  const fr = (P.frame && typeof P.frame === 'object') ? P.frame : {};
  const shell = String(P.shell || '').toLowerCase();
  if (P.void_ok || P.cutaway || P.explode || P.inside_view || fr.dive) return true;
  if (shell === 'inside_body' || shell === 'inside_object') return true;
  const props = Array.isArray(P.props) ? P.props : [];
  return props.some((pr) => pr && (
    String(pr.look || '').toLowerCase() === 'xray'
    || String(pr.type || '').toLowerCase() === 'body'
  ));
}

export function estimatePropSizeM(pr, realSizes = {}) {
  if (!pr || typeof pr !== 'object') return null;
  if (typeof pr.h === 'number' && Number.isFinite(pr.h) && pr.h > 0) return pr.h;
  if (typeof pr.size === 'number' && Number.isFinite(pr.size) && pr.size > 0) return pr.size;
  const keys = Object.keys(realSizes || {});
  const candidates = [];
  if (pr.type) {
    const t = String(pr.type).toLowerCase();
    candidates.push(t.startsWith('model:') ? t.slice(6) : t);
  }
  if (pr.species) candidates.push(String(pr.species).toLowerCase());
  if (pr.draw && String(pr.draw).toLowerCase().startsWith('rig:')) candidates.push(String(pr.draw).slice(4).toLowerCase());
  for (const cand of candidates) {
    if (realSizes[cand] !== undefined) return Number(realSizes[cand]);
    const sorted = keys.filter((k) => cand.includes(k)).sort((a, b) => b.length - a.length);
    if (sorted.length) return Number(realSizes[sorted[0]]);
  }
  if (typeof pr.r === 'number' && Number.isFinite(pr.r) && pr.r > 0) return pr.r * 2;
  return null;
}

export function buildInsideBackdrop(ctx, P = {}) {
  const { THREE } = ctx;
  const grp = ctx.group(ctx.world);
  grp.userData.noFrame = true;
  const bright = Boolean(P.body_bright || (ctx.job && ctx.job.body_bright));
  const ic = (P.inside_colors && typeof P.inside_colors === 'object') ? P.inside_colors : {};
  const cTop = ic.top || (bright ? '#f7ebe6' : '#1b0d11');
  const cMid = ic.mid || (bright ? '#f0d8d8' : '#12080d');
  const cBot = ic.bot || (bright ? '#e6c8ca' : '#080508');
  const domeMat = new THREE.ShaderMaterial({
    uniforms: {
      uTop: { value: new THREE.Color(cTop) },
      uMid: { value: new THREE.Color(cMid) },
      uBot: { value: new THREE.Color(cBot) },
    },
    vertexShader: 'varying vec3 vP; void main(){ vP = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
    fragmentShader: 'uniform vec3 uTop, uMid, uBot; varying vec3 vP; void main(){ float h = clamp(vP.y * 0.5 + 0.5, 0., 1.); vec3 c = h > 0.5 ? mix(uMid, uTop, (h - 0.5) * 2.) : mix(uBot, uMid, h * 2.); gl_FragColor = vec4(c, 1.); }',
    side: THREE.BackSide,
    depthWrite: false,
    fog: false,
  });
  const dome = new THREE.Mesh(new THREE.SphereGeometry(48, 20, 14), domeMat);
  dome.userData.ndSkip = true;
  dome.userData.noFrame = true;
  dome.renderOrder = -10;
  grp.add(dome);
  // Hạt bụi mô nhẹ tất định (không Math.random) + vệt sáng ấm
  const nPts = 96;
  const posArr = new Float32Array(nPts * 3);
  let sd = 918273;
  const rnd = () => { sd = (sd * 1103515245 + 12345) & 0x7fffffff; return sd / 0x7fffffff; };
  for (let i = 0; i < nPts; i++) {
    posArr[i * 3] = (rnd() - 0.5) * 6.5;
    posArr[i * 3 + 1] = (rnd() - 0.35) * 5.2;
    posArr[i * 3 + 2] = -0.8 - rnd() * 5.5;
  }
  const pGeo = new THREE.BufferGeometry();
  pGeo.setAttribute('position', new THREE.BufferAttribute(posArr, 3));
  const pMat = new THREE.PointsMaterial({
    color: bright ? '#d89b9e' : '#ffbfa3',
    size: 0.032,
    transparent: true,
    opacity: bright ? 0.32 : 0.24,
    depthWrite: false,
    fog: false,
  });
  const dust = new THREE.Points(pGeo, pMat);
  dust.userData.ndSkip = true;
  dust.userData.noFrame = true;
  grp.add(dust);
  // Vệt sáng nền mềm (không cửa sổ, không phố)
  const streakMat = new THREE.MeshBasicMaterial({
    color: bright ? '#fff5ec' : '#592930',
    transparent: true,
    opacity: bright ? 0.25 : 0.14,
    depthWrite: false,
    fog: false,
    side: THREE.DoubleSide,
  });
  for (const [sx, sy, sz, rz] of [[-1.2, 1.4, -4.5, 0.32], [1.4, 0.8, -5.2, -0.25]]) {
    const st = new THREE.Mesh(new THREE.PlaneGeometry(0.65, 5.5), streakMat);
    st.position.set(sx, sy, sz);
    st.rotation.z = rz;
    st.userData.ndSkip = true;
    st.userData.noFrame = true;
    grp.add(st);
  }
  const warmKey = new THREE.DirectionalLight(bright ? '#fffaf4' : '#ffd8c2', bright ? 2.1 : 1.45);
  warmKey.position.set(-2.2, 3.2, 3.6);
  grp.add(warmKey);
  const softFill = new THREE.HemisphereLight(bright ? '#fff2ec' : '#a86e7a', bright ? '#e8c4c0' : '#26141a', bright ? 1.55 : 0.95);
  grp.add(softFill);
  return { root: grp, dust, insideBackdrop: true, tick: (fs) => { dust.position.y = Math.sin(fs * 0.015) * 0.06; } };
}
