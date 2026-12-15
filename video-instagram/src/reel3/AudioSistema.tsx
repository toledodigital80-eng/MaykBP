import React from 'react';
import {AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {K, lato, roboto} from './kit';

// Escena 2 (2,5-9 s) · Avatar circular arriba + etiqueta "AUDIO A MI SISTEMA" con forma de onda
export const AudioSistema: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const entra = spring({frame, fps, config: {damping: 200}, durationInFrames: 12});
  return (
    <AbsoluteFill style={{background: K.principal}}>
      <AbsoluteFill style={{alignItems: 'center', paddingTop: 440}}>
        <div
          style={{
            width: 220,
            height: 220,
            borderRadius: 110,
            background: K.claro,
            border: `8px solid ${K.texto}`,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            fontFamily: roboto,
            fontWeight: 900,
            fontSize: 92,
            color: K.principal,
            transform: `scale(${0.7 + 0.3 * entra})`,
          }}
        >
          ME
        </div>
        <div
          style={{
            marginTop: 50,
            background: '#FFFFFF',
            borderRadius: 40,
            padding: '30px 44px',
            display: 'flex',
            alignItems: 'center',
            gap: 26,
            boxShadow: '0 20px 50px rgba(0,0,0,0.25)',
            transform: `translateY(${(1 - entra) * 80}px)`,
            opacity: entra,
          }}
        >
          <div
            style={{
              width: 76,
              height: 76,
              borderRadius: 38,
              background: K.positivo,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
            }}
          >
            <div style={{width: 0, height: 0, borderTop: '18px solid transparent', borderBottom: '18px solid transparent', borderLeft: `28px solid ${K.texto}`, marginLeft: 8}} />
          </div>
          <div style={{display: 'flex', alignItems: 'center', gap: 7, height: 90}}>
            {Array.from({length: 22}).map((_, i) => {
              const h = 18 + 60 * Math.abs(Math.sin(frame / 4 + i * 0.9)) * (0.5 + 0.5 * Math.abs(Math.sin(i * 1.7)));
              return <div key={i} style={{width: 10, height: h, borderRadius: 5, background: K.principal}} />;
            })}
          </div>
          <div style={{fontFamily: roboto, fontWeight: 700, fontSize: 40, color: '#555'}}>0:06</div>
        </div>
        <div
          style={{
            marginTop: 36,
            fontFamily: lato,
            fontWeight: 900,
            fontSize: 44,
            letterSpacing: 2,
            color: K.positivo,
            opacity: interpolate(frame, [10, 20], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}),
          }}
        >
          AUDIO A MI SISTEMA
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
