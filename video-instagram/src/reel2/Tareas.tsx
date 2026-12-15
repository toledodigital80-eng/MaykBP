import React from 'react';
import {AbsoluteFill, Interactive, useCurrentFrame, interpolate} from 'remotion';
import {Pop, Rise} from '../anim';
import {C, sans, serif} from '../theme';

const TAREAS = [
  'Copiar a mano los contactos de la feria',
  'Escribir otra vez el mismo correo',
  'Cuadrar visitas por WhatsApp',
  'Pasar pedidos de una hoja a otra',
];

// Escena 2 · La semana del comercial antes de campaña: tareas que se apilan.
export const Tareas: React.FC = () => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill style={{background: C.fondo, padding: '420px 90px 220px', justifyContent: 'center', fontFamily: sans}}>
      <Rise>
        <Interactive.Div
          name="Titular tareas"
          style={{fontFamily: serif, fontWeight: 900, fontSize: 84, color: C.ink, lineHeight: 1.15}}
        >
          Su semana antes de campaña:
        </Interactive.Div>
      </Rise>
      <div style={{display: 'flex', flexDirection: 'column', gap: 30, marginTop: 70}}>
        {TAREAS.map((t, i) => {
          const d = 22 + i * 22;
          // cada nota se inclina un poco, como papeles apilados en la mesa
          const rot = interpolate(frame, [d, d + 20], [0, i % 2 === 0 ? -1.5 : 1.5], {
            extrapolateLeft: 'clamp',
            extrapolateRight: 'clamp',
          });
          return (
            <Pop key={t} delay={d}>
              <div
                style={{
                  transform: `rotate(${rot}deg)`,
                  background: 'white',
                  borderRadius: 28,
                  padding: '34px 40px',
                  boxShadow: '0 16px 36px rgba(26,28,24,0.12)',
                  display: 'flex',
                  gap: 28,
                  alignItems: 'center',
                }}
              >
                <div
                  style={{
                    flex: '0 0 44px',
                    height: 44,
                    borderRadius: 10,
                    border: `5px solid ${C.earth}`,
                  }}
                />
                <div style={{fontSize: 50, fontWeight: 600, color: C.ink, lineHeight: 1.2}}>{t}</div>
              </div>
            </Pop>
          );
        })}
      </div>
      <div style={{height: 60}} />
      <Rise delay={120}>
        <Interactive.Div name="Subtítulo tareas" style={{fontSize: 54, color: C.alert, fontWeight: 700, lineHeight: 1.3}}>
          Y mientras, nadie visita al cliente.
        </Interactive.Div>
      </Rise>
    </AbsoluteFill>
  );
};
