// Mã GLSL của main.js (PHẦN F2): đổ bóng Gouraud, nét mực + bloom + chỉnh màu, độ sâu trường ảnh. Uniform khai ở main.js.
export const GOURAUD_VS = `uniform vec3 uKeyDir, uKeyCol, uRimDir, uRimCol, uUp, uSky, uGround; uniform float uSpec, uShine, uWrap, uFogNear, uFogFar; uniform vec2 uSnapRes;
varying vec3 vLit; varying vec3 vSpec; varying float vFog;
#ifdef USE_COLOR
varying vec3 vCol;
#endif
#ifdef USE_MAP
varying vec2 vUv; varying vec3 vUvA;
#endif
void main(){
  vec4 mv = modelViewMatrix * vec4(position, 1.);
  vec3 n = normalize(normalMatrix * normal), v = normalize(-mv.xyz);
  float nk = dot(n, uKeyDir);
  vec3 lit = mix(uGround, uSky, .5 + .5 * dot(n, uUp)) + uKeyCol * max((nk + uWrap) / (1. + uWrap), 0.) + uRimCol * max(dot(n, uRimDir), 0.);
  vLit = lit * .3183099;                                   // 1/π như BRDF_Lambert của three → cùng cường độ đèn với look khác
  vSpec = nk > 0. ? uKeyCol * (uSpec * .3183099 * pow(max(dot(n, normalize(uKeyDir + v)), 0.), uShine)) : vec3(0.);
  vFog = clamp((-mv.z - uFogNear) / max(1e-3, uFogFar - uFogNear), 0., 1.);
  vec4 cp = projectionMatrix * mv;
#ifdef SNAP
  vec2 gr = uSnapRes * .5; cp.xy = floor(cp.xy / cp.w * gr + .5) / gr * cp.w;
#endif
#ifdef USE_COLOR
  vCol = color;
#endif
#ifdef USE_MAP
  vUv = uv; vUvA = vec3(uv * cp.w, cp.w);                  // vUvA: nội suy affine kiểu PS1 (chia lại ở fragment)
#endif
  gl_Position = cp;
}`;

export const GOURAUD_FS = `uniform vec3 uColor, uEmissive, uFogCol; uniform float uOpacity, uAlphaTest, uAffine; uniform sampler2D uMap;
varying vec3 vLit; varying vec3 vSpec; varying float vFog;
#ifdef USE_COLOR
varying vec3 vCol;
#endif
#ifdef USE_MAP
varying vec2 vUv; varying vec3 vUvA;
#endif
void main(){
  vec4 b = vec4(uColor, uOpacity);
#ifdef USE_MAP
  b *= texture2D(uMap, mix(vUv, vUvA.xy / vUvA.z, uAffine));
#endif
  vec3 sp = vSpec;
#ifdef USE_COLOR
  b.rgb *= vCol; sp *= vCol;                               // mép bối cảnh tan vào đen: cả bóng sáng cũng tắt
#endif
  if (b.a < uAlphaTest) discard;
  gl_FragColor = vec4(mix(b.rgb * vLit + sp + uEmissive, uFogCol, vFog), b.a);
}`;

export const INK_FS = `uniform sampler2D col, nd; uniform vec4 soulK; uniform vec3 sunUV, rayCol, shTint, hiTint; uniform vec2 res, grainRes; uniform float px, sat, vig, temp, flash, rimPx, creaseK, tm, expo, bloom, bloomTh, grain, seed, grainQ, seamX, lodB; uniform vec3 inkCol, rimCol; uniform float aoK, aoR, tanV; varying vec2 vUv;
  vec3 aces(vec3 x){ x *= expo; return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14), 0., 1.); }
  vec3 glowAt(vec2 uv){ vec3 b = vec3(0.); float w = 0.;
    for (int i=3;i<7;i++){ float l = float(i); vec3 s = textureLod(col, uv, l + lodB).rgb; float k = 1./(l-1.5);
      b += max(s - vec3(bloomTh), 0.)*k; w += k; }
    return b/w; }
  float hash(vec2 p){ return fract(sin(dot(p, vec2(12.9898,78.233)) + seed*1.618) * 43758.5453); }
  float edgeAt(vec2 uv, float r){
    vec4 c = texture2D(nd, uv); if (c.a <= 0.) return 0.; if (dot(c.rgb,c.rgb) < .01) return 0.; float d = c.a; vec3 n = c.rgb*2.-1.;
    float e = 0.; float rr = r * clamp(4./d, .62, 1.35);
    for (int i=0;i<16;i++){ float a = float(i)*.785398 + (i>7 ? .39 : 0.); float k = i>7 ? .5 : 1.;
      vec2 o = vec2(cos(a), sin(a))*rr*k/res; vec4 s = texture2D(nd, uv+o);
      float ds = s.a; bool card = dot(s.rgb,s.rgb) < .01;
      if (card && ds > 0.) continue;                 // card nhân vật: tự có nét, world ink bỏ qua
      if (card) ds = 1e4;                             // nền đen = rất xa → viền ngoài
      vec3 ns = s.rgb*2.-1.;
      e = max(e, smoothstep(.006, .02, (ds - d)/d));
      if (!card && abs(ds-d)/d < .06) e = max(e, smoothstep(.88, .72, dot(n, ns)) * creaseK);
    }
    return e;
  }
  // M1: bóng khe (AO) theo không gian máy — 24 mẫu xoắn ốc cố định, tất định
  vec3 vpos(vec2 uv, float d){ return vec3((uv*2.-1.)*vec2(tanV*res.x/res.y, tanV)*d, -d); }
  float aoAt(vec2 uv){
    vec4 c = texture2D(nd, uv); if (c.a <= 0. || dot(c.rgb,c.rgb) < .01) return 1.;
    vec3 n = normalize(c.rgb*2.-1.), p = vpos(uv, c.a); float o = 0.; float rp = aoR/(2.*tanV*c.a);
    for (int i=0;i<24;i++){ float k = (float(i)+.5)/24., a = float(i)*2.39996; vec2 q = uv + vec2(cos(a)*res.y/res.x, sin(a))*rp*sqrt(k);
      float d = texture2D(nd, q).a; if (d <= 0.) continue; vec3 v = vpos(q, d) - p; float l = length(v);
      o += max((dot(n, v) - .002*c.a)/(l+1e-4) - .12, 0.) * smoothstep(1., .35, l/aoR); }
    return 1. - clamp(o/24.*2.4, 0., 1.)*aoK; }
  float rimAt(vec2 uv, float r){                      // viền sáng NGOÀI vật (kiểu sticker như clip Flow)
    if (r < .5) return 0.; vec4 c = texture2D(nd, uv); if (c.a > 0.) return 0.;
    float h = 0.;
    for (int i=0;i<16;i++){ float a = float(i)*.392699; vec2 o = vec2(cos(a), sin(a))*r/res; vec4 s = texture2D(nd, uv+o);
      if (s.a > 0. && dot(s.rgb,s.rgb) >= .01) h = 1.; }
    return h;
  }
  void main(){
    vec3 c = texture2D(col, vUv).rgb;
    if (aoK > 0.) c *= aoAt(vUv);
    if (bloom > 0.) c += glowAt(vUv)*bloom*2.5;
    if (soulK.x > 0. && sunUV.z > 0.) {                // D-048: tia nắng — chỗ sáng ở xa toả về phía máy, vật gần che thì có bóng
      vec2 p = vUv, d = (sunUV.xy - vUv)/30.; float w = 1.; vec3 s = vec3(0.); p += d*fract(52.9829189*fract(dot(gl_FragCoord.xy, vec2(.06711056,.00583715))));
      for (int i=0;i<30;i++){ p += d; w *= .955; if (p.x < 0. || p.x > 1. || p.y < 0. || p.y > 1.) continue; float z = texture2D(nd, p).a; if (z > 0. && z < 7.) continue;
        s += vec3(clamp(dot(texture2D(col, p).rgb, vec3(.299,.587,.114)) - .88, 0., 1.4))*w; }      // chỉ lấy độ sáng: cửa tiệm cam từng hắt vệt đỏ lên áo
      c += s/30.*soulK.x*sunUV.z*rayCol; }
    if (soulK.y > 0. && sunUV.z > 0.) {                // hơi sáng quanh nguồn nắng: xa mờ nhiều, gần mờ ít
      vec2 q = (vUv - sunUV.xy)*vec2(res.x/res.y, 1.); float z = texture2D(nd, vUv).a, far = z <= 0. ? 1. : smoothstep(1.5, 16., z);
      c += rayCol*soulK.y*sunUV.z*exp(-dot(q,q)*2.6)*mix(.1, 1., far); }
    if (tm > .5) c = aces(c);
    float e = px > .05 ? edgeAt(vUv, px) : 0.;
    float depthNow = texture2D(nd, vUv).a;
    float depthFade = depthNow > 0. ? clamp(1. - (depthNow - 4.5) / 14., .42, 1.) : 1.;
    c = mix(c, inkCol, e * depthFade);
    c = mix(c, rimCol, rimAt(vUv, rimPx));
    if (flash < -0.5) c = vec3(e);
    float l = dot(c, vec3(.299,.587,.114)); c = mix(vec3(l), c, sat);
    if (abs(temp) > .001) c *= vec3(1. + temp * .14, 1., 1. - temp * .14);
    if (soulK.z > 0.) { c = clamp(c, 0., 1.); c = mix(c, c*c*(3.-2.*c), soulK.z); }                                        // đường cong phim: tối sâu, sáng mềm
    if (soulK.w > 0.) { float t = smoothstep(.08, .72, dot(c, vec3(.299,.587,.114))); c = mix(c, c*mix(shTint, hiTint, t), soulK.w); }   // tối ngả lạnh, sáng ngả ấm
    vec2 q = vUv-.5; c *= 1. - vig*dot(q*vec2(1.,.75), q*vec2(1.,.75))*2.2;
    c = mix(c, vec3(1.), max(flash, 0.));
    if (seamX >= 0.) { float dx = abs(vUv.x - seamX) * res.x; c = mix(c, vec3(.93,.95,1.), clamp(1.6 - dx, 0., 1.) * .95); c += vec3(.35,.4,.55) * exp(-dx * .18) * .25; }
    if (grain > 0.) c *= 1. + (hash(grainQ > .5 ? floor(vUv*grainRes) + .5 : vUv*res) - .5)*grain*5.;   // hạt nhân theo độ sáng: nền đen vẫn đen tuyền
    gl_FragColor = vec4(c,1.); }`;

export const DOF_FS = `uniform sampler2D src, nd; uniform vec2 res; uniform float focus, cinf, near; varying vec2 vUv;
  float depthAt(vec2 uv){ float d = texture2D(nd, uv).a; return d <= 0. ? 400. : d; }
  float cocOf(float d){ float k = 1. - focus/d; return k > 0. ? cinf*k : min(-k*cinf*near, cinf*1.35); }
  void main(){
    if (cinf < .5) { gl_FragColor = linearToOutputTexel(vec4(texture2D(src, vUv).rgb, 1.)); return; }
    float d0 = depthAt(vUv), c0 = cocOf(d0);
    // Kiểm nhanh vùng mờ tiền cảnh lân cận để sợi/mép gần không bị cắt cứng vào hậu cảnh
    float maxC = c0;
    if (c0 < 1.2) {
      float probeR = min(cinf * .65, 18.);
      for (int j=0;j<8;j++){
        float a = float(j) * .785398;
        float ds = depthAt(vUv + vec2(cos(a), sin(a)) * probeR / res);
        if (ds < focus) maxC = max(maxC, cocOf(ds));
      }
    }
    if (maxC < .6) { gl_FragColor = linearToOutputTexel(vec4(texture2D(src, vUv).rgb, 1.)); return; }
    float rad = max(c0, maxC * .82);
    vec3 acc = texture2D(src, vUv).rgb * .30; float wsum = .30;
    for (int i=0;i<64;i++){
      float fi = float(i); float r = sqrt((fi+.5)/64.); float a = fi*2.39996;
      vec2 uvS = vUv + vec2(cos(a), sin(a))*r*rad/res;
      float ds = depthAt(uvS), cs = cocOf(ds);
      float distPx = r * rad;
      float w = smoothstep(distPx - 1.8, distPx + 1.4, cs + 1.0) * exp(-r * r * 1.15);
      if (ds > d0 + .02 && c0 < 1.5) w *= .12;          // hậu cảnh mờ không tràn ngược vào chủ thể đang nét
      acc += texture2D(src, uvS).rgb * w; wsum += w;
    }
    gl_FragColor = linearToOutputTexel(vec4(acc/max(wsum,1e-3), 1.)); }`;
