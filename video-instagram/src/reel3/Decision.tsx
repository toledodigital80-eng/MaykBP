import React from 'react';
import {AbsoluteFill, interpolate, useCurrentFrame} from 'remotion';
import {Lienzo} from './Lienzo';
import {K, lato, roboto} from './kit';

const LLAMADAS = ['Cliente A · Cosechadora', 'Cliente B · Riego 10 ha', 'Cliente C · Abono foliar'];
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

// Escena 4 (22-27 s) · La decisión humana con el dato: las 3 llamadas de hoy
export const Decision: React.FC = () => {
  const frame = useCurrentFrame();
  return (
    <Lienzo>
      <AbsoluteFill style={{alignItems: 'center', paddingTop: 300}}>
        <div style={{width: 900, background: '#FFFFFF', borderRadius: 28, padding: '36px 44px', boxShadow: '0 30px 70px rgba(0,0,0,0.25)'}}>
          <div style={{fontFamily: lato, fontWeight: 900, fontSize: 40, color: K.principal, letterSpacing: 2}}>HOY · LLAMAR</div>
          {LLAMADAS.map((l, i) => {
            const d = 14 + i * 16;
            const ok = interpolate(frame, [d, d + 8], [0, 1], clamp);
            return (
              <div key={l} style={{display: 'flex', alignItems: 'center', gap: 26, marginTop: 30}}>
                <div
                  style={{
                    flex: '0 0 64px',
                    height: 64,
                    borderRadius: 14,
                    border: `5px solid ${K.positivo}`,
                    background: ok > 0.5 ? K.positivo : 'transparent',
                    color: K.texto,
                    fontFamily: roboto,
                    fontWeight: 900,
                    fontSize: 40,
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    transform: `scale(${0.85 + 0.15 * ok})`,
                  }}
                >
                  {ok > 0.5 ? '✓' : ''}
                </div>
                <div style={{fontFamily: roboto, fontWeight: 700, fontSize: 46, color: '#1d2b36'}}>{l}</div>
              </div>
            );
          })}
        </div>
      </AbsoluteFill>
    </Lienzo>
  );
};
