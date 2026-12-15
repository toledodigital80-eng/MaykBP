import {loadFont as loadRoboto} from '@remotion/google-fonts/Roboto';
import {loadFont as loadLato} from '@remotion/google-fonts/Lato';

// Estilo del kit de competencia (kit/plantillas-edicion.json · "comun"):
// titulares Roboto Black, textos Lato.
export const {fontFamily: serif} = loadRoboto('normal', {weights: ['900'], subsets: ['latin']});
export const {fontFamily: sans} = loadLato('normal', {weights: ['400', '700', '900'], subsets: ['latin']});

// Colores del kit. Los nombres de las claves se mantienen de la versión anterior
// para no tocar cada escena; los fondos oscuros y el fondo claro son tonos derivados de #457B9D.
export const C = {
  cream: '#FFFFFF', // texto sobre fondo oscuro
  fondo: '#EEF5F7', // fondo claro (tinte de #A8DADC)
  ink: '#111111',
  earth: '#457B9D', // principal: textos secundarios y acentos
  olive950: '#152C3D', // fondo oscuro más profundo
  olive900: '#1E3A4C', // fondo oscuro
  olive700: '#457B9D', // principal
  olive400: '#A8C686', // acento positivo
  olive200: '#A8DADC', // claro
  olive100: '#A8DADC', // claro
  positivo: '#A8C686',
  alert: '#E63946',
};

export const WIDTH = 1080;
export const HEIGHT = 1920;
export const FPS = 30;
