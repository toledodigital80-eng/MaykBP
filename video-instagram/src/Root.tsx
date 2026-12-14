import React from 'react';
import {Composition, Folder} from 'remotion';
import {ReelPresupuesto} from './ReelPresupuesto';
import {Hook} from './scenes/Hook';
import {Consultas} from './scenes/Consultas';
import {Cronologia} from './scenes/Cronologia';
import {Giro} from './scenes/Giro';
import {Sistema} from './scenes/Sistema';
import {Mensaje} from './scenes/Mensaje';
import {Cta} from './scenes/Cta';

// 105+150+210+120+240+120+180 = 1125 frames, menos 6 transiciones de 12 = 1053 (≈35 s a 30 fps)
export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Folder name="Reel-Escenas">
        <Composition id="Hook" component={Hook} width={1080} height={1920} fps={30} durationInFrames={105} />
        <Composition id="Consultas" component={Consultas} width={1080} height={1920} fps={30} durationInFrames={150} />
        <Composition id="Cronologia" component={Cronologia} width={1080} height={1920} fps={30} durationInFrames={210} />
        <Composition id="Giro" component={Giro} width={1080} height={1920} fps={30} durationInFrames={120} />
        <Composition id="Sistema" component={Sistema} width={1080} height={1920} fps={30} durationInFrames={240} />
        <Composition id="Mensaje" component={Mensaje} width={1080} height={1920} fps={30} durationInFrames={120} />
        <Composition id="Cta" component={Cta} width={1080} height={1920} fps={30} durationInFrames={180} />
      </Folder>
      <Composition
        id="ReelPresupuesto"
        component={ReelPresupuesto}
        width={1080}
        height={1920}
        fps={30}
        durationInFrames={1053}
      />
    </>
  );
};
