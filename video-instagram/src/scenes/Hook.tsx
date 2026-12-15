import React from 'react';
import {AbsoluteFill, Interactive} from 'remotion';
import {Rise, Underline} from '../anim';
import {C, sans, serif} from '../theme';

// Escena 1 · Hook (≤3 s): una pérdida que el gerente reconoce.
export const Hook: React.FC = () => {
  return (
    <AbsoluteFill
      style={{background: C.olive900, padding: '420px 90px 220px', justifyContent: 'center', fontFamily: sans}}
    >
      <Rise delay={2}>
        <Interactive.Div
          name="Hook línea 1"
          style={{fontFamily: serif, fontWeight: 900, color: C.cream, fontSize: 104, lineHeight: 1.15}}
        >
          Un agricultor pidió presupuesto.
        </Interactive.Div>
      </Rise>
      <div style={{height: 60}} />
      <Rise delay={30}>
        <Interactive.Div
          name="Hook línea 2"
          style={{fontFamily: serif, fontWeight: 900, color: C.olive200, fontSize: 124, lineHeight: 1.1}}
        >
          Y compró a otro.
        </Interactive.Div>
        <div style={{width: 760, marginTop: 18}}>
          <Underline delay={44} color={C.positivo} />
        </div>
      </Rise>
    </AbsoluteFill>
  );
};
