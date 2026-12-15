import React from 'react';
import {AbsoluteFill, Sequence, Series} from 'remotion';
import {HookPalabras} from './HookPalabras';
import {AudioSistema} from './AudioSistema';
import {Pantalla} from './Pantalla';
import {Decision} from './Decision';
import {Cierre} from './Cierre';
import {Titular} from './Titular';
import {Bloque, Subtitulos} from './Subtitulos';

// Reel 3 "Le pregunté a mi sistema" · Plantilla D-pantalla-voz del kit de competencia
// Pilar: Ventas y seguimiento comercial · cortes secos · 31 s
const BLOQUES: Bloque[] = [
  {texto: 'Le mandé', desde: 80},
  {texto: 'un audio', desde: 98},
  {texto: 'a mi sistema:', desde: 116},
  {texto: '¿qué presupuestos', desde: 145},
  {texto: 'llevan', desde: 175},
  {texto: '15 días', desde: 192, tipo: 'clave'},
  {texto: 'sin respuesta?', desde: 215, tipo: 'alerta'},
  {texto: 'Esta es', desde: 280},
  {texto: 'la respuesta.', desde: 298},
  {texto: '3 presupuestos', desde: 360, tipo: 'clave'},
  {texto: 'sin llamada', desde: 392, tipo: 'alerta'},
  {texto: 'desde hace', desde: 420},
  {texto: 'más de 15 días.', desde: 440},
  {texto: 'Una cosechadora,', desde: 490},
  {texto: 'un riego,', desde: 520},
  {texto: 'un abono.', desde: 545},
  {texto: 'Ventas', desde: 580},
  {texto: 'que aún', desde: 598},
  {texto: 'se pueden salvar.', desde: 616, tipo: 'clave'},
  {texto: 'Hoy llamo', desde: 670},
  {texto: 'a esos tres.', desde: 692},
  {texto: 'Con un motivo:', desde: 730},
  {texto: 'la oferta', desde: 755},
  {texto: 'antes de campaña.', desde: 775, tipo: 'clave'},
];

export const ReelSistema: React.FC = () => {
  return (
    <AbsoluteFill>
      <Series>
        <Series.Sequence name="Hook" durationInFrames={75}>
          <HookPalabras />
        </Series.Sequence>
        <Series.Sequence name="Audio al sistema" durationInFrames={195}>
          <AudioSistema />
        </Series.Sequence>
        <Series.Sequence name="Pantalla" durationInFrames={390}>
          <Pantalla />
        </Series.Sequence>
        <Series.Sequence name="Decisión" durationInFrames={150}>
          <Decision />
        </Series.Sequence>
        <Series.Sequence name="CTA" durationInFrames={120}>
          <Cierre />
        </Series.Sequence>
      </Series>
      <Sequence name="Subtítulos" durationInFrames={810}>
        <Subtitulos bloques={BLOQUES} hasta={810} />
      </Sequence>
      {/* Titular fijo desde el frame 0 hasta el 50 % del vídeo */}
      <Sequence name="Titular fijo" durationInFrames={465}>
        <Titular />
      </Sequence>
    </AbsoluteFill>
  );
};
