import React from 'react';
import {AbsoluteFill, Interactive} from 'remotion';
import {linearTiming, TransitionSeries} from '@remotion/transitions';
import {fade} from '@remotion/transitions/fade';
import {slide} from '@remotion/transitions/slide';
import {Hook2} from './Hook2';
import {Tareas} from './Tareas';
import {Visita} from './Visita';
import {Automatiza} from './Automatiza';
import {Cercania} from './Cercania';
import {Cta} from '../scenes/Cta';
import {sans} from '../theme';

// Reel 2 "Tu mejor comercial está haciendo papeleo"
// Pilar: Automatización agrícola · Hook → Escenario → Coste → Solución → Objeción → CTA
export const ReelTiempo: React.FC = () => {
  return (
    <AbsoluteFill>
      <TransitionSeries>
        <TransitionSeries.Sequence name="Hook" durationInFrames={105}>
          <Hook2 />
        </TransitionSeries.Sequence>
        <TransitionSeries.Transition presentation={slide({direction: 'from-bottom'})} timing={linearTiming({durationInFrames: 12})} />
        <TransitionSeries.Sequence name="Tareas" durationInFrames={195}>
          <Tareas />
        </TransitionSeries.Sequence>
        <TransitionSeries.Transition presentation={fade()} timing={linearTiming({durationInFrames: 12})} />
        <TransitionSeries.Sequence name="Visita" durationInFrames={120}>
          <Visita />
        </TransitionSeries.Sequence>
        <TransitionSeries.Transition presentation={slide({direction: 'from-right'})} timing={linearTiming({durationInFrames: 12})} />
        <TransitionSeries.Sequence name="Automatiza" durationInFrames={240}>
          <Automatiza />
        </TransitionSeries.Sequence>
        <TransitionSeries.Transition presentation={fade()} timing={linearTiming({durationInFrames: 12})} />
        <TransitionSeries.Sequence name="Cercanía" durationInFrames={120}>
          <Cercania />
        </TransitionSeries.Sequence>
        <TransitionSeries.Transition presentation={slide({direction: 'from-bottom'})} timing={linearTiming({durationInFrames: 12})} />
        <TransitionSeries.Sequence name="CTA" durationInFrames={180}>
          <Cta detalle="Vemos juntos qué tareas de tu equipo puede hacer el sistema." />
        </TransitionSeries.Sequence>
      </TransitionSeries>
      <Interactive.Div
        name="Marca AGROFLOW"
        style={{
          position: 'absolute',
          top: 120,
          left: 90,
          fontFamily: sans,
          fontSize: 34,
          fontWeight: 800,
          letterSpacing: 6,
          color: '#7C9761',
        }}
      >
        AGROFLOW™
      </Interactive.Div>
    </AbsoluteFill>
  );
};
