# SPEC · Reel 4 · "El mensaje de las 23:04" (pilar: IA aplicada al agro)

GOAL:    un distribuidor agro siente que una consulta de las 23:04 hoy se le pierde, ve cómo la IA la deja
         ordenada para que él llame a las 8:00, y comenta DIAGNÓSTICO.
OUTPUT:  HyperFrames, 1080 x 1920, 30 fps, H.264 (Instagram Reels)
TIME:    34 s x 30 = 1020 frames. Sin música (no hay fuente libre disponible en esta sesión): efectos en las
         acciones visibles; la música se añade en Instagram (audio libre de la app) o con una pista libre.
LOOK:    kit AGROFLOW. Noche #152C3D (tarjetas #1E3A4C); día #EEF5F7; principal #457B9D; claro #A8DADC;
         acento positivo #A8C686; alerta #E63946 (solo "se perdió" y la urgencia); neutro #B0B0B0.
         Titulares Roboto 900; texto Lato 700/900; datos (horas, ficha) Roboto Mono 700.
         Medio: pantallas de producto planas (chat, ficha, agenda, llamada) a tamaño de héroe, sin marcos de móvil
         falsos. Tarjetas con radio 24-28 px, sin sombras de brillo.
         Titular fijo (kit): y=190, caja #000000CC, padding 18/28, radio 14, 64 px, 2.ª línea #A8C686, 0-17 s.
         Subtítulos (kit): palabra a palabra, centro y=1190 (62 %), Lato 900 74 px, blanco, borde negro 6 px,
         palabra clave en #A8C686 o #E63946, pop 0.85→1 en 4 frames. 0-25 s.
BANDAS:  titular 190-375 · héroe 420-1110 · subtítulos 1145-1235 · banda baja 1290-1700 · libre 1700-1920 (UI IG).
OBJECTS: chat de WhatsApp de "Juan · agricultor (ejemplo)" con burbuja blanca y hora 23:04; filas de otros chats;
         reloj de día y hora grande en mono; ficha de cliente con filas etiqueta/valor; borrador de respuesta;
         tarjeta de tarea en agenda; lista "Hoy" con casilla; barra de llamada con contador; logo ME (círculo).
MOTION:  llegadas expo.out 0.35-0.5 s; empujes de la pila expo.out 0.35 s; inundación de color power2.inOut 0.4 s;
         salidas power3.in, 40 % más cortas; palabras 0.067 s entre sí; texto aterrizado queda quieto.
SHOTS:
  1  0.0-3.0   noche. Frame 0: titular + chat de Juan ya visible + reloj "MAR 23:04". Ping a 0.1 s.
  2  3.0-9.0   noche. Entran 4 chats por arriba y hunden a Juan fuera de la banda; el reloj salta MIÉ 09:15 →
               MIÉ 18:40 → JUE 11:20 → JUE 17:30 (rojo). 6.2 s: llega "Ya lo he pedido en otro sitio" (ping).
  3  9.0-10.5  inundación noche→día sobre el mismo chat de Juan; reloj vuelve a MAR 23:04. Impacto en 9.0.
  4 10.5-15.5  la IA subraya goteros · 4 ha · almendro · esta semana (clic en cada una); la burbuja se
               transforma en la ficha de cliente (filas escalonadas).
  5 15.5-20.0  borrador "Hola Juan, sí tenemos…" palabra a palabra; 18.0 s cae la tarea MIÉ 08:00 en la banda baja.
  6 20.0-25.0  fondo #457B9D: "MIÉ 08:00" grande; lista Hoy, casilla de Juan marcada a 21.4 s; barra de llamada
               con contador desde 21.8 s.
  7 25.0-29.0  "La IA ordena." / "Tú vendes." (verde) a tamaño de héroe; impacto en 26.4.
  8 29.0-34.0  CTA: Comenta DIAGNÓSTICO · y vemos qué consultas se te escapan · logo ME abajo a la derecha.
BANNED:  vacío oscuro con cosas pequeñas flotando; brillos/partículas; degradados morados; cartones crema con
         serif; todo entrando con fundido y subida; texto que se mueve mientras se lee; tres tarjetas en fila;
         logo pegado en una esquina antes del último plano; chips en píldora; cifras inventadas sin "ejemplo".
QA:      0 s (hook legible), 3 s, 7 s (Juan hundido + mensaje rojo), 9.3 s (inundación), 13.5 s (ficha),
         18.5 s (borrador + tarea), 22.5 s (llamada), 27 s (claim), 33 s (CTA + logo). Nada en los 220 px inferiores.
