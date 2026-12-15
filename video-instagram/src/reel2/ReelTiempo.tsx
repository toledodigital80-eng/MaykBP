import React from 'react';
import {AbsoluteFill, Sequence, Series} from 'remotion';
import {Titular} from '../reel3/Titular';
import {Hook2} from './Hook2';
import {Tareas} from './Tareas';
import {Visita} from './Visita';
import {Automatiza} from './Automatiza';
import {Cercania} from './Cercania';
import {Cta} from '../scenes/Cta';

// Reel 2 "Tu mejor comercial está haciendo papeleo"
// Pilar: Automatización agrícola · Hook → Escenario → Coste → Solución → Objeción → CTA
export const ReelTiempo: React.FC = () => {
  return (
    <AbsoluteFill>
      <Series>
        <Series.Sequence name="Hook" durationInFrames={105}>
          <Hook2 />
        </Series.Sequence>
        <Series.Sequence name="Tareas" durationInFrames={195}>
          <Tareas />
        </Series.Sequence>
        <Series.Sequence name="Visita" durationInFrames={120}>
          <Visita />
        </Series.Sequence>
        <Series.Sequence name="Automatiza" durationInFrames={240}>
          <Automatiza />
        </Series.Sequence>
        <Series.Sequence name="Cercanía" durationInFrames={120}>
          <Cercania />
        </Series.Sequence>
        <Series.Sequence name="CTA" durationInFrames={180}>
          <Cta detalle="Vemos juntos qué tareas de tu equipo puede hacer el sistema." />
        </Series.Sequence>
      </Series>
      {/* Titular fijo desde el frame 0 hasta la mitad del vídeo (kit) */}
      <Sequence name="Titular fijo" durationInFrames={420}>
        <Titular linea1="¿VENDE O RELLENA EXCEL?" linea2="OFICINA = FINCAS SIN VISITAR" />
      </Sequence>
    </AbsoluteFill>
  );
};
