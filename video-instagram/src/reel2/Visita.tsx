import React from 'react';
import {AbsoluteFill, Interactive} from 'remotion';
import {Rise, Underline} from '../anim';
import {C, sans, serif} from '../theme';

// Escena 3 · El coste real: horas de oficina = visitas que no se hacen.
export const Visita: React.FC = () => {
  return (
    <AbsoluteFill
      style={{background: C.olive950, padding: '420px 90px 220px', justifyContent: 'center', fontFamily: sans}}
    >
      <Rise delay={2}>
        <Interactive.Div
          name="Visita línea 1"
          style={{fontFamily: serif, fontWeight: 900, color: C.olive200, fontSize: 88, lineHeight: 1.2}}
        >
          Cada hora en la oficina
        </Interactive.Div>
      </Rise>
      <div style={{height: 40}} />
      <Rise delay={26}>
        <Interactive.Div
          name="Visita línea 2"
          style={{fontFamily: serif, fontWeight: 900, color: C.cream, fontSize: 104, lineHeight: 1.12}}
        >
          es una finca que no visitas.
        </Interactive.Div>
        <div style={{width: 620, marginTop: 18}}>
          <Underline delay={40} color={C.positivo} />
        </div>
      </Rise>
    </AbsoluteFill>
  );
};
