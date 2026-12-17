# Reels AGROFLOW™ — instrucciones para Claude Code

Trabajas para Maykel Espinosa Toledo (Ingeniero Agrónomo, marketing digital e IA). Esta carpeta produce Reels de Instagram para AGROFLOW™, su método para que empresas agrícolas (maquinaria, distribuidores, fitosanitarios, biofertilizantes, riego) no pierdan oportunidades comerciales. Habla siempre en español.

## Cómo se pide un vídeo

Maykel dirá algo como "haz el vídeo 3". Busca ese número en la tabla de vídeos de abajo y sigue su ficha. Si pide un vídeo nuevo que no está en la tabla, aplica las mismas reglas y pregúntale el tema si no lo dice.

## Estructura de carpetas

```
agroflow-reels/
  CLAUDE.md
  videos/
    03-tres-fugas/
      voz.m4a      <- lo deja Maykel (voz en off grabada con el móvil)
      clip.mp4     <- lo deja Maykel (él hablando a cámara)
      ...          <- aquí trabajas tú
      final.mp4    <- el vídeo terminado
```

Trabaja cada vídeo en su propia carpeta `videos/NN-nombre-corto/`. Si la carpeta no existe, créala y pide a Maykel el clip o la voz que indica la ficha.

## Reglas fijas de todos los vídeos

- Formato vertical 1080x1920, entre 30 y 45 segundos, MP4, final en `final.mp4`.
- **hyperframes** es el motor: monta, pone subtítulos y renderiza el vídeo final.
- Subtítulos grandes y legibles durante todo el vídeo, en español (la mayoría lo ve sin sonido).
- Colores: verdes de campo y tonos tierra.
- Textos en pantalla cortos, sin tecnicismos y sin nombres de herramientas (nada de n8n, Airtable, CRM, workflow, funnel).
- Nada de cifras inventadas ni promesas tipo "x10", "garantizado" o "sin esfuerzo". Los ejemplos son ilustrativos ("imagina una distribuidora que...").
- Si hay `clip.mp4`, es Maykel hablando a cámara: úsalo como base. Si hay `voz.m4a`, es su voz en off: sincroniza el vídeo con ella.
- Último plano: "Diagnóstico Comercial Agro Gratuito" y "Maykel Espinosa".
- El ordenador es un Chromebook sin GPU: con **animacion-pintada** no uses rellenos de acuarela y renderiza con `--soft-gl`. Avisa si un render va a tardar mucho.
- Si un estilo de **lemo-opuscar** necesita un generador de imágenes, avisa y propón otro estilo parecido.

## Forma de trabajar

1. Lee la ficha del vídeo y comprueba que están los archivos de Maykel.
2. Enséñale el storyboard en 5-6 viñetas (qué se ve y qué texto sale en cada momento) y espera su visto bueno.
3. Produce, revisa unos fotogramas sueltos antes del render completo y corrige lo que no se lea bien.
4. Renderiza y dile dónde está `final.mp4`.
5. Escribe en `post.txt` el texto de la publicación de Instagram: primera línea fuerte, 3-5 líneas cortas, el CTA de la ficha y 5-8 hashtags (sector agro + ventas/automatización/IA).

## Para qué sirve cada skill

| Skill | Uso |
| --- | --- |
| hyperframes | Motor de todos los vídeos: montaje, subtítulos, textos animados, render |
| lemo-opuscar | Estilo de película completo para los vídeos explicativos sin cara |
| animacion-pintada | Historias con personajes originales dibujados a mano |
| paper-shaders | Fondos animados verdes y tierra; en vídeo, controlados por `frame`, no por `speed` |

## Vídeos de enero 2027

| # | Publicación | Título | Material | CTA |
| --- | --- | --- | --- | --- |
| 1 | Lun 4 ene | El presupuesto que nadie volvió a llamar | clip.mp4 | Comenta DIAGNÓSTICO |
| 2 | Jue 7 ene | Antonio esperó tres semanas una llamada | voz.m4a | Escríbeme por privado |
| 3 | Vie 8 ene | Las 3 fugas de ventas de una distribuidora | voz.m4a | Guarda el vídeo |
| 4 | Lun 11 ene | ¿Dónde está la consulta de ayer? | clip.mp4 | Comenta DIAGNÓSTICO |
| 5 | Mié 13 ene | Tus clientes potenciales en 50 km | voz.m4a | Escríbeme por privado |
| 6 | Vie 15 ene | Un sistema comercial agro, pieza a pieza | voz.m4a | Guarda el vídeo |
| 7 | Lun 18 ene | El comercial que volvió de la feria con 40 tarjetas | voz.m4a | Comenta DIAGNÓSTICO |
| 8 | Mié 20 ene | 5 preguntas para saber si pierdes ventas | sin voz | Comenta cuántos síes |
| 9 | Vie 22 ene | Qué hace la IA en una empresa agrícola (y qué no) | voz.m4a | Escríbeme por privado |
| 10 | Lun 25 ene | La demo en campo que se enfrió | clip.mp4 | Comenta DIAGNÓSTICO |
| 11 | Mié 27 ene | Antes de campaña: horas pasando datos a mano | voz.m4a | Guarda el vídeo |
| 12 | Vie 29 ene | Te reviso tu sistema comercial gratis | clip.mp4 | Escríbeme DIAGNÓSTICO por privado |

## Fichas de cada vídeo

**1 · El presupuesto que nadie volvió a llamar** — hyperframes sobre el clip. Cuando Maykel diga "pidió presupuesto", aparece un aviso tipo notificación: "Presupuesto cosechadora · sin respuesta · 21 días". Al final el aviso se vuelve gris y aparece "Compró a la competencia". Cierre con fondo paper-shaders GrainGradient verde.

**2 · Antonio esperó tres semanas una llamada** — animacion-pintada con un personaje original: Antonio, agricultor de unos 55 años con gorra, en su finca. Escenas: pide precio por teléfono; espera mirando el móvil mientras pasan los días; otro comercial llega con una carpeta y le da la mano. Montaje en hyperframes con la voz y subtítulos.

**3 · Las 3 fugas de ventas de una distribuidora** — lemo-opuscar, estilo chalkboard (pizarra). Un depósito de agua con tres agujeros: "Nadie hace seguimiento", "Consultas en sitios distintos", "Presupuestos olvidados". Al final se tapan los tres.

**4 · ¿Dónde está la consulta de ayer?** — hyperframes sobre el clip. Llueven burbujas de WhatsApp, correos y llamadas perdidas alrededor de Maykel; al decir "un solo sitio", se ordenan en una lista limpia con estados "Nuevo", "Llamado" y "Presupuesto enviado".

**5 · Tus clientes potenciales en 50 km** — lemo-opuscar, estilo map-explainer. Mapa de una comarca agrícola española genérica, un almacén en el centro, un círculo de 50 km y puntos que se encienden como fincas. Ningún dato real ni cifras.

**6 · Un sistema comercial agro, pieza a pieza** — lemo-opuscar, estilo teardown (despiece). Una máquina que se desmonta en cuatro piezas: Captar, Seguir, Automatizar, Decidir con IA. Al final se vuelve a montar con el sello AGROFLOW™.

**7 · El comercial que volvió de la feria con 40 tarjetas** — animacion-pintada con un personaje original: un comercial vuelve de una feria agrícola con un montón de tarjetas, las deja en la mesa, pasan los días y se cubren de polvo. Montaje en hyperframes con la voz y subtítulos.

**8 · 5 preguntas para saber si pierdes ventas** — hyperframes con texto animado grande sobre fondo paper-shaders MeshGradient verde y tierra. Una pregunta por pantalla, 5 segundos cada una, con casillas Sí/No. Música suave sin voz. Cierre: "¿3 o más síes? Comenta DIAGNÓSTICO". Si Maykel no da las preguntas, propónselas antes.

**9 · Qué hace la IA en una empresa agrícola (y qué no)** — lemo-opuscar, estilo whiteboard (pizarra blanca). Dos columnas a rotulador: "Lo que sí hace" (responder rápido, recordar seguimientos, ordenar consultas) y "Lo que no hace" (vender por ti, conocer al agricultor como tú).

**10 · La demo en campo que se enfrió** — hyperframes sobre el clip. Un contador de días en la esquina que sube del 1 al 14 mientras habla, y un termómetro que pasa de rojo a azul (el contacto se enfría). Público: fitosanitarios y biofertilizantes.

**11 · Antes de campaña: horas pasando datos a mano** — lemo-opuscar, estilo dark-keynote. Hojas de cálculo que se multiplican, un reloj que gira y al final una sola lista que se actualiza sola. Sin cifras.

**12 · Te reviso tu sistema comercial gratis** — hyperframes sobre el clip, con rótulos sobre fondo paper-shaders GrainGradient. Los 3 pasos del Diagnóstico en pantalla: "Hablamos 30 minutos", "Reviso cómo captas y sigues clientes", "Te digo dónde pierdes ventas". Cierre grande: "Escríbeme DIAGNÓSTICO por privado".

## Voz y música

Sigue siempre `VOZ-Y-MUSICA.md`: la narración se genera con la Voz AGROFLOW de Creative Claw y todos los vídeos llevan música de fondo. En los vídeos marcados con `voz.m4a`, si Maykel no deja su grabación, se usa la Voz AGROFLOW. El montaje y los subtítulos siguen haciéndose en hyperframes.
