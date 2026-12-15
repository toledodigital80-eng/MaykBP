import React from 'react';
import {AbsoluteFill, Easing, interpolate, Interactive, useCurrentFrame} from 'remotion';
import {Rise} from '../anim';
import {C, sans, serif} from '../theme';

const FILAS = [
  {antes: 'Nota de voz en la finca', despues: 'Ficha del cliente al día'},
  {antes: 'Correo de seguimiento', despues: 'Sale solo, a su hora'},
  {antes: 'Recordar la próxima visita', despues: 'Aviso en tu móvil'},
];

// Escena 4 · Lo repetitivo lo hace el sistema: antes → después.
export const Automatiza: React.FC = () => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill style={{background: C.fondo, padding: '420px 90px 220px', justifyContent: 'center', fontFamily: sans}}>
      <Rise>
        <Interactive.Div
          name="Titular automatiza"
          style={{fontFamily: serif, fontWeight: 900, fontSize: 84, color: C.olive900, lineHeight: 1.15}}
        >
          Lo repetitivo, que lo haga el sistema:
        </Interactive.Div>
      </Rise>
      <div style={{display: 'flex', flexDirection: 'column', gap: 56, marginTop: 80}}>
        {FILAS.map((f, i) => {
          const d = 26 + i * 44;
          const p = interpolate(frame, [d, d + 16], [0, 1], {
            extrapolateLeft: 'clamp',
            extrapolateRight: 'clamp',
            easing: Easing.out(Easing.cubic),
          });
          const done = interpolate(frame, [d + 16, d + 28], [0, 1], {
            extrapolateLeft: 'clamp',
            extrapolateRight: 'clamp',
            easing: Easing.out(Easing.cubic),
          });
          return (
            <div key={f.antes} style={{opacity: p, transform: `translateX(${(1 - p) * 60}px)`}}>
              <div style={{fontSize: 44, color: C.earth, fontWeight: 600}}>{f.antes}</div>
              <div style={{display: 'flex', alignItems: 'center', gap: 24, marginTop: 12}}>
                <div
                  style={{
                    flex: '0 0 72px',
                    height: 72,
                    borderRadius: 36,
                    background: C.olive700,
                    color: C.cream,
                    fontSize: 44,
                    fontWeight: 800,
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    transform: `scale(${0.4 + 0.6 * done})`,
                  }}
                >
                  ✓
                </div>
                <div style={{fontSize: 60, fontWeight: 800, color: C.ink, opacity: done}}>{f.despues}</div>
              </div>
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};
