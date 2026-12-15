import React from 'react';
import {AbsoluteFill, Interactive} from 'remotion';
import {Rise, Underline} from '../anim';
import {C, sans, serif} from '../theme';

// Escena 4 · El giro: el problema no es vender, es el seguimiento.
export const Giro: React.FC = () => {
  return (
    <AbsoluteFill
      style={{background: C.olive950, padding: '420px 90px 220px', justifyContent: 'center', fontFamily: sans}}
    >
      <Rise delay={2}>
        <Interactive.Div
          name="Giro línea 1"
          style={{fontFamily: serif, fontWeight: 900, color: C.olive200, fontSize: 92, lineHeight: 1.2}}
        >
          No perdiste la venta.
        </Interactive.Div>
      </Rise>
      <div style={{height: 50}} />
      <Rise delay={28}>
        <Interactive.Div
          name="Giro línea 2"
          style={{fontFamily: serif, fontWeight: 900, color: C.cream, fontSize: 112, lineHeight: 1.12}}
        >
          Nadie volvió a llamar.
        </Interactive.Div>
        <div style={{width: 640, marginTop: 18}}>
          <Underline delay={42} color={C.positivo} />
        </div>
      </Rise>
    </AbsoluteFill>
  );
};
