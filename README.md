# AGROFLOW™ — Landing page

Landing de captación de AGROFLOW™ (ingeniería comercial para empresas agrícolas en España),
portada desde Google AI Studio a un proyecto **Vite + React + Tailwind** listo para **GitHub Pages**.

Cada solicitud del autodiagnóstico se envía a **Airtable** (base *AGROFLOW CRM*, tabla **Leads**)
mediante el webhook de una automatización. El código también admite **Formspree** (copia por email y
confirmación de que la solicitud ha llegado), ahora desactivado.

## Desarrollo local

```bash
npm install
cp .env.example .env.local   # rellena las dos URLs (opcional en local)
npm run dev                   # http://localhost:3000
npm run build && npm run preview
```

Si no defines ninguna variable, en `npm run dev` el lead solo se muestra en la consola; en una web compilada
el formulario muestra un error.

## 1. Formspree (email) — desactivado

No lo actives en la web publicada hasta tener su contrato de encargado del tratamiento (art. 28 RGPD).
Al activarlo, añade Formspree a la Política de Privacidad y al texto del formulario, y
`VITE_FORMSPREE_ENDPOINT` al paso `npm run build` de `.github/workflows/deploy.yml`.

1. Crea un formulario en <https://formspree.io> con el email donde quieres recibir los leads.
2. Copia el endpoint (`https://formspree.io/f/xxxxxxx`) → variable `VITE_FORMSPREE_ENDPOINT`.

La web solo muestra «Solicitud recibida» cuando Formspree responde que la tiene. Si falla, muestra un
error y un enlace de WhatsApp. Airtable no puede confirmarlo porque el navegador no puede leer su
respuesta: sin `VITE_FORMSPREE_ENDPOINT`, la web dice «Solicitud enviada» y sugiere avisar por WhatsApp.

## 2. Airtable (CRM)

La base **AGROFLOW CRM** ya tiene la automatización **"Landing AGROFLOW → Nuevo Lead"**
(*When webhook received* → *Create record* en **Leads**). Su URL es la que va en `VITE_AIRTABLE_WEBHOOK_URL`.

Datos que envía la landing y dónde acaban:

| Clave del webhook | Campo en Leads |
|-------------------|----------------|
| `empresa`         | Empresa        |
| `nombre`          | Contacto       |
| `telefono`        | Teléfono       |
| `email`           | Email          |
| `provincia`       | Provincia      |
| `tipo`            | Sector (valor exacto de la opción) |
| `cargo`           | Cargo          |
| `canal`           | Canal de Seguimiento Preferido |
| `reto`, `utm_source`, `utm_campaign` | Notas (puntuación, nivel, respuestas y fuga estimada) |
| —                 | Fuente Lead = "Web / Formulario", Estado = "Nuevo", Origen del Diagnóstico = "Web / Landing page", Consentimiento datos = ✓, Fecha Entrada = fecha de ejecución (fijos en la automatización) |

Después de crear el registro, la misma automatización envía un email de aviso a
`espinosatoledom99@gmail.com` (el email de la cuenta de Airtable; Airtable solo envía a colaboradores de la base) con los datos principales del lead y un enlace al registro
(responder al email escribe directamente al lead).

El webhook solo acepta `application/json` o `application/x-www-form-urlencoded`; la landing envía
formulario (`URLSearchParams`) porque es el único de los dos que el navegador permite sin CORS.

## 3. Estadísticas de visitas (Cloudflare Web Analytics)

El token del sitio va en `VITE_CLOUDFLARE_ANALYTICS_TOKEN` (`.github/workflows/deploy.yml`). Si está vacío, la web
se publica sin estadísticas; en ese caso, quita también a Cloudflare de la Política de Privacidad.

- Los datos se ven en <https://dash.cloudflare.com> → **Web Analytics**.
- El sitio de Cloudflare debe incluir a los visitantes de la UE; si se excluyen, no se cuentan las visitas de España.
- Cloudflare no registra los parámetros UTM. La campaña de cada solicitud se ve en Airtable (campo Notas).

## 4. Publicar en GitHub Pages

1. En el repositorio: **Settings → Pages → Source: GitHub Actions**.
2. **Settings → Secrets and variables → Actions → Variables**: no hace falta crear nada.
   La URL del webhook de Airtable ya viene configurada en `.github/workflows/deploy.yml`
   (crea `VITE_AIRTABLE_WEBHOOK_URL` solo si quieres cambiarla).
3. Haz push a `main` (o ejecuta el workflow *Deploy to GitHub Pages* a mano). La web quedará en
   `https://<usuario>.github.io/<repositorio>/`.

### Dominio propio (www.agroflowes.com)

1. En el proveedor del dominio, crea un registro DNS **CNAME** con nombre `www` y valor
   `toledodigital80-eng.github.io`.
2. Para que `agroflowes.com` (sin www) también funcione, crea cuatro registros **A** en `@` con
   `185.199.108.153`, `185.199.109.153`, `185.199.110.153` y `185.199.111.153`.
3. En **Settings → Pages → Custom domain** escribe `www.agroflowes.com`, guarda y, cuando el
   certificado esté listo, marca **Enforce HTTPS**.

Al desplegar con GitHub Actions no hace falta archivo `CNAME`: el dominio se configura solo en Settings.

> Nota: al ser una web estática, ambas URLs son visibles en el código del navegador. No dan acceso
> de lectura a tu base; como mucho permiten crear leads, por eso el formulario incluye un honeypot anti-spam.
