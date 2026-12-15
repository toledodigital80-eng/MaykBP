import {loadFont as loadRoboto} from '@remotion/google-fonts/Roboto';
import {loadFont as loadLato} from '@remotion/google-fonts/Lato';
import {loadFont as loadMono} from '@remotion/google-fonts/RobotoMono';

// Estilo del kit de competencia (kit/plantillas-edicion.json · "comun")
export const {fontFamily: roboto} = loadRoboto('normal', {weights: ['400', '700', '900'], subsets: ['latin']});
export const {fontFamily: lato} = loadLato('normal', {weights: ['700', '900'], subsets: ['latin']});
export const {fontFamily: mono} = loadMono('normal', {weights: ['700'], subsets: ['latin']});

export const K = {
  principal: '#457B9D',
  claro: '#A8DADC',
  positivo: '#A8C686',
  neutro: '#B0B0B0',
  alerta: '#E63946',
  texto: '#FFFFFF',
  borde: '#000000',
};

// Zona segura: 120 px arriba, 220 px abajo, 60 px a los lados
export const SAFE = {top: 120, bottom: 220, side: 60};
