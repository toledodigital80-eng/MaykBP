import React from 'react';
import {AbsoluteFill, Sequence, Series} from 'remotion';
import {Titular} from './reel3/Titular';
import {Hook} from './scenes/Hook';
import {Consultas} from './scenes/Consultas';
import {Cronologia} from './scenes/Cronologia';
import {Giro} from './scenes/Giro';
import {Sistema} from './scenes/Sistema';
import {Mensaje} from './scenes/Mensaje';
import {Cta} from './scenes/Cta';

// Reel "El presupuesto que nadie volvió a llamar"
// Pilar: Oportunidades comerciales perdidas · Hook → Escenario → Ejemplo → Solución → CTA
export const ReelPresupuesto: React.FC = () => {
  return (
    <AbsoluteFill>
      <Series>
        <Series.Sequence name="Hook" durationInFrames={105}>
          <Hook />
        </Series.Sequence>
        <Series.Sequence name="Consultas" durationInFrames={150}>
          <Consultas />
        </Series.Sequence>
        <Series.Sequence name="Cronología" durationInFrames={210}>
          <Cronologia />
        </Series.Sequence>
        <Series.Sequence name="Giro" durationInFrames={120}>
          <Giro />
        </Series.Sequence>
        <Series.Sequence name="Sistema" durationInFrames={240}>
          <Sistema />
        </Series.Sequence>
        <Series.Sequence name="Mensaje" durationInFrames={120}>
          <Mensaje />
        </Series.Sequence>
        <Series.Sequence name="CTA" durationInFrames={180}>
          <Cta />
        </Series.Sequence>
      </Series>
      {/* Titular fijo desde el frame 0 hasta la mitad del vídeo (kit) */}
      <Sequence name="Titular fijo" durationInFrames={585}>
        <Titular linea1="PRESUPUESTO ≠ VENTA" linea2="¿QUIÉN LE VOLVIÓ A LLAMAR?" />
      </Sequence>
    </AbsoluteFill>
  );
};
