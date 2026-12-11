// Theme tokens generated from styles/<id>.json by engines/remotion/__init__.py.
// Zero hardcoded style colors in components; local bundled fonts loaded via delayRender.
import { useEffect, useState } from 'react';
import { continueRender, delayRender, staticFile } from 'remotion';

export interface RemotionTheme {
  styleId: string;
  bg: string;
  ink: string;
  inkMuted: string;
  accent: string;
  hot: string;
  cold: string;
  cardBg: string;
  cardBorder: string;
  fontMain: string;
  fontMono: string;
  fontMainFile: string;
  fontMonoFile: string;
  easeFamily: string;
  transparent?: boolean;
}

export const DEFAULT_THEME: RemotionTheme = {
  styleId: 'cinema3d-night',
  bg: '#05070B',
  ink: '#F4F6FA',
  inkMuted: '#AEB6C4',
  accent: '#F2A33A',
  hot: '#E8523A',
  cold: '#72B8FF',
  cardBg: 'rgba(18, 22, 32, 0.92)',
  cardBorder: 'rgba(242, 163, 58, 0.42)',
  fontMain: 'ForwardMain',
  fontMono: 'ForwardMono',
  fontMainFile: 'Montserrat-Variable.ttf',
  fontMonoFile: 'RobotoMono-Variable.ttf',
  easeFamily: 'easeOut',
  transparent: false,
};

export interface BaseShotProps {
  frames?: number;
  fps?: number;
  width?: number;
  height?: number;
  theme?: Partial<RemotionTheme>;
  params?: Record<string, unknown>;
}

export function resolveTheme(raw?: Partial<RemotionTheme>): RemotionTheme {
  return { ...DEFAULT_THEME, ...(raw || {}) };
}

/** Wait for local bundled fonts in public/fonts/ via delayRender (never network fonts). */
export function useBundledFonts(theme: RemotionTheme): boolean {
  const [ready, setReady] = useState(false);
  useEffect(() => {
    const handle = delayRender(`load-fonts-${theme.fontMainFile}`);
    const loadOne = async (family: string, file: string) => {
      try {
        const url = staticFile(`fonts/${file}`);
        const face = new FontFace(family, `url(${url})`, {
          weight: file.includes('Variable') ? '100 900' : '400 700',
        });
        await face.load();
        document.fonts.add(face);
      } catch {
        // Fallback silently to system sans/mono if font file unavailable in unit preview
      }
    };
    Promise.all([
      loadOne(theme.fontMain, theme.fontMainFile),
      loadOne(theme.fontMono, theme.fontMonoFile),
    ]).finally(() => {
      setReady(true);
      continueRender(handle);
    });
  }, [theme.fontMain, theme.fontMainFile, theme.fontMono, theme.fontMonoFile]);
  return ready;
}
