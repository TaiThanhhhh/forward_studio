// PHẦN E1 — Look "film_day" cho đoạn đời thật: ánh sáng ban ngày mềm (key lớn + fill + bounce),
// phông nền sáng dịu/nội thất ban ngày mờ sau DOF, AO mềm, IBL mềm (từ HDRI Poly Haven CC0 nếu có cục bộ), không viền ink.

export function applyFilmDayLook(ctx, opts = {}) {
  const { THREE, scene, world } = ctx;
  const bgTop = new THREE.Color(opts.bg_top || '#DCE6F2');
  const bgBot = new THREE.Color(opts.bg_bot || '#F2EDE6');
  const grp = new THREE.Group();
  grp.name = 'film_day_rig';
  grp.userData.noFrame = true;

  // Vòm phông ban ngày dịu theo bảng màu kênh (mờ mượt phía sau DOF)
  const domeGeo = new THREE.SphereGeometry(28, 24, 16);
  const domeMat = new THREE.ShaderMaterial({
    uniforms: { uTop: { value: bgTop }, uBot: { value: bgBot } },
    vertexShader: 'varying vec3 vP; void main(){ vP = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }',
    fragmentShader: 'uniform vec3 uTop, uBot; varying vec3 vP; void main(){ float h = clamp(vP.y * 0.65 + 0.45, 0.0, 1.0); gl_FragColor = vec4(mix(uBot, uTop, smoothstep(0.0, 1.0, h)), 1.0); }',
    side: THREE.BackSide,
    depthWrite: false,
  });
  const dome = new THREE.Mesh(domeGeo, domeMat);
  dome.userData.noFrame = true;
  grp.add(dome);

  // Key lớn ban ngày ấm mềm + Fill trời mát + Bounce sàn ấm (mô phỏng ánh sáng thật & AO mềm)
  const key = new THREE.DirectionalLight('#FFF6EA', opts.key_intensity ?? 2.35);
  key.position.set(4.5, 7.5, 5.2);
  key.castShadow = true;
  if (key.shadow) {
    key.shadow.mapSize.set(opts.shadow_res || 1024, opts.shadow_res || 1024);
    key.shadow.radius = 4.5;
    key.shadow.bias = -0.0004;
  }
  const fill = new THREE.DirectionalLight('#BFD6F5', opts.fill_intensity ?? 0.95);
  fill.position.set(-5.0, 4.0, 3.0);
  const bounce = new THREE.HemisphereLight('#E6F0FA', '#D4C5B4', opts.bounce_intensity ?? 1.25);
  grp.add(key, fill, bounce);

  if (scene) {
    scene.background = bgBot;
    scene.fog = new THREE.FogExp2(bgBot, opts.fog_density ?? 0.015);
  }
  if (world) world.add(grp);
  return { group: grp, key, fill, bounce, bgTop, bgBot };
}
