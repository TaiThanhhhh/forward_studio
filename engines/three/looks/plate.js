// Phong cách chữ ký "Bản khắc sáng" (Mục 8.2):
// Hậu kỳ nét khắc ngà trên nền đen từ depth + normal (Sobel 3x3), rung UV mỗi 2 frame (noise 0.08),
// gạch chéo bám bề mặt theo 4 ngưỡng luma (chu kỳ >= 6 px ở 1080x1920), màu mực nhấn in riso halftone + vòng tiêu bản.

export const PLATE_SPEC = Object.freeze({
  hatchPeriodPx: 7.0,
  boilStepFrames: 2,
  uvNoiseAmp: 0.08,
  depthWeight: 25.0,
  lumaThresholds: [0.35, 0.45, 0.60, 0.75],
  risoOffsetPx: 1.5,
  accentMaxShare: 0.10,
  bgHex: '#06070A',
  ivoryHex: '#F2EDE0',
  accentHex: '#FF6B2B',
});

export const PLATE_FRAGMENT_SHADER = `
uniform sampler2D src, nd;
uniform vec2 res;
uniform float frameStep, hatchPx, uvNoiseAmp, depthW, risoOff, ringOn, accentOn, flash;
uniform vec3 bgCol, ivoryCol, accentCol;
varying vec2 vUv;

float hash21(vec2 p) {
  p = fract(p * vec2(123.34, 456.21));
  p += dot(p, p + 45.32);
  return fract(p.x * p.y);
}

float vnoise(vec2 p) {
  vec2 i = floor(p), f = fract(p);
  vec2 u = f * f * (3.0 - 2.0 * f);
  return mix(
    mix(hash21(i), hash21(i + vec2(1.0, 0.0)), u.x),
    mix(hash21(i + vec2(0.0, 1.0)), hash21(i + vec2(1.0, 1.0)), u.x),
    u.y
  );
}

float sampleDepth(vec2 uv) {
  float d = texture2D(nd, uv).a;
  return d <= 0.0 ? 200.0 : d;
}

vec3 sampleNormal(vec2 uv) {
  return texture2D(nd, uv).rgb * 2.0 - 1.0;
}

void main() {
  // Rung UV nhẹ theo noise tần số thấp, đổi mẫu mỗi 2 frame (kiểu vẽ "hai") để YouTube nén không nhiễu
  vec2 wobble = (vec2(
    vnoise(vUv * 6.0 + vec2(frameStep * 1.7, 0.0)),
    vnoise(vUv * 6.0 + vec2(0.0, frameStep * 2.3))
  ) - 0.5) * (uvNoiseAmp * 0.015);
  vec2 uv = clamp(vUv + wobble, 0.001, 0.999);
  vec2 px = 1.0 / res;

  // Sobel 3x3 trên cả depth và normal (kỹ thuật Maxime Heckel)
  float dTL = sampleDepth(uv + px * vec2(-1.0,  1.0));
  float dTC = sampleDepth(uv + px * vec2( 0.0,  1.0));
  float dTR = sampleDepth(uv + px * vec2( 1.0,  1.0));
  float dML = sampleDepth(uv + px * vec2(-1.0,  0.0));
  float dMC = sampleDepth(uv);
  float dMR = sampleDepth(uv + px * vec2( 1.0,  0.0));
  float dBL = sampleDepth(uv + px * vec2(-1.0, -1.0));
  float dBC = sampleDepth(uv + px * vec2( 0.0, -1.0));
  float dBR = sampleDepth(uv + px * vec2( 1.0, -1.0));

  float gxD = -dTL - 2.0 * dML - dBL + dTR + 2.0 * dMR + dBR;
  float gyD = -dTL - 2.0 * dTC - dTR + dBL + 2.0 * dBC + dBR;
  float gradDepth = length(vec2(gxD, gyD)) / max(dMC * dMC, 0.5);

  vec3 nTL = sampleNormal(uv + px * vec2(-1.0,  1.0));
  vec3 nTC = sampleNormal(uv + px * vec2( 0.0,  1.0));
  vec3 nTR = sampleNormal(uv + px * vec2( 1.0,  1.0));
  vec3 nML = sampleNormal(uv + px * vec2(-1.0,  0.0));
  vec3 nMC = sampleNormal(uv);
  vec3 nMR = sampleNormal(uv + px * vec2( 1.0,  0.0));
  vec3 nBL = sampleNormal(uv + px * vec2(-1.0, -1.0));
  vec3 nBC = sampleNormal(uv + px * vec2( 0.0, -1.0));
  vec3 nBR = sampleNormal(uv + px * vec2( 1.0, -1.0));

  vec3 gxN = -nTL - 2.0 * nML - nBL + nTR + 2.0 * nMR + nBR;
  vec3 gyN = -nTL - 2.0 * nTC - nTR + nBL + 2.0 * nBC + nBR;
  float gradNormal = length(gxN) + length(gyN);

  float edge = smoothstep(0.35, 1.15, gradDepth * depthW + gradNormal * 0.55);

  vec3 col = max(texture2D(src, uv).rgb, 0.0);
  float luma = dot(col, vec3(0.299, 0.587, 0.114));
  bool isBg = (dMC >= 199.0 && luma < 0.03);

  // Gạch chéo bám bề mặt vật (chiếu theo pháp tuyến + chiều sâu, chu kỳ >= 6 px ở 1080x1920)
  vec2 surfCoord = (uv * res + nMC.xy * 28.0 + vec2(dMC * 3.0)) / max(hatchPx, 6.0);
  float h1 = smoothstep(0.72, 0.88, abs(sin((surfCoord.x + surfCoord.y) * 3.14159)));
  float h2 = smoothstep(0.72, 0.88, abs(sin((surfCoord.x - surfCoord.y) * 3.14159)));
  float h3 = smoothstep(0.76, 0.90, abs(sin(surfCoord.x * 3.14159)));
  float h4 = smoothstep(0.76, 0.90, abs(sin(surfCoord.y * 3.14159)));

  // 4 ngưỡng luma (0.35 / 0.45 / 0.60 / 0.75): bản khắc sáng trên nền đen (vùng sáng càng nhiều nét ngà)
  float hatch = 0.0;
  if (!isBg) {
    if (luma > 0.35) hatch = max(hatch, h1 * 0.42);
    if (luma > 0.45) hatch = max(hatch, h2 * 0.62);
    if (luma > 0.60) hatch = max(hatch, h3 * 0.82);
    if (luma > 0.75) hatch = max(hatch, max(h4, 0.88));
  }

  float inkAmt = clamp(max(edge, hatch), 0.0, 1.0);
  vec3 outCol = mix(bgCol, ivoryCol, inkAmt);

  // Mực nhấn in kiểu riso (chấm halftone + lệch chồng màu 1.5 px) cho vật "đáp án" mang sắc cam/nóng nổi bật
  vec2 risoUv = clamp(uv + vec2(risoOff, -risoOff) * px, 0.001, 0.999);
  vec3 colR = max(texture2D(src, risoUv).rgb, 0.0);
  float warmness = colR.r - max(colR.g * 0.85, colR.b * 1.1);
  float isAccent = smoothstep(0.22, 0.45, warmness) * accentOn;
  if (isAccent > 0.01 && !isBg) {
    vec2 cell = fract((uv * res) / max(hatchPx, 6.0)) - 0.5;
    float dotMask = 1.0 - smoothstep(0.22, 0.38, length(cell));
    outCol = mix(outCol, accentCol, clamp(isAccent * (0.45 + 0.55 * dotMask + edge * 0.4), 0.0, 1.0));
  }

  // Vòng tiêu bản (specimen ring) cho hook / reveal — lưới cố định, giữ nền đen nhưng mở vòng sáng rõ ở frame 0
  if (ringOn > 0.5) {
    vec2 aspect = vec2(1.0, res.y / res.x);
    vec2 p = (vUv - vec2(0.5, 0.54)) * aspect;
    float r = length(p);
    float ring = smoothstep(0.006, 0.0015, abs(r - 0.36));
    float innerRing = smoothstep(0.003, 0.0008, abs(r - 0.345)) * 0.35;
    outCol = mix(outCol, ivoryCol, clamp(ring + innerRing, 0.0, 1.0));
  }

  outCol = mix(outCol, vec3(1.0), max(flash, 0.0));
  gl_FragColor = vec4(outCol, 1.0);
}
`;

export function makePlatePass(THREE, rtColor, rtNd, W, H, opts = {}) {
  const uniforms = {
    src: { value: rtColor.texture },
    nd: { value: rtNd.texture },
    res: { value: new THREE.Vector2(W, H) },
    frameStep: { value: 0 },
    hatchPx: { value: Math.max(6.0, Number(opts.hatchPeriodPx ?? PLATE_SPEC.hatchPeriodPx)) },
    uvNoiseAmp: { value: Number(opts.uvNoiseAmp ?? PLATE_SPEC.uvNoiseAmp) },
    depthW: { value: Number(opts.depthWeight ?? PLATE_SPEC.depthWeight) },
    risoOff: { value: Number(opts.risoOffsetPx ?? PLATE_SPEC.risoOffsetPx) },
    ringOn: { value: opts.specimenRing !== false ? 1.0 : 0.0 },
    accentOn: { value: opts.accentOn !== false ? 1.0 : 0.0 },
    flash: { value: 0.0 },
    bgCol: { value: new THREE.Color(opts.bgHex || PLATE_SPEC.bgHex) },
    ivoryCol: { value: new THREE.Color(opts.ivoryHex || PLATE_SPEC.ivoryHex) },
    accentCol: { value: new THREE.Color(opts.accentHex || PLATE_SPEC.accentHex) },
  };
  const mat = new THREE.ShaderMaterial({
    uniforms,
    vertexShader: 'varying vec2 vUv; void main(){ vUv=uv; gl_Position=vec4(position.xy,0.,1.); }',
    fragmentShader: PLATE_FRAGMENT_SHADER,
    depthTest: false,
    depthWrite: false,
  });
  const scene = new THREE.Scene();
  scene.add(new THREE.Mesh(new THREE.PlaneGeometry(2, 2), mat));
  return {
    scene,
    uniforms,
    update(frame, st = {}) {
      uniforms.frameStep.value = Math.floor(frame / PLATE_SPEC.boilStepFrames);
      uniforms.flash.value = st.flash || 0.0;
      if (st.specimenRing !== undefined) {
        uniforms.ringOn.value = st.specimenRing ? 1.0 : 0.0;
      }
      if (st.accentOn !== undefined) {
        uniforms.accentOn.value = st.accentOn ? 1.0 : 0.0;
      }
    },
  };
}
