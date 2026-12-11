import React from 'react';
import { Composition } from 'remotion';
import { KineticWords } from './compositions/KineticWords';
import { Lift3D } from './compositions/Lift3D';
import {
  RecipeDepthLayers,
  RecipeSheenSweep,
  RecipeSpotlightHero,
} from './compositions/MotionRecipes';
import { StatCard } from './compositions/StatCard';
import { BaseShotProps } from './theme';

const calcMeta = ({ props }: { props: BaseShotProps }) => ({
  durationInFrames: Math.max(1, Math.round(Number(props.frames) || 90)),
  fps: Math.max(1, Math.round(Number(props.fps) || 30)),
  width: Math.max(64, Math.round(Number(props.width) || 1080)),
  height: Math.max(64, Math.round(Number(props.height) || 1920)),
});

export const RemotionRoot: React.FC = () => (
  <>
    <Composition
      id="kinetic-words"
      component={KineticWords}
      durationInFrames={90}
      fps={30}
      width={1080}
      height={1920}
      calculateMetadata={calcMeta}
      defaultProps={{ frames: 90, fps: 30, width: 1080, height: 1920, params: {} }}
    />
    <Composition
      id="lift3d"
      component={Lift3D}
      durationInFrames={90}
      fps={30}
      width={1080}
      height={1920}
      calculateMetadata={calcMeta}
      defaultProps={{ frames: 90, fps: 30, width: 1080, height: 1920, params: {} }}
    />
    <Composition
      id="stat-card"
      component={StatCard}
      durationInFrames={90}
      fps={30}
      width={1080}
      height={1920}
      calculateMetadata={calcMeta}
      defaultProps={{ frames: 90, fps: 30, width: 1080, height: 1920, params: {} }}
    />
    <Composition
      id="recipe-sheen-sweep"
      component={RecipeSheenSweep}
      durationInFrames={90}
      fps={30}
      width={1080}
      height={1920}
      calculateMetadata={calcMeta}
      defaultProps={{ frames: 90, fps: 30, width: 1080, height: 1920, params: {} }}
    />
    <Composition
      id="recipe-spotlight-hero"
      component={RecipeSpotlightHero}
      durationInFrames={90}
      fps={30}
      width={1080}
      height={1920}
      calculateMetadata={calcMeta}
      defaultProps={{ frames: 90, fps: 30, width: 1080, height: 1920, params: {} }}
    />
    <Composition
      id="recipe-depth-layers"
      component={RecipeDepthLayers}
      durationInFrames={90}
      fps={30}
      width={1080}
      height={1920}
      calculateMetadata={calcMeta}
      defaultProps={{ frames: 90, fps: 30, width: 1080, height: 1920, params: {} }}
    />
  </>
);
