import React from 'react';
import {interpolate, spring, useCurrentFrame, useVideoConfig, Easing} from 'remotion';

/** Aparece desde abajo con fundido, empezando en `delay` frames. */
export const Rise: React.FC<{delay?: number; distance?: number; children: React.ReactNode}> = ({
  delay = 0,
  distance = 40,
  children,
}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const p = spring({frame: frame - delay, fps, config: {damping: 200}});
  return (
    <div style={{opacity: p, transform: `translateY(${(1 - p) * distance}px)`}}>{children}</div>
  );
};

/** Escala con rebote suave. */
export const Pop: React.FC<{delay?: number; children: React.ReactNode}> = ({delay = 0, children}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const p = spring({frame: frame - delay, fps, config: {damping: 14, stiffness: 160}});
  return (
    <div style={{opacity: Math.min(1, p * 1.5), transform: `scale(${0.6 + 0.4 * p})`}}>{children}</div>
  );
};

/** Subrayado que se dibuja de izquierda a derecha. */
export const Underline: React.FC<{delay?: number; color: string; height?: number}> = ({
  delay = 0,
  color,
  height = 14,
}) => {
  const frame = useCurrentFrame();
  const w = interpolate(frame, [delay, delay + 18], [0, 100], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
    easing: Easing.out(Easing.cubic),
  });
  return <div style={{height, width: `${w}%`, background: color, borderRadius: height / 2}} />;
};
