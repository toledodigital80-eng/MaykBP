import React from 'react';
import {AbsoluteFill, interpolate, useCurrentFrame, useVideoConfig} from 'remotion';
import {K} from './kit';

// "Cielo liso como lienzo" con zoom lento 1.00→1.08 (kit: ritmo.zoom_lento)
export const Lienzo: React.FC<{children?: React.ReactNode}> = ({children}) => {
  const frame = useCurrentFrame();
  const {durationInFrames} = useVideoConfig();
  const z = interpolate(frame, [0, durationInFrames], [1, 1.08]);
  return (
    <AbsoluteFill>
      <AbsoluteFill
        style={{
          transform: `scale(${z})`,
          background: `linear-gradient(180deg, ${K.principal} 0%, #6A9FBB 55%, ${K.claro} 100%)`,
        }}
      />
      {children}
    </AbsoluteFill>
  );
};
