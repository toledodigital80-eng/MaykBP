import React from 'react';
import {AbsoluteFill, Interactive} from 'remotion';
import {Pop, Rise} from '../anim';
import {C, sans, serif} from '../theme';

const Paso: React.FC<{n: number; titulo: string; detalle: string}> = ({n, titulo, detalle}) => (
  <div style={{display: 'flex', gap: 36, alignItems: 'flex-start'}}>
    <div
      style={{
        flex: '0 0 96px',
        height: 96,
        borderRadius: 48,
        background: C.olive700,
        color: C.cream,
        fontSize: 52,
        fontWeight: 800,
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
      }}
    >
      {n}
    </div>
    <div>
      <div style={{fontSize: 58, fontWeight: 700, color: C.ink, lineHeight: 1.15}}>{titulo}</div>
      <div style={{fontSize: 44, color: C.earth, marginTop: 10, lineHeight: 1.3}}>{detalle}</div>
    </div>
  </div>
);

// Escena 5 · Cómo lo resuelve un sistema comercial (AGROFLOW™).
export const Sistema: React.FC = () => {
  return (
    <AbsoluteFill style={{background: C.fondo, padding: '420px 90px 220px', justifyContent: 'center', fontFamily: sans}}>
      <Rise>
        <Interactive.Div
          name="Titular sistema"
          style={{fontFamily: serif, fontWeight: 900, fontSize: 84, color: C.olive900, lineHeight: 1.15}}
        >
          Con un sistema comercial:
        </Interactive.Div>
      </Rise>
      <div style={{display: 'flex', flexDirection: 'column', gap: 70, marginTop: 90}}>
        <Pop delay={24}>
          <Paso n={1} titulo="Cada consulta queda registrada" detalle="WhatsApp, correo o feria. En un solo sitio." />
        </Pop>
        <Pop delay={64}>
          <Paso n={2} titulo="Aviso para llamar a los 3 y 7 días" detalle="Ningún presupuesto se queda sin llamada." />
        </Pop>
        <Pop delay={104}>
          <Paso n={3} titulo="Un panel con lo que sigue abierto" detalle="Sabes qué ventas puedes cerrar este mes." />
        </Pop>
      </div>
    </AbsoluteFill>
  );
};
