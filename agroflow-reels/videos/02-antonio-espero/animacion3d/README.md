# Vídeo 2 en 3D (Three.js, estilo plastilina)

Misma historia, voz, música, subtítulos y cierre que la versión dibujada; solo cambia la animación.

```bash
npm install
npm run build
node render.mjs --sheet=2,7,15,22,26,31 --w=300   # hoja de prueba en out/check.jpg
node render.mjs --video --fps=24 --workers=3       # out/animacion.mp4 (unos 3 min sin GPU)
cp out/animacion.mp4 ../proyecto/assets/animacion.mp4
```

Después se renderiza `../proyecto` con HyperFrames y se normaliza el volumen a -14 LUFS.
