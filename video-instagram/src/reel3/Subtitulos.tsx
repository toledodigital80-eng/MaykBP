import React from 'react';
import {AbsoluteFill, interpolate, useCurrentFrame} from 'remotion';
import {K, roboto} from './kit';

export type Bloque = {texto: string; desde: number; tipo?: 'clave' | 'alerta'};

// Subtítulos palabra a palabra (1-3 palabras), y = 62 %, 74 px, borde 6 px, pop 0.85→1 en 4 frames
export const Subtitulos: React.FC<{bloques: Bloque[]; hasta: number}> = ({bloques, hasta}) => {
  const frame = useCurrentFrame();
  let i = -1;
  bloques.forEach((x, j) => {
    if (x.desde <= frame) i = j;
  });
  if (i < 0) return null;
  const b = bloques[i];
  const fin = i + 1 < bloques.length ? bloques[i + 1].desde : hasta;
  if (frame >= fin) return null;
  const s = interpolate(frame - b.desde, [0, 4], [0.85, 1], {extrapolateRight: 'clamp'});
  const color = b.tipo === 'clave' ? K.positivo : b.tipo === 'alerta' ? K.alerta : K.texto;
  return (
    <AbsoluteFill style={{pointerEvents: 'none'}}>
      <div
        style={{
          position: 'absolute',
          top: 1190,
          left: 60,
          right: 60,
          textAlign: 'center',
          transform: `translateY(-50%) scale(${s})`,
          fontFamily: roboto,
          fontWeight: 900,
          fontSize: 74,
          lineHeight: 1.1,
          color,
          WebkitTextStroke: `12px ${K.borde}`,
          paintOrder: 'stroke fill',
          textTransform: 'uppercase',
        }}
      >
        {b.texto}
      </div>
    </AbsoluteFill>
  );
};
