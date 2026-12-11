// Three Motion Recipe Cards ported conceptually from Vincentwei1021/video-shotcraft
// (Apache-2.0, commit 24243efc76d8 — Light & Emphasis: sheen-sweep, spotlight-hero-card;
// Camera: depth-layer-moves). Rewritten cleanly in TypeScript with style tokens & lib/motion easings.
import React from 'react';
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from 'remotion';
import { clamp, easeOut, lerp, sine } from '../motion';
import { BaseShotProps, resolveTheme, useBundledFonts } from '../theme';

/** 1. recipe_sheen_sweep — linear grazing specular sheen sweeps across hero headline once on keyword. */
export const RecipeSheenSweep: React.FC<BaseShotProps> = (props) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const theme = resolveTheme(props.theme);
  useBundledFonts(theme);

  const p = (props.params || {}) as {
    title?: string;
    sub?: string;
    at?: number;
    transparent?: boolean;
  };
  const fSweep = typeof p.at === 'number' ? Math.round(p.at * Math.max(1, durationInFrames - 1)) : Math.round(durationInFrames * 0.25);
  const sweep = clamp((frame - fSweep) / 22);
  const sheenX = lerp(-40, 140, sweep);
  const enter = easeOut(clamp(frame / 10));
  const bg = p.transparent || theme.transparent ? 'transparent' : theme.bg;

  return (
    <AbsoluteFill
      style={{
        backgroundColor: bg,
        fontFamily: `${theme.fontMain}, sans-serif`,
        justifyContent: 'center',
        alignItems: 'center',
        paddingBottom: 340,
      }}
    >
      <div
        style={{
          position: 'relative',
          overflow: 'hidden',
          width: 840,
          padding: '64px 60px',
          borderRadius: 34,
          background: theme.cardBg,
          border: `2px solid ${theme.cardBorder}`,
          opacity: enter,
          transform: `translateY(${((1 - enter) * 28).toFixed(1)}px)`,
        }}
      >
        <div
          style={{
            position: 'absolute',
            inset: 0,
            pointerEvents: 'none',
            background: `linear-gradient(112deg, transparent ${sheenX - 18}%, rgba(255,255,255,0.28) ${sheenX}%, transparent ${sheenX + 18}%)`,
            opacity: sweep > 0 && sweep < 1 ? 1 : 0,
          }}
        />
        <div style={{ fontSize: 78, fontWeight: 800, color: theme.ink, lineHeight: 1.08 }}>
          {p.title || 'High pressure.'}
        </div>
        {p.sub ? (
          <div style={{ fontSize: 36, fontWeight: 400, color: theme.inkMuted, marginTop: 20 }}>{p.sub}</div>
        ) : null}
      </div>
    </AbsoluteFill>
  );
};

/** 2. recipe_spotlight_hero — sweeping studio spotlight isolates a single focal card on black void. */
export const RecipeSpotlightHero: React.FC<BaseShotProps> = (props) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const theme = resolveTheme(props.theme);
  useBundledFonts(theme);

  const p = (props.params || {}) as {
    kicker?: string;
    title?: string;
    metric?: string;
    at?: number;
    transparent?: boolean;
  };
  const fPeak = typeof p.at === 'number' ? Math.round(p.at * Math.max(1, durationInFrames - 1)) : Math.round(durationInFrames * 0.22);
  const spotT = sine(clamp((frame - fPeak + 8) / 24));
  const cx = lerp(24, 50, spotT);
  const bg = p.transparent || theme.transparent ? 'transparent' : theme.bg;

  return (
    <AbsoluteFill
      style={{
        backgroundColor: bg,
        fontFamily: `${theme.fontMain}, sans-serif`,
        justifyContent: 'center',
        alignItems: 'center',
        paddingBottom: 340,
      }}
    >
      <div
        style={{
          position: 'absolute',
          inset: 0,
          background: `radial-gradient(circle 460px at ${cx.toFixed(1)}% 38%, ${theme.accent}33 0%, transparent 72%)`,
          opacity: 0.35 + 0.65 * spotT,
        }}
      />
      <div style={{ position: 'relative', textAlign: 'center', maxWidth: 860, padding: '0 48px' }}>
        {p.kicker ? (
          <div
            style={{
              fontFamily: `${theme.fontMono}, monospace`,
              fontSize: 28,
              letterSpacing: '0.18em',
              textTransform: 'uppercase',
              color: theme.accent,
              opacity: easeOut(clamp(frame / 10)),
              marginBottom: 18,
            }}
          >
            {p.kicker}
          </div>
        ) : null}
        <div
          style={{
            fontSize: 96,
            fontWeight: 800,
            color: theme.ink,
            opacity: 0.35 + 0.65 * spotT,
            transform: `scale(${lerp(0.92, 1.0, spotT).toFixed(4)})`,
            lineHeight: 1.06,
          }}
        >
          {p.title || 'One focal point'}
        </div>
        {p.metric ? (
          <div style={{ fontSize: 44, fontWeight: 500, color: theme.cold, marginTop: 22, opacity: spotT }}>
            {p.metric}
          </div>
        ) : null}
      </div>
    </AbsoluteFill>
  );
};

/** 3. recipe_depth_layers — multi-plane 2.5D parallax stack separating far/mid/near layers on keyword. */
export const RecipeDepthLayers: React.FC<BaseShotProps> = (props) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const theme = resolveTheme(props.theme);
  useBundledFonts(theme);

  const p = (props.params || {}) as {
    layers?: { title: string; tag?: string; role?: 'far' | 'mid' | 'near' }[];
    at?: number;
    transparent?: boolean;
  };
  const items =
    Array.isArray(p.layers) && p.layers.length
      ? p.layers.slice(0, 3)
      : [
          { title: 'Steel mold wall', tag: 'OUTER', role: 'far' as const },
          { title: 'Microscopic vent', tag: 'ESCAPE', role: 'mid' as const },
          { title: 'Soft rubber strand', tag: 'RESULT', role: 'near' as const },
        ];
  const prog = frame / Math.max(1, durationInFrames - 1);
  const fSplit = typeof p.at === 'number' ? Math.round(p.at * Math.max(1, durationInFrames - 1)) : Math.round(durationInFrames * 0.25);
  const split = sine(clamp((frame - Math.max(0, fSplit - 8)) / 24));
  const rotY = lerp(-8, 8, prog);
  const bg = p.transparent || theme.transparent ? 'transparent' : theme.bg;

  return (
    <AbsoluteFill
      style={{
        backgroundColor: bg,
        fontFamily: `${theme.fontMain}, sans-serif`,
        justifyContent: 'center',
        alignItems: 'center',
        paddingBottom: 300,
        perspective: 1200,
      }}
    >
      <div
        style={{
          position: 'absolute',
          inset: 0,
          background: `radial-gradient(circle 500px at ${(38 + 24 * prog).toFixed(1)}% 42%, ${theme.cold}33 0%, ${theme.accent}1a 45%, transparent 72%)`,
        }}
      />
      <div
        style={{
          position: 'relative',
          width: 780,
          height: 640,
          transformStyle: 'preserve-3d',
          transform: `rotateY(${rotY.toFixed(2)}deg) scale(${lerp(0.95, 1.05, prog).toFixed(4)})`,
        }}
      >
        {items.map((item, idx) => {
          const rank = idx - (items.length - 1) / 2;
          const yOff = rank * lerp(136, 186, split) + Math.sin(prog * Math.PI * 2 + idx) * 8;
          const zOff = rank * lerp(14, 82, split);
          const enter = 0.55 + 0.45 * easeOut(clamp((frame - idx * 3) / 10));
          const borderCol = idx === 2 ? theme.accent : idx === 1 ? theme.cold : theme.cardBorder;
          return (
            <div
              key={idx}
              style={{
                position: 'absolute',
                left: 0,
                right: 0,
                top: 230,
                padding: '32px 42px',
                borderRadius: 26,
                background: theme.cardBg,
                border: `2px solid ${borderCol}`,
                opacity: enter,
                transform: `translateY(${yOff.toFixed(1)}px) translateZ(${zOff.toFixed(1)}px) rotateX(${(10 * split).toFixed(1)}deg)`,
                boxShadow: '0 18px 46px rgba(0,0,0,0.6)',
                display: 'flex',
                justifyContent: 'space-between',
                alignItems: 'center',
              }}
            >
              <div style={{ fontSize: 44, fontWeight: 700, color: theme.ink }}>{item.title}</div>
              {item.tag ? (
                <div
                  style={{
                    fontFamily: `${theme.fontMono}, monospace`,
                    fontSize: 24,
                    fontWeight: 700,
                    color: borderCol,
                    letterSpacing: '0.12em',
                  }}
                >
                  {item.tag}
                </div>
              ) : null}
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};
