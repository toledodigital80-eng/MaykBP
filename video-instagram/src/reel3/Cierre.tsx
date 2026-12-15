import React from 'react';
import {AbsoluteFill, Interactive, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {Lienzo} from './Lienzo';
import {K, lato, roboto} from './kit';

// Escena 5 (27-31 s) · CTA única: palabra clave en comentarios + logo ME (solo aquí)
export const Cierre: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const p = spring({frame, fps, config: {damping: 14, stiffness: 160}});
  return (
    <Lienzo>
      <AbsoluteFill style={{justifyContent: 'center', alignItems: 'center', padding: '0 60px'}}>
        <div
          style={{
            transform: `scale(${0.8 + 0.2 * p})`,
            opacity: Math.min(1, p * 1.5),
            background: '#000000CC',
            borderRadius: 28,
            padding: '50px 60px',
            textAlign: 'center',
          }}
        >
          <Interactive.Div name="CTA comenta" style={{fontFamily: roboto, fontWeight: 900, fontSize: 80, color: K.texto}}>
            COMENTA
          </Interactive.Div>
          <Interactive.Div name="CTA palabra" style={{fontFamily: roboto, fontWeight: 900, fontSize: 112, color: K.positivo, letterSpacing: 2}}>
            SEGUIMIENTO
          </Interactive.Div>
          <Interactive.Div name="CTA detalle" style={{fontFamily: lato, fontWeight: 900, fontSize: 46, color: K.texto, marginTop: 18, lineHeight: 1.3}}>
            y te enseño cómo se monta este aviso.
          </Interactive.Div>
        </div>
      </AbsoluteFill>
      <div
        style={{
          position: 'absolute',
          right: 60,
          bottom: 220,
          width: 120,
          height: 120,
          borderRadius: 60,
          background: K.texto,
          color: K.principal,
          fontFamily: roboto,
          fontWeight: 900,
          fontSize: 50,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
        }}
      >
        ME
      </div>
    </Lienzo>
  );
};
