import React from 'react';
import {Interactive} from 'remotion';
import {K, roboto} from './kit';

// Titular fijo arriba (y = 190 px), caja negra al 80 %, segunda línea en verde.
// Está en pantalla desde el frame 0: es el hook escrito.
export const Titular: React.FC<{linea1?: string; linea2?: string}> = ({
  linea1 = 'LE PREGUNTÉ A MI SISTEMA',
  linea2 = '¿QUIÉN LLEVA 15 DÍAS SIN RESPUESTA?',
}) => {
  return (
    <div style={{position: 'absolute', top: 190, left: 60, right: 60, display: 'flex', justifyContent: 'center'}}>
      <Interactive.Div
        name="Titular fijo"
        style={{
          background: '#000000CC',
          padding: '18px 28px',
          borderRadius: 14,
          fontFamily: roboto,
          fontWeight: 900,
          fontSize: 64,
          lineHeight: 1.12,
          color: K.texto,
          textAlign: 'center',
        }}
      >
        {linea1}
        <div style={{color: K.positivo, fontSize: 52, marginTop: 6}}>{linea2}</div>
      </Interactive.Div>
    </div>
  );
};
