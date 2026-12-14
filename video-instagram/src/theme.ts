import {loadFont as loadInter} from '@remotion/google-fonts/Inter';
import {loadFont as loadSerif} from '@remotion/google-fonts/LibreBaskerville';

export const {fontFamily: sans} = loadInter('normal', {
  weights: ['400', '600', '700', '800'],
  subsets: ['latin'],
});
export const {fontFamily: serif} = loadSerif('normal', {
  weights: ['400', '700'],
  subsets: ['latin'],
});

// Colores de marca de la web AGROFLOW (src/index.css)
export const C = {
  cream: '#F9F8F4',
  ink: '#1A1C18',
  earth: '#7D6B5D',
  olive950: '#131A0F',
  olive900: '#222C1A',
  olive700: '#3E4E2C',
  olive400: '#7C9761',
  olive200: '#C5D4B4',
  olive100: '#E3EAD9',
  alert: '#A4503A',
};

export const WIDTH = 1080;
export const HEIGHT = 1920;
export const FPS = 30;
