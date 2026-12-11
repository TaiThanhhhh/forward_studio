// Beat: kinetic_words — Word-synced weight-split kinetic typography (WP-R).
// Every word reveals on its exact resolved frame (from wordsync.py), strictly above bottom 30% captions zone.
import React from 'react';
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from 'remotion';
import { back, clamp, easeByName, easeOut } from '../motion';
import { BaseShotProps, resolveTheme, useBundledFonts } from '../theme';

export interface WordToken {
  text: string;
  weight?: 'thin' | 'light' | 'regular' | 'medium' | 'semibold' | 'bold' | 'black' | 'accent';
  frame?: number;
  u?: number;
  color?: string;
  pop?: boolean;
}

export const KineticWords: React.FC<BaseShotProps> = (props) => {
  const frame = useCurrentFrame();
  const { durationInFrames, height } = useVideoConfig();
  const theme = resolveTheme(props.theme);
  useBundledFonts(theme);

  const p = (props.params || {}) as {
    words?: WordToken[];
    weight_split?: [string, string][];
    kicker?: string;
    sub?: string;
    y?: number;
    size?: number;
    transparent?: boolean;
  };

  let tokens: WordToken[] = Array.isArray(p.words) ? p.words : [];
  if (!tokens.length && Array.isArray(p.weight_split)) {
    tokens = p.weight_split.map(([text, weight], i) => ({
      text,
      weight: (weight as WordToken['weight']) || 'regular',
      frame: Math.round(6 + i * 10),
    }));
  }
  if (!tokens.length) {
    tokens = [
      { text: 'that', weight: 'light', frame: 4 },
      { text: 'escaped.', weight: 'bold', frame: 14, pop: true },
    ];
  }

  const prog = frame / Math.max(1, durationInFrames - 1);
  const easeFn = easeByName(theme.easeFamily);
  const bg = p.transparent || theme.transparent ? 'transparent' : theme.bg;
  // Keep typography safely inside upper/middle stage (outside bottom 30% captions zone)
  const topPct = clamp(typeof p.y === 'number' ? p.y : 0.36, 0.14, 0.62);
  const fontSize = Math.round(typeof p.size === 'number' ? p.size : 88);

  const weightNum = (w?: string): number => {
    switch ((w || 'regular').toLowerCase()) {
      case 'thin': return 200;
      case 'light': return 300;
      case 'regular': return 400;
      case 'medium': return 500;
      case 'semibold': return 600;
      case 'bold':
      case 'accent': return 700;
      case 'black': return 900;
      default: return 500;
    }
  };

  const kickerAlpha = p.kicker ? 0.5 + 0.5 * easeOut(clamp(frame / 10)) : 0;
  const subAlpha = p.sub ? easeOut(clamp((frame - 10) / 10)) : 0;

  return (
    <AbsoluteFill
      style={{
        backgroundColor: bg,
        fontFamily: `${theme.fontMain}, sans-serif`,
        justifyContent: 'flex-start',
        alignItems: 'center',
        paddingTop: Math.round(height * topPct),
        paddingLeft: 84,
        paddingRight: 84,
      }}
    >
      {!(p.transparent || theme.transparent) ? (
        <div
          style={{
            position: 'absolute',
            inset: 0,
            background: `radial-gradient(circle 520px at ${(40 + 20 * prog).toFixed(1)}% 38%, ${theme.accent}2e 0%, ${theme.cold}14 48%, transparent 72%)`,
          }}
        />
      ) : null}
      {p.kicker ? (
        <div
          style={{
            fontFamily: `${theme.fontMono}, monospace`,
            fontSize: 30,
            letterSpacing: '0.18em',
            textTransform: 'uppercase',
            color: theme.accent,
            opacity: kickerAlpha,
            transform: `translateY(${(1 - kickerAlpha) * 14}px)`,
            marginBottom: 24,
          }}
        >
          {p.kicker}
        </div>
      ) : null}

      <div
        style={{
          display: 'flex',
          flexWrap: 'wrap',
          justifyContent: 'center',
          alignItems: 'baseline',
          columnGap: Math.round(fontSize * 0.28),
          rowGap: Math.round(fontSize * 0.18),
          textAlign: 'center',
          maxWidth: 912,
        }}
      >
        {tokens.map((tok, i) => {
          const fStart =
            typeof tok.frame === 'number'
              ? tok.frame
              : typeof tok.u === 'number'
                ? Math.round(tok.u * Math.max(1, durationInFrames - 1))
                : i * 8;
          const dt = frame - fStart;
          const t = clamp(dt / 7);
          const alpha = dt < 0 ? 0 : easeFn(t);
          const yOff = (1 - easeOut(t)) * 24;
          const isBold = tok.weight === 'bold' || tok.weight === 'black' || tok.weight === 'accent';
          const sc = tok.pop || isBold ? 0.88 + 0.12 * back(clamp(dt / 9), 1.4) : 0.96 + 0.04 * easeOut(t);
          const col =
            tok.color ||
            (tok.weight === 'accent'
              ? theme.accent
              : tok.weight === 'light' || tok.weight === 'thin'
                ? theme.inkMuted
                : theme.ink);

          return (
            <span
              key={`${tok.text}-${i}`}
              style={{
                display: 'inline-block',
                fontSize,
                fontWeight: weightNum(tok.weight),
                color: col,
                opacity: alpha,
                transform: `translateY(${yOff.toFixed(2)}px) scale(${sc.toFixed(4)})`,
                textShadow: isBold ? '0 6px 26px rgba(0,0,0,0.65)' : '0 3px 14px rgba(0,0,0,0.45)',
                letterSpacing: isBold ? '-0.02em' : '0.01em',
                lineHeight: 1.12,
              }}
            >
              {tok.text}
            </span>
          );
        })}
      </div>

      {p.sub ? (
        <div
          style={{
            marginTop: 34,
            fontSize: 38,
            fontWeight: 400,
            color: theme.inkMuted,
            opacity: subAlpha,
            transform: `translateY(${(1 - subAlpha) * 16}px)`,
            textAlign: 'center',
            maxWidth: 820,
          }}
        >
          {p.sub}
        </div>
      ) : null}
    </AbsoluteFill>
  );
};
