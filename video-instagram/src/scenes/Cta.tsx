import React from 'react';
import {AbsoluteFill, interpolate, Interactive, useCurrentFrame} from 'remotion';
import {Pop, Rise} from '../anim';
import {C, sans, serif} from '../theme';

// Escena 7 · CTA: Diagnóstico Comercial Agro Gratuito.
export const Cta: React.FC<{detalle?: string}> = ({
  detalle = 'Revisamos tu proceso comercial y vemos dónde se escapan las ventas.',
}) => {
  const frame = useCurrentFrame();
  const pulse = 1 + 0.03 * Math.sin(Math.max(0, frame - 40) / 6);
  const glow = interpolate(frame, [30, 50], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});

  return (
    <AbsoluteFill
      style={{background: C.olive900, padding: '420px 90px 220px', justifyContent: 'center', fontFamily: sans}}
    >
      <Rise delay={2}>
        <Interactive.Div
          name="CTA intro"
          style={{fontSize: 46, color: C.olive200, letterSpacing: 3, fontWeight: 600, textTransform: 'uppercase'}}
        >
          Diagnóstico Comercial Agro
        </Interactive.Div>
        <Interactive.Div
          name="CTA gratuito"
          style={{fontFamily: serif, fontWeight: 900, fontSize: 104, color: C.cream, lineHeight: 1.1, marginTop: 14}}
        >
          Gratuito
        </Interactive.Div>
      </Rise>
      <div style={{height: 70}} />
      <Pop delay={24}>
        <div
          style={{
            transform: `scale(${pulse})`,
            background: C.fondo,
            borderRadius: 40,
            padding: '44px 48px',
            boxShadow: `0 0 ${80 * glow}px rgba(197,212,180,${0.45 * glow})`,
          }}
        >
          <div style={{fontSize: 46, color: C.earth, fontWeight: 600}}>Escríbeme por privado</div>
          <Interactive.Div
            name="Palabra clave"
            style={{fontSize: 108, fontWeight: 800, color: C.olive700, letterSpacing: 4, marginTop: 4}}
          >
            DIAGNÓSTICO
          </Interactive.Div>
        </div>
      </Pop>
      <div style={{height: 70}} />
      <Rise delay={50}>
        <Interactive.Div name="CTA detalle" style={{fontSize: 48, color: C.olive100, lineHeight: 1.35}}>
          {detalle}
        </Interactive.Div>
      </Rise>
      <Rise delay={70}>
        <Interactive.Div
          name="Web"
          style={{fontSize: 46, color: C.olive400, fontWeight: 700, marginTop: 50}}
        >
          www.agroflowes.com
        </Interactive.Div>
      </Rise>
      <div
        style={{
          position: 'absolute',
          right: 60,
          bottom: 220,
          width: 120,
          height: 120,
          borderRadius: 60,
          background: C.cream,
          color: C.olive700,
          fontFamily: serif,
          fontWeight: 900,
          fontSize: 50,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
        }}
      >
        ME
      </div>
    </AbsoluteFill>
  );
};
