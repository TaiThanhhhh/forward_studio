// PHẦN E7 — Path tracer tuỳ chọn cho shot hero (cờ pathtrace + shot `pathtrace: true`). Logic thuần ở đây (test được
// trong Node với tracer giả + đồng hồ giả); main.js chỉ nối renderer/canvas. Không có module / WebGL2 / quá giờ →
// rơi về render WebGL thường, ghi pathtrace_fallback + pathtrace_reason.

/** Quyết định trước khi render: { on, reason } — on=false kèm lý do khi không thể chạy. */
export function ptPlan(job, caps = {}) {
  if (!job || !job.pathtrace) return { on: false, reason: '' };
  if (job.scene && job.scene !== 'stage') return { on: false, reason: 'scene_not_supported' };
  if (!caps.webgl2) return { on: false, reason: 'no_webgl2' };
  return { on: true, reason: '' };
}

/** Nạp module path tracer (đường dẫn tương đối ROOT). Trả { lib, reason }. */
export async function ptLoad(importer, modPath) {
  try {
    const lib = await importer(modPath);
    if (!lib || typeof lib.WebGLPathTracer !== 'function') return { lib: null, reason: 'module_api' };
    return { lib, reason: '' };
  } catch (e) {
    return { lib: null, reason: `module_missing: ${String((e && e.message) || e).slice(0, 120)}` };
  }
}

/**
 * Chạy tối đa `samples` mẫu, dừng khi quá `timeoutSec` (đo bằng now() mili-giây).
 * Trả { ok, done, sec, reason } — ok=false khi quá giờ hoặc lỗi (caller rơi về render thường).
 */
export function ptRun(tracer, { samples = 16, timeoutSec = 8, now = () => Date.now() } = {}) {
  const t0 = now();
  let done = 0;
  try {
    for (; done < samples; done++) {
      tracer.renderSample();
      if ((now() - t0) / 1000 > timeoutSec) {
        return { ok: false, done: done + 1, sec: (now() - t0) / 1000, reason: `timeout>${timeoutSec}s` };
      }
    }
  } catch (e) {
    return { ok: false, done, sec: (now() - t0) / 1000, reason: `error: ${String((e && e.message) || e).slice(0, 120)}` };
  }
  return { ok: true, done, sec: (now() - t0) / 1000, reason: '' };
}

/** Trạng thái thống kê → window.renderStats (gộp ở coderender.merge_render_stats). */
export function ptStats(PT) {
  const out = { pathtrace_frames: PT.frames, pathtrace_sec: +PT.sec.toFixed(3) };
  if (PT.fallback) { out.pathtrace_fallback = true; out.pathtrace_reason = PT.reason; }
  return out;
}
