import React from 'react';
import {AbsoluteFill, Interactive} from 'remotion';
import {Rise} from '../anim';
import {C, sans, serif} from '../theme';

// Escena 6 · Mensaje de fondo de la marca.
export const Mensaje: React.FC = () => {
  return (
    <AbsoluteFill
      style={{background: C.fondo, padding: '420px 90px 220px', justifyContent: 'center', fontFamily: sans}}
    >
      <Rise delay={2}>
        <Interactive.Div
          name="Mensaje línea 1"
          style={{fontFamily: serif, fontWeight: 900, fontSize: 80, color: C.earth, lineHeight: 1.2}}
        >
          No necesitas más publicidad.
        </Interactive.Div>
      </Rise>
      <div style={{height: 50}} />
      <Rise delay={26}>
        <Interactive.Div
          name="Mensaje línea 2"
          style={{fontFamily: serif, fontWeight: 900, fontSize: 100, color: C.olive900, lineHeight: 1.15}}
        >
          Necesitas un mejor sistema comercial.
        </Interactive.Div>
      </Rise>
    </AbsoluteFill>
  );
};
