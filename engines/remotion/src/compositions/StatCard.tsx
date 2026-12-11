// Beat: stat_card — Animated stat readout with benchmark bar and word-synced reveal (WP-R).
import React from 'react';
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from 'remotion';
import { back, clamp, easeOut, expoOut } from '../motion';
import { BaseShotProps, resolveTheme, useBundledFonts } from '../theme';

export const StatCard: React.FC<BaseShotProps> = (props) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const theme = resolveTheme(props.theme);
  useBundledFonts(theme);

  const p = (props.params || {}) as {
    kicker?: string;
    from?: number;
    to?: number;
    value?: number;
    prefix?: string;
    suffix?: string;
    label?: string;
    ratio?: number;
    at?: number;
    transparent?: boolean;
  };

  const prog = frame / Math.max(1, durationInFrames - 1);
  const startF = typeof p.at === 'number' ? Math.round(p.at * Math.max(1, durationInFrames - 1)) : 4;
  const fromVal = Number(p.from ?? 0);
  const toVal = Number(p.to ?? p.value ?? 100);
  const tCount = expoOut(clamp((frame - Math.max(0, startF - 14)) / Math.max(24, durationInFrames * 0.55)));
  const cur = fromVal + (toVal - fromVal) * tCount;
  const isInt = Number.isInteger(toVal) && Number.isInteger(fromVal);
  const formatted = isInt ? Math.round(cur).toLocaleString('en-US') : cur.toFixed(1);

  const cardIn = back(clamp((frame + 3) / 12), 1.3);
  const creep = 0.96 + 0.08 * prog;
  const driftY = Math.sin(prog * Math.PI * 2) * 10;
  const glowX = 35 + 30 * prog;
  const barRatio = clamp(Number(p.ratio ?? 0.78)) * easeOut(clamp((frame + 2) / Math.max(24, durationInFrames * 0.75)));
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
          background: `radial-gradient(circle 520px at ${glowX.toFixed(1)}% 38%, ${theme.accent}38 0%, ${theme.cold}18 45%, transparent 72%)`,
        }}
      />
      <div
        style={{
          position: 'relative',
          width: 840,
          borderRadius: 36,
          padding: '62px 64px',
          background: theme.cardBg,
          border: `2px solid ${theme.cardBorder}`,
          transform: `translateY(${driftY.toFixed(1)}px) scale(${((0.88 + 0.12 * cardIn) * creep).toFixed(4)})`,
          opacity: 0.55 + 0.45 * clamp(frame / 6),
          boxShadow: '0 24px 70px rgba(0,0,0,0.65)',
        }}
      >
        {p.kicker ? (
          <div
            style={{
              fontFamily: `${theme.fontMono}, monospace`,
              fontSize: 28,
              letterSpacing: '0.16em',
              textTransform: 'uppercase',
              color: theme.accent,
              marginBottom: 18,
            }}
          >
            {p.kicker}
          </div>
        ) : null}

        <div
          style={{
            fontSize: 138,
            fontWeight: 900,
            color: theme.ink,
            letterSpacing: '-0.03em',
            lineHeight: 1.0,
          }}
        >
          {p.prefix || ''}
          {formatted}
          <span style={{ color: theme.accent, fontSize: 88, marginLeft: 8 }}>{p.suffix || ''}</span>
        </div>

        {p.label ? (
          <div style={{ fontSize: 40, fontWeight: 400, color: theme.inkMuted, marginTop: 20 }}>
            {p.label}
          </div>
        ) : null}

        <div
          style={{
            marginTop: 38,
            width: '100%',
            height: 16,
            borderRadius: 99,
            background: 'rgba(255,255,255,0.10)',
            overflow: 'hidden',
          }}
        >
          <div
            style={{
              width: `${(barRatio * 100).toFixed(2)}%`,
              height: '100%',
              borderRadius: 99,
              background: `linear-gradient(90deg, ${theme.cold}, ${theme.accent})`,
            }}
          />
        </div>
      </div>
    </AbsoluteFill>
  );
};
