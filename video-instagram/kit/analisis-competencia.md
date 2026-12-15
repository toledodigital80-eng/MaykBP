# Análisis de competencia en Instagram · AGROFLOW™

Fecha de la investigación: 14/12/2026 · Cuenta propia: @automatiza.agro
Método: búsqueda en Instagram ("marketing agro", "agromarketing", "ventas agro", "ia agro", "agencia agro"), revisión de la pestaña Reels de cada cuenta, apertura de los reels con más visualizaciones y revisión de fotogramas, texto del post, audio y comentarios visibles.

> Limitaciones: solo datos públicos. Las vistas son las que muestra la cuadrícula de Instagram; los likes y comentarios, los visibles al abrir el reel. No se ven datos privados (alcance real, guardados, si un reel fue promocionado). Cuando un reel tiene muchas vistas y casi ninguna interacción, lo marco como "probablemente promocionado", que es una inferencia, no un dato.

---

## 1. El campo de juego

| Cuenta | Tipo | País | Seguidores | Por qué está aquí |
|---|---|---|---|---|
| @vitorzalves (Vitor Alves, Agro e IA) | Aspiracional | Brasil (PT) | 50,2 mil | La cuenta de "IA aplicada al agro" con más alcance encontrada. Reels de 12-25 mil vistas de forma recurrente |
| @sergioonocko (Sergio Onocko) | Directo | Argentina | 13,9 mil | Ing. agrónomo, coach de ventas para equipos comerciales agro. Mismo cliente que AGROFLOW (gerentes y equipos de venta) |
| @agrocomms (Ramiro Bugia) | Directo | Argentina | 581 | Redes y comunicación para empresas agro. Con muy pocos seguidores logra reels de 9-15 mil vistas |
| @equivalente.agro | Directo (agencia) | Argentina | 691 | Agencia de marketing agropecuario. Reels de 46-58 mil vistas pero con interacción casi nula |
| @agromarketing_es | Directo (agencia) | España | 3.239 | Única agencia agro española con actividad en Reels. Reels de 0,7-4 mil vistas, contenido de equipo y temporada |
| @isoca.agrodigital, @frandanna_, @leadcultura | Secundarios | AR / BR | 50-11,3 mil | Poca actividad en reels o alcance bajo (máximo ~1,7 mil vistas). No analizados en detalle |

**Conclusión del mapa**: en España casi nadie hace contenido de "ventas + seguimiento + IA para empresas agro". La competencia hispanohablante es argentina y se centra en comunicación/redes (agrocomms, equivalente) o en formación de vendedores (Onocko). El que mejor ejecuta "IA en el agro" es brasileño.

---

## 2. Reels con más rendimiento y por qué funcionan

Ratio de likes/vistas como medida comparable (no hay más datos públicos fiables).

| # | Cuenta | Vistas | Likes | Likes/vistas | Formato | Tema |
|---|---|---|---|---|---|---|
| 1 | vitorzalves | 250 mil | 2.152 | 0,9 % | Charla en escenario, motivacional (2024) | Éxito personal. No aplicable a AGROFLOW |
| 2 | equivalente.agro | 58,4 mil | 133 | 0,2 % | Vídeo de marca de agencia | Probablemente promocionado |
| 3 | equivalente.agro (colab con Matec) | 46,2 mil | 34 | 0,07 % | Anuncio de producto | Probablemente promocionado. **Sí genera comentarios de compra** |
| 4 | vitorzalves | 24,3 mil | 701 | 2,9 % | Caso real + pantalla de IA en WhatsApp | Pérdida de 600 mil en papaya |
| 5 | vitorzalves | 21,9 mil | 419 | 1,9 % | Hablando a cámara + metáfora visual + dato | Precio del café vs coste |
| 6 | vitorzalves | 16,8 mil | 502 | 3,0 % | Hablando a cámara en campo + dato normativo | Impuesto nuevo para productores |
| 7 | agrocomms | 15,3 mil | 167 | 1,1 % | Paisaje + texto + audio en tendencia | Qué les pasa a los clientes al empezar en redes |
| 8 | agrocomms | 15 mil | 335 | 2,2 % | Paisaje + texto + música | 5 cosas que aprendí siendo hijo de productor |
| 9 | agrocomms | 14,9 mil | 236 | 1,6 % | Paisaje + texto + música | 4 verdades que nadie en el agro quiere admitir |
| 10 | vitorzalves | 12,8 mil | 312 | 2,4 % | Gag visual (móvil "sirve" café) | Homenaje al productor, para compartir |
| 11 | agrocomms | 9,2 mil | 243 | 2,6 % | Paisaje + texto | "Pensé que las redes no eran para el agro..." caso de cliente |
| 12 | vitorzalves | 5,5 mil | 87 | 1,6 % | Caso real en coche + IA en WhatsApp | Consumo de mineral por sector |
| 13 | sergioonocko | 3,4 mil | 13 | 0,4 % | Hablando a cámara en oficina | Vendedores que dependen del jefe |
| 14 | sergioonocko | 1,5 mil | 17 | 1,1 % | Hablando a cámara | Prospección sin método |
| 15 | sergioonocko | 0,9 mil | 11 | 1,2 % | Hablando a cámara en balcón | Ventas perdidas por falta de seguimiento |

Detalle completo de cada reel (hook, texto en pantalla, cortes, audio, CTA, comentarios) en `reels-analizados.json`.

---

## 3. Patrones que se repiten en lo que funciona

### Hooks
- **Pérdida concreta + pregunta** (Vitor: "Perdí 600 mil con este papayo. ¿Se recupera la pérdida?"). Número grande + duda abierta en los 2 primeros segundos.
- **Dato de mercado reciente + "¿y nuestro beneficio?"** (café -9,92 % en noviembre).
- **Creencia que se rompe** (agrocomms: "Pensé que las redes no eran para el agro hasta que vi estos números").
- **Lista con promesa de verdad incómoda** ("4 verdades que nadie en el agro quiere admitir", "5 cosas que aprendí siendo hijo de un productor").
- **Pregunta de dolor de equipo** (Onocko: "¿Tu equipo colecciona vistos de WhatsApp?"). Muy alineado con AGROFLOW, pero ejecutado con poco ritmo y rinde poco.
- **Gag visual sin palabras** (móvil encima de una taza como si sirviera café). Para la pausa del scroll, no explica nada.

Siempre hay **dos capas de hook**: titular fijo arriba (texto grande) + primera frase hablada distinta. El titular resume la tensión, la voz la abre.

### Cortes y ritmo
- **Vitor** (el que mejor retiene): cambio de plano cada 2-3 s. Alterna a cámara → B-roll del objeto del que habla (papayas, café, camión de grano) → inserto de pantalla. Usa jump cuts sin transición; los insertos de pantalla entran con fondo desenfocado del plano anterior.
- **agrocomms**: un único plano lento de paisaje (fardos, cultivo, cielo) sin cortes, 5-10 s. El vídeo es una "portada animada"; el contenido está en el texto del post. Funciona porque es barato de producir y la música lo sostiene.
- **Onocko**: plano fijo largo en oficina, sin B-roll. Una sola técnica de interrupción: arranca en blanco y negro (tomando mate) y pasa a color con el titular. Resultado: retención baja.

### Transiciones
- Jump cut seco (la mayoría).
- **Desenfoque del plano + tarjeta encima** (pantalla de WhatsApp, gráfico, nota de voz) con avatar circular del autor arriba: marca registrada de Vitor y lo más reutilizable para AGROFLOW.
- Paso de blanco y negro a color como interrupción (Onocko).
- Zoom suave sobre la tarjeta de datos.

### Texto en pantalla
- Subtítulos palabra a palabra, 1-3 palabras, blanco en negrita con borde, centrados en el tercio inferior-medio; **la palabra importante en amarillo** (Vitor) o todo blanco (Onocko).
- **Titular fijo arriba** en caja (texto negro sobre fondo claro o amarillo sobre negro) durante todo el reel o la primera mitad.
- Etiquetas de prueba: "AUDIO PARA LA IA" con forma de onda, "LE PEDÍ A LA IA...".
- Datos con subrayado de color: ingreso en verde, gasto en rojo. Iconos simples (taza llena/vacía para coste y beneficio).
- Fuente del dato escrita pequeña bajo el titular ("Indicador Cepea... no es mi precio"). Aumenta la credibilidad con público escéptico.

### Música y audio
- **Vitor y Onocko**: "Audio original" (su voz). Música, si la hay, muy baja.
- **agrocomms**: canciones conocidas o en tendencia como único audio (instrumental de "Circles" de Post Malone; "Corazón" de Los Auténticos Decadentes; un audio en tendencia de otro creador).
- **Aviso para AGROFLOW**: las cuentas de empresa o creador con fines comerciales tienen limitada la música comercial en Instagram. Usa la Sound Collection de Meta, bibliotecas libres de derechos o audios en tendencia que Instagram te deje usar en tu cuenta. No metas en el montaje de Claude Code canciones comerciales descargadas.

### CTA y comentarios de leads
- **Comentario-pregunta de opinión** ("¿Venderías el buey a 500?", "¿Crees que va a sobrar algo?"): genera muchos comentarios, casi nunca leads.
- **Comentario fijado del autor que abre la siguiente pieza** (Vitor: "¿Quieres que te enseñe cómo monté este informe?"). Es el mejor puente hacia un lead con este tipo de contenido.
- **Palabra clave** ("Comentá SEGUIMIENTO / EQUIPO / MENSAJES y te cuento cómo empezar", Onocko). Buena mecánica, pero en sus reels no se ven comentarios: falta alcance y el hook no para el scroll.
- **"Escríbeme por DM"** (agrocomms): CTA débil, comentarios casi nulos.
- **Comentarios de compra reales solo aparecieron en un anuncio de producto con precio pendiente** (Matec: "Valor, formas de pago y envío", "¿Me pasarías el valor...?"). Cuando el vídeo muestra algo concreto y no dice el precio, la gente pregunta.
- En Vitor aparece "Necesito hablar con usted" en el reel más viral: el alcance masivo trae algún lead aunque el tema no sea comercial.

**Lectura honesta**: en este nicho casi ningún reel orgánico genera comentarios de leads visibles. Los leads llegan por DM o WhatsApp, fuera de lo que se ve. La métrica a seguir en AGROFLOW no son los comentarios, sino los DM y las palabras clave recibidas.

---

## 4. El hueco que puede ocupar AGROFLOW

| Hueco | Por qué nadie lo ocupa | Cómo ocuparlo |
|---|---|---|
| **España** | Toda la competencia de contenido hispanohablante es argentina; agromarketing_es hace contenido de equipo, no educativo | Ejemplos con cultivos, ferias (FIMA, Fruit Attraction), zonas y vocabulario de España |
| **Demostrar el sistema, no hablar de él** | Onocko habla de seguimiento sin enseñar nada; Vitor sí enseña la IA, pero para producción, no para ventas | Formato "le pedí a mi sistema...": pantalla real de Airtable/WhatsApp mostrando presupuestos sin seguimiento, recordatorios automáticos, etc. (datos de demo anonimizados) |
| **Gerente de empresa agro, no productor** | Vitor habla al productor; agrocomms, a empresas pequeñas sobre redes | Hablar del presupuesto de la cosechadora que nadie siguió, del distribuidor con consultas en tres canales |
| **Sin cámara pero con prueba** | agrocomms demuestra que se puede tener alcance sin salir en cámara, pero sin prueba | Combinar paisaje/B-roll de campo + pantalla + voz en off (encaja con la preferencia de Maykel) |

---

## 5. Qué copiar y qué no

**Adoptar (mecánica, no contenido)**: doble capa de hook, subtítulos con palabra clave en color, insertos de pantalla sobre fondo desenfocado, fuente del dato en pantalla, comentario fijado que abre la siguiente pieza, CTA de palabra clave.

**Evitar**: copiar frases o temas tal cual (se nota y no te diferencia), estadísticas sin fuente (por ejemplo "7 de cada 10 ventas se pierden por falta de seguimiento": aparece en Onocko sin fuente; no la uses sin verificarla), música comercial, reels de "sobre nosotros" de agencia (rinden con anuncios, no en orgánico), temas ajenos a vender más o ahorrar tiempo.

## 6. KPIs para probar
Durante 4 semanas, con 3 reels por semana (uno por plantilla A, B y D):
- Vistas a 7 días y ratio de likes/vistas frente a la media de este informe (~2 %).
- Número de comentarios con la palabra clave + DM recibidos por reel.
- Diagnósticos Comerciales Agro solicitados (Airtable).
