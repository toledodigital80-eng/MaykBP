import React from 'react';
import {AbsoluteFill, Interactive} from 'remotion';
import {Rise, Underline} from '../anim';
import {C, sans, serif} from '../theme';

// Escena 1 · Hook: el mejor comercial, atrapado en la oficina.
export const Hook2: React.FC = () => {
  return (
    <AbsoluteFill
      style={{background: C.olive900, padding: '420px 90px 220px', justifyContent: 'center', fontFamily: sans}}
    >
      <Rise delay={2}>
        <Interactive.Div
          name="Hook línea 1"
          style={{fontFamily: serif, fontWeight: 900, color: C.cream, fontSize: 104, lineHeight: 1.15}}
        >
          Tu mejor comercial no está vendiendo.
        </Interactive.Div>
      </Rise>
      <div style={{height: 60}} />
      <Rise delay={32}>
        <Interactive.Div
          name="Hook línea 2"
          style={{fontFamily: serif, fontWeight: 900, color: C.olive200, fontSize: 112, lineHeight: 1.12}}
        >
          Está pasando datos a un Excel.
        </Interactive.Div>
        <div style={{width: 700, marginTop: 18}}>
          <Underline delay={46} color={C.positivo} />
        </div>
      </Rise>
    </AbsoluteFill>
  );
};
