// Viñetas del storyboard: cada una es un estado de la pizarra con su encuadre y su rótulo.
import * as d from './dibujo.js';
const GEN = { cx: 645, cy: 968, s: .8 }, FUGA = i => ({ cx: 884, cy: d.FILA[i] + 343, s: 1.5 });
const charcoPeq = () => d.charco([[668, 62]]);
export const V = {
  1: { cam: GEN, agua: () => d.agua(640), sobre: () => d.nombre(), tiza: () => [...d.titulo(), ...d.subrayado(440, 1130, 420), ...d.deposito(), ...d.arcos(), ...d.charco([[834, 60], [1030, 74], [1120, 72]]), ...d.tusVentas()], sub: ['y', 'no', 'son', 'de', '*agua'] },
  2: { cam: FUGA(0), agua: () => d.agua(692), tiza: () => [...d.titulo(), ...d.subrayado(440, 1130, 420), ...d.deposito(), ...d.hilos([0, 1, 2]), ...charcoPeq(), ...d.fuga(0), ...d.pregunta()], sub: ['y', '*nadie', 'le', 'vuelve'] },
  3: { cam: FUGA(1), agua: () => d.agua(955), sobre: () => d.nombre(), tiza: () => [...d.deposito(), ...d.hilos([1, 2], [0]), ...charcoPeq(), ...d.fuga(0), ...d.fuga(1), ...d.dispersas()], sub: ['una', '*libreta'] },
  4: { cam: FUGA(2), agua: () => d.agua(1245), tiza: () => [...d.deposito(), ...d.hilos([2], [0, 1]), ...charcoPeq(), ...d.fuga(0), ...d.fuga(1), ...d.fuga(2), ...d.olvidados()], sub: ['*nadie', 'sabe'] },
  5: { cam: GEN, agua: () => [...d.agua(1236), ...d.chorroGrifo(1236)], sobre: () => d.nombre(), tiza: () => [...d.titulo(), ...d.subrayado(440, 1130, 420), ...d.deposito(), ...d.hilos([0, 1, 2]), ...charcoPeq(), ...d.grifo(), ...d.masPublicidad(), ...[0, 1, 2].flatMap(i => d.fuga(i))], sub: ['se', 'sale', '*igual'] },
  6: { cam: { cx: 645, cy: 1058, s: .72 }, agua: () => d.agua(640), sobre: () => d.nombre(), tiza: () => [...d.titulo('Tapa las fugas', 522, 76, 'yellow'), ...d.subrayado(420, 880, 548, 'yellow'), ...d.deposito({ tapado: true }), ...[0, 1, 2].flatMap(i => [...d.tapon(i), ...d.fuga(i), ...d.hecho(i), ...d.arreglo(i)])], cta: true },
  7: { cam: { cx: 645, cy: 700, s: .7 }, tiza: () => d.firma(), },
};
