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
import {ReelTiempo} from './reel2/ReelTiempo';
import {Hook2} from './reel2/Hook2';
import {Tareas} from './reel2/Tareas';
import {Visita} from './reel2/Visita';
import {Automatiza} from './reel2/Automatiza';
import {Cercania} from './reel2/Cercania';
import {ReelSistema} from './reel3/ReelSistema';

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
      <Folder name="Reel2-Escenas">
        <Composition id="Hook2" component={Hook2} width={1080} height={1920} fps={30} durationInFrames={105} />
        <Composition id="Tareas" component={Tareas} width={1080} height={1920} fps={30} durationInFrames={195} />
        <Composition id="Visita" component={Visita} width={1080} height={1920} fps={30} durationInFrames={120} />
        <Composition id="Automatiza" component={Automatiza} width={1080} height={1920} fps={30} durationInFrames={240} />
        <Composition id="Cercania" component={Cercania} width={1080} height={1920} fps={30} durationInFrames={120} />
      </Folder>
      {/* 105+195+120+240+120+180 = 960, menos 5 transiciones de 12 = 900 (30 s) */}
      <Composition
        id="ReelTiempo"
        component={ReelTiempo}
        width={1080}
        height={1920}
        fps={30}
        durationInFrames={900}
      />
      {/* Reel 3 · plantilla D del kit de competencia · 75+195+390+150+120 = 930 (31 s) */}
      <Composition
        id="ReelSistema"
        component={ReelSistema}
        width={1080}
        height={1920}
        fps={30}
        durationInFrames={930}
      />
    </>
  );
};
