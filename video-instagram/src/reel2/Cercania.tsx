import React from 'react';
import {AbsoluteFill, Interactive} from 'remotion';
import {Rise} from '../anim';
import {C, sans, serif} from '../theme';

// Escena 5 · Objeción típica: "esto es demasiado tecnológico para el campo".
export const Cercania: React.FC = () => {
  return (
    <AbsoluteFill style={{background: C.cream, padding: '0 90px', justifyContent: 'center', fontFamily: sans}}>
      <Rise delay={2}>
        <Interactive.Div
          name="Cercanía línea 1"
          style={{fontFamily: serif, fontSize: 80, color: C.earth, lineHeight: 1.2}}
        >
          La tecnología no sustituye la visita.
        </Interactive.Div>
      </Rise>
      <div style={{height: 50}} />
      <Rise delay={28}>
        <Interactive.Div
          name="Cercanía línea 2"
          style={{fontFamily: serif, fontWeight: 700, fontSize: 104, color: C.olive900, lineHeight: 1.15}}
        >
          Te da tiempo para hacerla.
        </Interactive.Div>
      </Rise>
    </AbsoluteFill>
  );
};
