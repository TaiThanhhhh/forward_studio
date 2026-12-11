// Beat: lift3d — 2.5D / CSS-3D perspective card lift, tilt, and layer separation on keyword (WP-R).
// Recreates the signature "flat UI/diagram lifts off the plane in 3D right on the spoken keyword" moment.
import React from 'react';
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from 'remotion';
import { back, clamp, easeOut, lerp, sine } from '../motion';
import { BaseShotProps, resolveTheme, useBundledFonts } from '../theme';

export const Lift3D: React.FC<BaseShotProps> = (props) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const theme = resolveTheme(props.theme);
  useBundledFonts(theme);

  const p = (props.params || {}) as {
    title?: string;
    highlight?: string;
    sub?: string;
    badge?: string;
    at?: number;
    at_frame?: number;
    layers?: string[];
    transparent?: boolean;
  };

  const liftFrame =
    typeof p.at_frame === 'number'
      ? p.at_frame
      : typeof p.at === 'number'
        ? Math.round(p.at * Math.max(1, durationInFrames - 1))
        : Math.round(durationInFrames * 0.28);

  const prog = frame / Math.max(1, durationInFrames - 1);
  const enterT = 0.45 + 0.55 * easeOut(clamp(frame / 10));
  const liftT = sine(clamp((frame - liftFrame) / 18));
  const popT = back(clamp((frame - liftFrame) / 14), 1.35);
  const driftX = Math.sin(prog * Math.PI * 2) * 5.5;
  const driftY = Math.cos(prog * Math.PI * 1.5) * 3.8;
  const creepScale = lerp(0.95, 1.055, prog);
  const sheenPos = lerp(-30, 130, (prog * 1.4) % 1);

  const rotX = lerp(4, 22, liftT) + driftY * 0.4;
  const rotY = lerp(-4, -14, liftT) + driftX;
  const rotZ = lerp(-0.5, 2.5, liftT);
  const liftZ = lerp(12, 95, liftT);
  const bg = p.transparent || theme.transparent ? 'transparent' : theme.bg;
  const layers = Array.isArray(p.layers) && p.layers.length ? p.layers.slice(0, 3) : [];

  return (
    <AbsoluteFill
      style={{
        backgroundColor: bg,
        fontFamily: `${theme.fontMain}, sans-serif`,
        justifyContent: 'center',
        alignItems: 'center',
        paddingBottom: 320, // Keep clear of bottom 30% captions zone
        perspective: 1400,
      }}
    >
      {/* Subtle rim glow behind lifted plane (continuous drift prevents static-frame freeze) */}
      <div
        style={{
          position: 'absolute',
          width: 820,
          height: 580,
          borderRadius: 48,
          background: `radial-gradient(circle, ${theme.accent}55 0%, ${theme.cold}22 45%, transparent 72%)`,
          opacity: 0.42 + 0.45 * liftT,
          transform: `translate(${(driftX * 14).toFixed(1)}px, ${(lerp(-140, -90, liftT) + driftY * 8).toFixed(1)}px) scale(${lerp(0.92, 1.18, prog).toFixed(4)})`,
          filter: 'blur(38px)',
        }}
      />

      {/* 3D transforming stack */}
      <div
        style={{
          position: 'relative',
          width: 820,
          transformStyle: 'preserve-3d',
          opacity: enterT,
          transform: `rotateX(${rotX.toFixed(2)}deg) rotateY(${rotY.toFixed(2)}deg) rotateZ(${rotZ.toFixed(2)}deg) translateZ(${liftZ.toFixed(1)}px) scale(${creepScale.toFixed(4)})`,
        }}
      >
        {/* Back depth shadow plate */}
        <div
          style={{
            position: 'absolute',
            inset: 0,
            borderRadius: 34,
            background: 'rgba(0,0,0,0.68)',
            border: `2px solid ${theme.cold}44`,
            transform: `translateZ(${(-46 * liftT).toFixed(1)}px) translateY(${(26 * liftT).toFixed(1)}px)`,
            filter: `blur(${(10 * liftT).toFixed(1)}px)`,
          }}
        />

        {/* Main lifted hero card */}
        <div
          style={{
            position: 'relative',
            overflow: 'hidden',
            borderRadius: 34,
            padding: '54px 58px',
            background: `linear-gradient(125deg, rgba(22,28,42,0.96) 0%, rgba(12,16,26,0.96) 100%)`,
            border: `2px solid ${theme.cardBorder}`,
            boxShadow: `0 ${Math.round(20 + 44 * liftT)}px ${Math.round(40 + 50 * liftT)}px rgba(0,0,0,0.72)`,
            transformStyle: 'preserve-3d',
          }}
        >
          <div
            style={{
              position: 'absolute',
              inset: 0,
              pointerEvents: 'none',
              background: `linear-gradient(112deg, transparent ${sheenPos - 18}%, rgba(255,255,255,0.09) ${sheenPos}%, transparent ${sheenPos + 18}%)`,
            }}
          />
          {p.badge ? (
            <div
              style={{
                display: 'inline-block',
                fontFamily: `${theme.fontMono}, monospace`,
                fontSize: 28,
                fontWeight: 700,
                letterSpacing: '0.14em',
                textTransform: 'uppercase',
                color: theme.bg,
                backgroundColor: theme.accent,
                padding: '8px 20px',
                borderRadius: 10,
                marginBottom: 24,
                transform: `translateZ(${(28 * liftT).toFixed(1)}px)`,
              }}
            >
              {p.badge}
            </div>
          ) : null}

          <div
            style={{
              fontSize: 56,
              fontWeight: 300,
              color: theme.inkMuted,
              lineHeight: 1.15,
              transform: `translateZ(${(24 * liftT).toFixed(1)}px)`,
            }}
          >
            {p.title || 'Not for grip —'}
          </div>

          <div
            style={{
              fontSize: 82,
              fontWeight: 800,
              color: theme.ink,
              marginTop: 12,
              lineHeight: 1.08,
              letterSpacing: '-0.02em',
              transform: `translateZ(${(64 * liftT).toFixed(1)}px) scale(${lerp(1.0, 1.04, clamp(popT)).toFixed(4)})`,
              textShadow: `0 10px 30px rgba(0,0,0,0.6)`,
            }}
          >
            {p.highlight || 'vent escape.'}
          </div>

          {p.sub ? (
            <div
              style={{
                fontSize: 34,
                fontWeight: 400,
                color: theme.inkMuted,
                marginTop: 22,
                transform: `translateZ(${(18 * liftT).toFixed(1)}px)`,
              }}
            >
              {p.sub}
            </div>
          ) : null}

          {layers.length ? (
            <div
              style={{
                display: 'flex',
                gap: 16,
                marginTop: 32,
                transform: `translateZ(${(44 * liftT).toFixed(1)}px)`,
              }}
            >
              {layers.map((lb, idx) => (
                <div
                  key={idx}
                  style={{
                    flex: 1,
                    padding: '14px 18px',
                    borderRadius: 14,
                    background: 'rgba(255,255,255,0.06)',
                    border: `1px solid ${idx === 1 ? theme.accent : theme.cold}66`,
                    fontSize: 26,
                    fontWeight: 600,
                    color: theme.ink,
                    textAlign: 'center',
                  }}
                >
                  {lb}
                </div>
              ))}
            </div>
          ) : null}
        </div>
      </div>
    </AbsoluteFill>
  );
};
