import { DIAGNOSTIC_QUESTIONS } from '../data';
import { CompanySector, LeadSubmission } from '../types';

const FORMSPREE_ENDPOINT = import.meta.env.VITE_FORMSPREE_ENDPOINT as string | undefined;
const AIRTABLE_WEBHOOK_URL = import.meta.env.VITE_AIRTABLE_WEBHOOK_URL as string | undefined;

// Sin respuesta en este tiempo, el envío se da por fallido
const FORMSPREE_TIMEOUT_MS = 20_000;

// Valores exactos de las opciones "Sector" de la tabla Leads en Airtable
const SECTOR_LABELS: Record<CompanySector, string> = {
  maquinaria: 'Maquinaria agrícola',
  distribuidor: 'Distribuidor agrícola',
  fitosanitarios: 'Fitosanitarios',
  biofertilizantes: 'Biofertilizantes',
  riego: 'Riego',
  otro: 'Otro',
};

// Provincias tal y como están definidas en el campo "Provincia" de Airtable
export const PROVINCES = [
  'A Coruña', 'Álava', 'Albacete', 'Alicante', 'Almería', 'Asturias', 'Ávila', 'Badajoz', 'Baleares',
  'Barcelona', 'Burgos', 'Cáceres', 'Cádiz', 'Cantabria', 'Castellón', 'Ceuta', 'Ciudad Real', 'Córdoba',
  'Cuenca', 'Girona', 'Granada', 'Guadalajara', 'Guipúzcoa', 'Huelva', 'Huesca', 'Jaén', 'La Rioja',
  'Las Palmas', 'León', 'Lleida', 'Lugo', 'Madrid', 'Málaga', 'Melilla', 'Murcia', 'Navarra', 'Ourense',
  'Palencia', 'Pontevedra', 'Salamanca', 'Santa Cruz de Tenerife', 'Segovia', 'Sevilla', 'Soria',
  'Tarragona', 'Teruel', 'Toledo', 'Valencia', 'Valladolid', 'Vizcaya', 'Zamora', 'Zaragoza',
];

/**
 * Payload plano. Las claves coinciden con las que espera la automatización de Airtable
 * "Landing AGROFLOW → Nuevo Lead" (webhook → Create record en la tabla Leads).
 */
export interface LeadPayload {
  nombre: string;
  empresa: string;
  cargo: string;
  /** Valor exacto de la opción "Sector" en Leads */
  tipo: string;
  telefono: string;
  email: string;
  provincia: string;
  canal: string;
  /** Resumen del autodiagnóstico (va a "Notas" como reto comercial) */
  reto: string;
  origen: string;
  utm_source: string;
  utm_medium: string;
  utm_campaign: string;
  pagina: string;
  consentimiento: string;
  fecha: string;
}

function getUtmParams(): Pick<LeadPayload, 'utm_source' | 'utm_medium' | 'utm_campaign'> {
  const params = new URLSearchParams(window.location.search);
  return {
    utm_source: params.get('utm_source') ?? '',
    utm_medium: params.get('utm_medium') ?? '',
    utm_campaign: params.get('utm_campaign') ?? '',
  };
}

function buildDiagnosticSummary(lead: LeadSubmission): string {
  const lines = [
    `Autodiagnóstico web: ${lead.score}/${lead.maxScore} (${lead.healthLevel})`,
  ];
  if (lead.estimatedLostRevenue) {
    lines.push(`Fuga comercial estimada: ${lead.estimatedLostRevenue.toLocaleString('es-ES')} € / año`);
  }
  lines.push('', 'Respuestas:');
  for (const answer of lead.answers) {
    const question = DIAGNOSTIC_QUESTIONS.find((q) => q.id === answer.questionId);
    const option = question?.options[answer.selectedOptionIndex];
    if (question && option) {
      lines.push(`${question.id}. ${question.question}`, `   → ${option.text} (${option.score} pts)`);
    }
  }
  return lines.join('\n');
}

export function buildLeadPayload(lead: LeadSubmission): LeadPayload {
  return {
    nombre: lead.name.trim(),
    empresa: lead.company.trim(),
    cargo: lead.role,
    tipo: SECTOR_LABELS[lead.sector],
    telefono: lead.phone.trim(),
    email: lead.email.trim(),
    provincia: lead.province ?? '',
    canal: lead.followUpChannel ?? '',
    reto: buildDiagnosticSummary(lead),
    origen: 'Web / Landing page',
    ...getUtmParams(),
    pagina: window.location.href,
    consentimiento: lead.consent ? 'sí' : 'no',
    fecha: new Date().toISOString(),
  };
}

async function sendToFormspree(endpoint: string, payload: LeadPayload): Promise<void> {
  const res = await fetch(endpoint, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
    body: JSON.stringify({
      ...payload,
      _subject: `Nuevo lead AGROFLOW: ${payload.empresa}`,
      _replyto: payload.email,
    }),
    signal: AbortSignal.timeout(FORMSPREE_TIMEOUT_MS),
  });
  if (!res.ok) throw new Error(`Formspree respondió ${res.status}`);
}

async function sendToAirtable(webhookUrl: string, payload: LeadPayload): Promise<void> {
  // Los webhooks de Airtable no devuelven cabeceras CORS y solo aceptan JSON o formulario.
  // Se envía como formulario (application/x-www-form-urlencoded), que el navegador permite en no-cors.
  await fetch(webhookUrl, {
    method: 'POST',
    mode: 'no-cors',
    body: new URLSearchParams(payload as unknown as Record<string, string>),
  });
}

/**
 * - `confirmed`: Formspree ha respondido que tiene la solicitud.
 * - `unconfirmed`: solo se ha enviado a Airtable, cuya respuesta no se puede leer.
 */
export type SubmitResult = 'confirmed' | 'unconfirmed';

/**
 * Envía el lead a Formspree (email) y al webhook de Airtable (CRM) en paralelo.
 * Solo la respuesta de Formspree confirma la recepción: en no-cors, Airtable parece
 * correcto aunque devuelva un error. Lanza un error si la solicitud no se ha podido enviar.
 */
export async function submitLead(lead: LeadSubmission): Promise<SubmitResult> {
  const payload = buildLeadPayload(lead);

  if (!FORMSPREE_ENDPOINT && !AIRTABLE_WEBHOOK_URL) {
    if (import.meta.env.PROD) throw new Error('Ningún destino configurado para el formulario');
    console.warn('[AGROFLOW] Ningún destino configurado (VITE_FORMSPREE_ENDPOINT / VITE_AIRTABLE_WEBHOOK_URL). Lead:', payload);
    return 'confirmed';
  }

  const airtable = AIRTABLE_WEBHOOK_URL ? sendToAirtable(AIRTABLE_WEBHOOK_URL, payload) : undefined;

  if (!FORMSPREE_ENDPOINT) {
    await airtable;
    return 'unconfirmed';
  }

  // Un fallo de Airtable no bloquea la confirmación: la copia queda en Formspree.
  airtable?.catch((error) => console.error('[AGROFLOW] Error enviando lead a Airtable:', error));
  await sendToFormspree(FORMSPREE_ENDPOINT, payload);
  return 'confirmed';
}
