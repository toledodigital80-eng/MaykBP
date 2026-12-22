import { RefObject, useEffect, useRef } from 'react';
import {
  ACESFilmicToneMapping,
  DirectionalLight,
  Group,
  HemisphereLight,
  Material,
  Mesh,
  MeshBasicMaterial,
  PerspectiveCamera,
  Scene,
  Texture,
  WebGLRenderer,
} from 'three';
import { buildTractor } from './buildTractor';

interface TractorBackgroundProps {
  /** Hueco del bloque principal donde se coloca el tractor y se puede girar */
  stageRef: RefObject<HTMLDivElement | null>;
  onReady: () => void;
  onError: () => void;
}

const CAMERA_DISTANCE = 14;
const FOV = 24;
// Alto visible en unidades de escena a la distancia del tractor
const VIEW_HEIGHT = 2 * CAMERA_DISTANCE * Math.tan((FOV * Math.PI) / 360);
// Ancho aproximado que ocupa el tractor, para convertir su tamaño a píxeles
const TRACTOR_SPAN = 4.9;

const clamp01 = (n: number) => Math.min(1, Math.max(0, n));
const smooth = (n: number) => n * n * (3 - 2 * n);
const lerp = (a: number, b: number, t: number) => a + (b - a) * t;

/**
 * Tractor 3D fijo detrás del contenido. En el bloque principal ocupa su hueco y gira;
 * al bajar, cruza la pantalla de un lado a otro según el scroll.
 */
export default function TractorBackground({ stageRef, onReady, onError }: TractorBackgroundProps) {
  const canvasRef = useRef<HTMLCanvasElement>(null);

  useEffect(() => {
    const canvas = canvasRef.current!;
    const stage = stageRef.current;
    if (!stage) return;

    let renderer: WebGLRenderer;
    try {
      renderer = new WebGLRenderer({ canvas, alpha: true, antialias: true, powerPreference: 'low-power' });
    } catch {
      onError();
      return;
    }
    renderer.toneMapping = ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.25;
    renderer.shadowMap.enabled = true;

    const scene = new Scene();
    const camera = new PerspectiveCamera(FOV, 1, 0.1, 50);
    camera.position.z = CAMERA_DISTANCE;
    scene.add(new HemisphereLight(0xf4f7f1, 0x7d6b5d, 1.9));
    const key = new DirectionalLight(0xfff4e0, 3.2);
    key.position.set(4, 7, 6);
    key.castShadow = true;
    key.shadow.mapSize.set(1024, 1024);
    key.shadow.bias = -0.0008;
    key.shadow.normalBias = 0.03;
    Object.assign(key.shadow.camera, { left: -4, right: 4, top: 4, bottom: -4, near: 1, far: 20 });
    scene.add(key);
    const rimLight = new DirectionalLight(0xc5d4b4, 1.6);
    rimLight.position.set(-5, 3, -4);
    scene.add(rimLight);

    const { root, wheels } = buildTractor();
    root.position.y = -1.45; // centra el tractor en altura
    const pivot = new Group();
    pivot.add(root);
    scene.add(pivot);
    // Las luces de dirección siguen al tractor para que la sombra no se corte al moverse
    pivot.add(key.target);

    const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
    let width = 0;
    let height = 0;
    let frame = 0;
    let last = 0;
    let x = NaN;
    let facing = 1;
    let facingAngle = 0;
    let spin = 0; // giro automático en el bloque principal
    let dragYaw = 0;
    let dragging = false;
    let dragX = 0;
    let tiltX = 0;
    let tiltY = 0;
    let pointerX = 0;
    let pointerY = 0;

    const sections = () => Array.from(document.querySelectorAll<HTMLElement>('[data-tractor-side]'));

    // Posición horizontal (0-1) según la sección que hay en el centro de la pantalla
    const travelX = () => {
      const middle = height / 2;
      const left = width < 768 ? 0.2 : 0.13;
      const stops = sections().map((el) => {
        const r = el.getBoundingClientRect();
        return { y: r.top + r.height / 2, x: el.dataset.tractorSide === 'left' ? left : 1 - left };
      });
      if (!stops.length) return 0.5;
      const next = stops.findIndex((s) => s.y > middle);
      if (next === -1) return stops[stops.length - 1].x;
      if (next === 0) return stops[0].x;
      const a = stops[next - 1];
      const b = stops[next];
      return lerp(a.x, b.x, smooth(clamp01((middle - a.y) / (b.y - a.y))));
    };

    const render = (now: number) => {
      frame = 0;
      const dt = Math.min(0.05, last ? (now - last) / 1000 : 0.016);
      last = now;
      const still = reducedMotion.matches;

      const rect = stage.getBoundingClientRect();
      const mobile = width < 768;
      // 0 en el bloque principal, 1 cuando ya ha quedado atrás
      const away = smooth(clamp01((height * 0.42 - (rect.top + rect.height / 2)) / (height * 0.55)));

      if (still && away >= 1) {
        canvas.style.opacity = '0';
        last = 0;
        return;
      }

      const heroSize = Math.min(rect.width, rect.height * 1.25) * 0.98;
      const travelSize = mobile ? width * 0.46 : Math.min(340, width * 0.24);
      const targetX = lerp(rect.left + rect.width / 2, travelX() * width, still ? 0 : away);
      const targetY = lerp(rect.top + rect.height * 0.5, height * (mobile ? 0.84 : 0.76), still ? 0 : away);
      const size = lerp(heroSize, travelSize, still ? 0 : away);

      if (Number.isNaN(x)) x = targetX;
      const previousX = x;
      // En el bloque principal va pegado a su hueco; después se desliza con suavidad
      x = lerp(targetX, lerp(x, targetX, 1 - Math.exp(-dt * 5)), away);
      const moved = x - previousX;
      if (away > 0.5 && Math.abs(moved) > 0.3) facing = Math.sign(moved);

      const unit = VIEW_HEIGHT / height;
      const scale = (size * unit) / TRACTOR_SPAN;
      pivot.position.set((x - width / 2) * unit, (height / 2 - targetY) * unit, 0);
      pivot.scale.setScalar(scale);
      key.position.set(pivot.position.x + 4, pivot.position.y + 7, 6);

      if (!still && !dragging && away < 1) spin += dt * 0.35 * (1 - away);
      facingAngle = lerp(facingAngle, facing > 0 ? -0.45 : -Math.PI + 0.45, 1 - Math.exp(-dt * 4));
      const heroAngle = -0.65 + spin + dragYaw;
      // Pasa del giro libre a la dirección de marcha por el camino más corto
      const diff = Math.atan2(Math.sin(facingAngle - heroAngle), Math.cos(facingAngle - heroAngle));
      tiltX = lerp(tiltX, pointerY * 0.1, 1 - Math.exp(-dt * 4));
      tiltY = lerp(tiltY, pointerX * 0.18, 1 - Math.exp(-dt * 4));
      pivot.rotation.set(0.2 + tiltX, heroAngle + diff * away + tiltY, 0);

      if (!still) {
        const roll = (moved / size) * TRACTOR_SPAN * facing;
        for (const w of wheels) w.group.rotation.z -= (roll * away) / w.radius + dt * 0.9 * (1 - away);
      }

      // Detrás del texto se atenúa para no restar legibilidad
      canvas.style.opacity = String(lerp(1, mobile ? 0.22 : 0.4, away));
      renderer.render(scene, camera);

      const settled =
        Math.abs(targetX - x) < 0.4 &&
        Math.abs(facingAngle - (facing > 0 ? -0.45 : -Math.PI + 0.45)) < 0.004 &&
        Math.abs(tiltX - pointerY * 0.1) < 0.001 &&
        Math.abs(tiltY - pointerX * 0.18) < 0.001;
      // Solo se sigue dibujando si algo se mueve: ahorra batería al leer
      if ((!still && away < 1) || dragging || !settled) schedule();
      else last = 0;
    };

    const schedule = () => {
      if (!frame && !document.hidden) frame = requestAnimationFrame(render);
    };

    const resize = () => {
      width = canvas.clientWidth;
      height = canvas.clientHeight;
      renderer.setPixelRatio(Math.min(window.devicePixelRatio, width < 768 ? 1.5 : 1.75));
      renderer.setSize(width, height, false);
      camera.aspect = width / height;
      camera.updateProjectionMatrix();
      x = NaN;
      schedule();
    };

    const onPointerMove = (e: PointerEvent) => {
      if (dragging) {
        dragYaw += (e.clientX - dragX) * 0.011;
        dragX = e.clientX;
      } else if (e.pointerType === 'mouse' && !reducedMotion.matches) {
        pointerX = (e.clientX / width) * 2 - 1;
        pointerY = (e.clientY / height) * 2 - 1;
      }
      schedule();
    };
    const onPointerDown = (e: PointerEvent) => {
      dragging = true;
      dragX = e.clientX;
      stage.setPointerCapture(e.pointerId);
    };
    const onPointerEnd = () => {
      dragging = false;
      schedule();
    };
    const onContextLost = (e: Event) => {
      e.preventDefault();
      onError();
    };

    const observer = new ResizeObserver(resize);
    observer.observe(canvas);
    window.addEventListener('scroll', schedule, { passive: true });
    window.addEventListener('pointermove', onPointerMove, { passive: true });
    document.addEventListener('visibilitychange', schedule);
    reducedMotion.addEventListener('change', schedule);
    stage.addEventListener('pointerdown', onPointerDown);
    stage.addEventListener('pointerup', onPointerEnd);
    stage.addEventListener('pointercancel', onPointerEnd);
    canvas.addEventListener('webglcontextlost', onContextLost);
    resize();
    onReady();

    return () => {
      cancelAnimationFrame(frame);
      observer.disconnect();
      window.removeEventListener('scroll', schedule);
      window.removeEventListener('pointermove', onPointerMove);
      document.removeEventListener('visibilitychange', schedule);
      reducedMotion.removeEventListener('change', schedule);
      stage.removeEventListener('pointerdown', onPointerDown);
      stage.removeEventListener('pointerup', onPointerEnd);
      stage.removeEventListener('pointercancel', onPointerEnd);
      canvas.removeEventListener('webglcontextlost', onContextLost);
      root.traverse((o) => {
        if (!(o instanceof Mesh)) return;
        o.geometry.dispose();
        const material = o.material as Material;
        if (material instanceof MeshBasicMaterial) (material.map as Texture | null)?.dispose();
        material.dispose();
      });
      renderer.dispose();
    };
  }, [stageRef, onReady, onError]);

  return <canvas ref={canvasRef} aria-hidden="true" className="fixed inset-0 w-full h-full z-[1] pointer-events-none" />;
}
