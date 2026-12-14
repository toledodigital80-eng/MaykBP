import React from 'react';
import {AbsoluteFill, Interactive} from 'remotion';
import {linearTiming, TransitionSeries} from '@remotion/transitions';
import {fade} from '@remotion/transitions/fade';
import {slide} from '@remotion/transitions/slide';
import {Hook} from './scenes/Hook';
import {Consultas} from './scenes/Consultas';
import {Cronologia} from './scenes/Cronologia';
import {Giro} from './scenes/Giro';
import {Sistema} from './scenes/Sistema';
import {Mensaje} from './scenes/Mensaje';
import {Cta} from './scenes/Cta';
import {sans} from './theme';

export const TRANSITION = 12;

// Reel "El presupuesto que nadie volvió a llamar"
// Pilar: Oportunidades comerciales perdidas · Hook → Escenario → Ejemplo → Solución → CTA
export const ReelPresupuesto: React.FC = () => {
  return (
    <AbsoluteFill>
      <TransitionSeries>
        <TransitionSeries.Sequence name="Hook" durationInFrames={105}>
          <Hook />
        </TransitionSeries.Sequence>
        <TransitionSeries.Transition presentation={slide({direction: 'from-bottom'})} timing={linearTiming({durationInFrames: 12})} />
        <TransitionSeries.Sequence name="Consultas" durationInFrames={150}>
          <Consultas />
        </TransitionSeries.Sequence>
        <TransitionSeries.Transition presentation={fade()} timing={linearTiming({durationInFrames: 12})} />
        <TransitionSeries.Sequence name="Cronología" durationInFrames={210}>
          <Cronologia />
        </TransitionSeries.Sequence>
        <TransitionSeries.Transition presentation={fade()} timing={linearTiming({durationInFrames: 12})} />
        <TransitionSeries.Sequence name="Giro" durationInFrames={120}>
          <Giro />
        </TransitionSeries.Sequence>
        <TransitionSeries.Transition presentation={slide({direction: 'from-right'})} timing={linearTiming({durationInFrames: 12})} />
        <TransitionSeries.Sequence name="Sistema" durationInFrames={240}>
          <Sistema />
        </TransitionSeries.Sequence>
        <TransitionSeries.Transition presentation={fade()} timing={linearTiming({durationInFrames: 12})} />
        <TransitionSeries.Sequence name="Mensaje" durationInFrames={120}>
          <Mensaje />
        </TransitionSeries.Sequence>
        <TransitionSeries.Transition presentation={slide({direction: 'from-bottom'})} timing={linearTiming({durationInFrames: 12})} />
        <TransitionSeries.Sequence name="CTA" durationInFrames={180}>
          <Cta />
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
