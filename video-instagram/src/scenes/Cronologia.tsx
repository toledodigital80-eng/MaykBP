import React from 'react';
import {AbsoluteFill, Easing, interpolate, Interactive, useCurrentFrame} from 'remotion';
import {Rise} from '../anim';
import {C, sans, serif} from '../theme';

const PASOS = [
  {dia: 'Día 1', texto: 'Envías el presupuesto', color: C.olive700},
  {dia: 'Día 3', texto: 'Nadie vuelve a llamar', color: C.earth},
  {dia: 'Día 7', texto: 'El cliente se enfría', color: C.earth},
  {dia: 'Día 15', texto: 'Compra a la competencia', color: C.alert},
];
const GAP = 34;
const START = 24;

// Escena 3 · Lo que pasa con un presupuesto sin seguimiento.
export const Cronologia: React.FC = () => {
  const frame = useCurrentFrame();
  const lineH = interpolate(frame, [START, START + GAP * 3 + 10], [0, 100], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
    easing: Easing.inOut(Easing.cubic),
  });

  return (
    <AbsoluteFill style={{background: C.fondo, padding: '420px 90px 220px', justifyContent: 'center', fontFamily: sans}}>
      <Rise>
        <Interactive.Div
          name="Titular cronología"
          style={{fontFamily: serif, fontWeight: 900, fontSize: 86, color: C.ink, lineHeight: 1.15}}
        >
          Un presupuesto sin seguimiento:
        </Interactive.Div>
      </Rise>
      <div style={{position: 'relative', marginTop: 90, paddingLeft: 90}}>
        <div
          style={{
            position: 'absolute',
            left: 22,
            top: 30,
            width: 8,
            height: `calc(${lineH}% - 120px)`,
            background: C.olive200,
            borderRadius: 4,
          }}
        />
        {PASOS.map((p, i) => {
          const d = START + i * GAP;
          const on = interpolate(frame, [d, d + 10], [0, 1], {
            extrapolateLeft: 'clamp',
            extrapolateRight: 'clamp',
          });
          return (
            <div key={p.dia} style={{position: 'relative', marginBottom: 80}}>
              <div
                style={{
                  position: 'absolute',
                  left: -90,
                  top: 18,
                  width: 52,
                  height: 52,
                  borderRadius: 26,
                  background: p.color,
                  transform: `scale(${on})`,
                }}
              />
              <Rise delay={d}>
                <div style={{fontSize: 40, fontWeight: 800, color: p.color, letterSpacing: 2}}>
                  {p.dia.toUpperCase()}
                </div>
                <div
                  style={{
                    fontSize: i === PASOS.length - 1 ? 64 : 58,
                    fontWeight: i === PASOS.length - 1 ? 800 : 600,
                    color: i === PASOS.length - 1 ? C.alert : C.ink,
                    marginTop: 6,
                  }}
                >
                  {p.texto}
                </div>
              </Rise>
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};
