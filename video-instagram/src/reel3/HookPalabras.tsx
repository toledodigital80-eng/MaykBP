import React from 'react';
import {AbsoluteFill} from 'remotion';
import {Lienzo} from './Lienzo';
import {K, roboto} from './kit';
import {useCurrentFrame} from 'remotion';

const PALABRAS: {p: string; clave?: boolean}[] = [
  {p: '¿Cuántos'},
  {p: 'presupuestos'},
  {p: 'tuyos'},
  {p: 'llevan'},
  {p: '15', clave: true},
  {p: 'días', clave: true},
  {p: 'sin'},
  {p: 'respuesta?'},
];

// Escena 1 (0-2,5 s) · Palabras del hook apareciendo una a una sobre el lienzo
export const HookPalabras: React.FC = () => {
  const frame = useCurrentFrame();
  return (
    <Lienzo>
      <AbsoluteFill style={{justifyContent: 'center', padding: '0 70px', paddingTop: 260}}>
        <div
          style={{
            fontFamily: roboto,
            fontWeight: 900,
            fontSize: 96,
            lineHeight: 1.12,
            textAlign: 'center',
            WebkitTextStroke: `12px ${K.borde}`,
            paintOrder: 'stroke fill',
            textTransform: 'uppercase',
          }}
        >
          {PALABRAS.map((w, i) => (
            <span
              key={i}
              style={{color: w.clave ? K.positivo : K.texto, opacity: frame >= i * 7 ? 1 : 0}}
            >
              {w.p}{' '}
            </span>
          ))}
        </div>
      </AbsoluteFill>
    </Lienzo>
  );
};
