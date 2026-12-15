import React from 'react';
import {AbsoluteFill, Interactive} from 'remotion';
import {Pop, Rise} from '../anim';
import {C, sans, serif} from '../theme';

const Card: React.FC<{canal: string; texto: string; color: string}> = ({canal, texto, color}) => (
  <div
    style={{
      background: 'white',
      borderRadius: 32,
      padding: '34px 40px',
      boxShadow: '0 18px 40px rgba(26,28,24,0.12)',
      borderLeft: `14px solid ${color}`,
    }}
  >
    <div style={{fontSize: 34, fontWeight: 700, color, letterSpacing: 2, textTransform: 'uppercase'}}>
      {canal}
    </div>
    <div style={{fontSize: 50, color: C.ink, marginTop: 10, fontWeight: 600}}>{texto}</div>
  </div>
);

// Escena 2 · El escenario: consultas que llegan por todas partes.
export const Consultas: React.FC = () => {
  return (
    <AbsoluteFill
      style={{background: C.fondo, padding: '420px 90px 220px', justifyContent: 'center', fontFamily: sans, gap: 34}}
    >
      <Pop delay={4}>
        <Card canal="WhatsApp" texto="¿Precio del tractor que vi en la feria?" color={C.olive700} />
      </Pop>
      <Pop delay={16}>
        <Card canal="Correo" texto="Presupuesto de riego para 10 ha" color={C.earth} />
      </Pop>
      <Pop delay={28}>
        <Card canal="Teléfono" texto="Llamada perdida · cooperativa" color={C.alert} />
      </Pop>
      <div style={{height: 40}} />
      <Rise delay={50}>
        <Interactive.Div
          name="Titular consultas"
          style={{fontFamily: serif, fontWeight: 900, fontSize: 88, color: C.ink, lineHeight: 1.15}}
        >
          Consultas por todas partes.
        </Interactive.Div>
      </Rise>
      <Rise delay={70}>
        <Interactive.Div name="Subtítulo consultas" style={{fontSize: 52, color: C.earth, lineHeight: 1.3}}>
          Y ningún sitio donde ver cuáles siguen abiertas.
        </Interactive.Div>
      </Rise>
    </AbsoluteFill>
  );
};
