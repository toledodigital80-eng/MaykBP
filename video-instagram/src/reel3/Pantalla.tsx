import React from 'react';
import {AbsoluteFill, Easing, interpolate, useCurrentFrame} from 'remotion';
import {K, lato, mono, roboto} from './kit';

// Datos de demostración, anonimizados. No son clientes reales.
const FILAS = [
  {cliente: 'Cliente A · Jaén', producto: 'Cosechadora', dias: 22},
  {cliente: 'Cliente B · Murcia', producto: 'Riego 10 ha', dias: 18},
  {cliente: 'Cliente C · Lleida', producto: 'Abono foliar', dias: 16},
  {cliente: 'Cliente D · Almería', producto: 'Fitosanitarios', dias: 4},
  {cliente: 'Cliente E · Badajoz', producto: 'Apero', dias: 2},
  {cliente: 'Cliente F · Valencia', producto: 'Bioestimulante', dias: 1},
];

const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

// Escena 3 (9-22 s) · "Pantalla" del sistema al 90 % de ancho con zoom hacia lo que se explica
export const Pantalla: React.FC = () => {
  const frame = useCurrentFrame();
  // 0-3 s plano completo → 3-5 s zoom a las filas en rojo → 10-13 s vuelta al plano completo
  const zoom =
    frame < 270
      ? interpolate(frame, [90, 130], [1, 1.1], {...clamp, easing: Easing.inOut(Easing.cubic)})
      : interpolate(frame, [300, 330], [1.1, 1], {...clamp, easing: Easing.inOut(Easing.cubic)});
  const marca = interpolate(frame, [140, 160], [0, 1], clamp);
  const aviso = interpolate(frame, [330, 345], [0, 1], clamp);

  return (
    <AbsoluteFill style={{background: K.principal, alignItems: 'center', paddingTop: 470}}>
      <div
        style={{
          width: 972,
          transform: `scale(${zoom})`,
          transformOrigin: '50% 0%',
          background: '#FFFFFF',
          borderRadius: 24,
          overflow: 'hidden',
          boxShadow: '0 30px 70px rgba(0,0,0,0.3)',
          fontFamily: roboto,
        }}
      >
        <div style={{background: '#F1F4F6', padding: '22px 30px', display: 'flex', justifyContent: 'space-between', alignItems: 'center'}}>
          <div style={{fontWeight: 900, fontSize: 34, color: '#1d2b36'}}>Presupuestos abiertos</div>
          <div style={{fontFamily: lato, fontWeight: 900, fontSize: 22, color: '#fff', background: K.neutro, padding: '6px 14px', borderRadius: 8}}>
            DATOS DE EJEMPLO
          </div>
        </div>
        <div style={{display: 'flex', padding: '16px 30px', fontSize: 24, fontWeight: 700, color: '#7a8792', borderBottom: '2px solid #E5E9EC'}}>
          <div style={{flex: 1.4}}>CLIENTE</div>
          <div style={{flex: 1}}>PRODUCTO</div>
          <div style={{width: 190, textAlign: 'right'}}>SIN RESPUESTA</div>
        </div>
        {FILAS.map((f, i) => {
          const rojo = f.dias >= 15;
          const aparece = interpolate(frame, [8 + i * 6, 18 + i * 6], [0, 1], clamp);
          return (
            <div
              key={f.cliente}
              style={{
                display: 'flex',
                alignItems: 'center',
                padding: '16px 30px',
                fontSize: 32,
                color: '#1d2b36',
                borderBottom: '2px solid #EEF1F3',
                opacity: aparece,
                background: rojo ? `rgba(230,57,70,${0.12 * marca})` : 'transparent',
              }}
            >
              <div style={{flex: 1.4, fontWeight: 700}}>{f.cliente}</div>
              <div style={{flex: 1}}>{f.producto}</div>
              <div style={{width: 190, textAlign: 'right'}}>
                <span
                  style={{
                    fontFamily: mono,
                    fontWeight: 700,
                    color: rojo ? K.alerta : '#4d7a2a',
                    borderBottom: rojo ? `5px solid rgba(230,57,70,${marca})` : 'none',
                  }}
                >
                  {f.dias} {f.dias === 1 ? 'día' : 'días'}
                </span>
              </div>
            </div>
          );
        })}
      </div>
      <div
        style={{
          position: 'absolute',
          top: 1300,
          opacity: aviso,
          transform: `translateY(${(1 - aviso) * 40}px)`,
          background: K.positivo,
          color: '#16310a',
          fontFamily: lato,
          fontWeight: 900,
          fontSize: 40,
          padding: '22px 34px',
          borderRadius: 20,
        }}
      >
        ✓ Aviso creado: llamar hoy a A, B y C
      </div>
    </AbsoluteFill>
  );
};
