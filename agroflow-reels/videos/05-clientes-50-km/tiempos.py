"""Tiempos del vídeo 5: un solo sitio para el mapa, los rótulos, la música, los sonidos y los subtítulos.
El plan (tiempos-plan.json) está escrito con una voz prevista, al ritmo de la Voz AGROFLOW del vídeo 3. Cuando hay voz de verdad (voz-palabras.json, tiempos de cada palabra en el audio),
las frases se colocan con las pausas del plan y todo lo demás se estira o se encoge entre las palabras que mandan. Escribe tiempos.json y palabras-pelicula.json. Uso: python3 tiempos.py"""
import json, os, re
A = os.path.dirname(os.path.abspath(__file__)) + '/'
# frase y segundo del plan en que empieza
FRASES = [('Dibuja un círculo de cincuenta kilómetros alrededor de tu almacén.', .15), ('Dentro hay fincas que ya te compran.', 4.45), ('Otras te pidieron precio y se enfriaron.', 6.70),
          ('De las demás no sabes ni quién las lleva.', 9.60), ('Quizá no te faltan clientes.', 12.80), ('Te falta la lista.', 14.75), ('Apunta quién lleva cada finca, qué cultiva y cuándo hablasteis por última vez.', 16.80),
          ('Y empieza por las que ya te pidieron precio.', 21.85), ('¿Lo vemos en tu zona?', 25.70), ('Escríbeme por privado.', 27.30)]
# palabras que mandan: (frase, palabra dentro de la frase, 'i' inicio o 'f' final)
MANDAN = [(0, 0, 'i'), (0, 4, 'f'), (0, 9, 'f'), (1, 0, 'i'), (1, 2, 'i'), (1, 6, 'i'), (2, 0, 'i'), (2, 3, 'f'), (2, 6, 'i'), (2, 6, 'f'), (3, 2, 'i'), (3, 8, 'i'), (4, 0, 'i'), (4, 4, 'f'), (5, 0, 'i'), (5, 3, 'i'), (6, 0, 'i'),
          (6, 1, 'i'), (6, 5, 'i'), (6, 8, 'i'), (6, 10, 'i'), (6, 12, 'f'), (7, 0, 'i'), (7, 3, 'i'), (7, 8, 'f'), (8, 0, 'i'), (8, 4, 'f'), (9, 0, 'i'), (9, 2, 'f')]

def prevista(frase, t):
    o = []
    for p in frase.split():
        d = .14 * max(1, len(re.findall(r'[aeiouáéíóúü]+', p.lower().replace('qu', 'q')))) * (1.12 if p[-1] in '.,?' else .97); o.append(dict(text=p, start=round(t, 3), end=round(t + d, 3))); t += d + .078 + (.10 if p[-1] == ',' else 0)
    return o
PLAN = [prevista(f, t) for f, t in FRASES]

def de_verdad():
    W = json.load(open(A + 'voz-palabras.json')); T = [p for f, _ in FRASES for p in f.split()]; lim = lambda s: re.sub(r'[^\wáéíóúüñ]', '', s.lower())
    assert [lim(w['text']) for w in W] == [lim(p) for p in T], 'la voz no dice exactamente el guion'
    o, k, fin, tramos = [], 0, 0., []
    for i, g in enumerate(PLAN):
        w = W[k:k + len(g)]; k += len(g); ini = PLAN[0][0]['start'] if i == 0 else fin + PLAN[i][0]['start'] - PLAN[i - 1][-1]['end']; mas = ini - w[0]['start']
        o.append([dict(text=p['text'], start=round(q['start'] + mas, 3), end=round(q['end'] + mas, 3)) for p, q in zip(g, w)]); fin = o[-1][-1]['end']; tramos.append(dict(de=0. if i == 0 else round((W[k - len(g) - 1]['end'] + w[0]['start']) / 2, 3), a=round((w[-1]['end'] + W[k]['start']) / 2, 3) if k < len(W) else w[-1]['end'] + .5, mas=round(mas, 3)))   # se corta en mitad de cada pausa
    return o, tramos

def main():
    real = os.path.exists(A + 'voz-palabras.json'); V, tramos = de_verdad() if real else (PLAN, None)
    e = lambda G, m: G[m[0]][m[1]]['start' if m[2] == 'i' else 'end']; pares = [(0., 0.)] + [(e(PLAN, m), e(V, m)) for m in MANDAN]
    assert all(b[0] > a[0] and b[1] > a[1] for a, b in zip(pares, pares[1:]))
    def amolda(t):
        if t >= pares[-1][0]: return t - pares[-1][0] + pares[-1][1]
        for (a, x), (b, y) in zip(pares, pares[1:]):
            if t <= b: return x + (t - a) / (b - a) * (y - x)
    P = json.load(open(A + 'tiempos-plan.json')); T = dict(nota='Generado por tiempos.py. No se edita a mano: el plan está en tiempos-plan.json.', voz=tramos, real=real); r = lambda t: round(amolda(t), 3)
    def pasa(x): return r(x) if isinstance(x, (int, float)) else [pasa(y) for y in x]
    for k, v in P['fijos'].items(): T[k] = v
    for k, v in P['sucesos'].items(): T[k] = pasa(v)
    T['voz_frase5'] = V[4][0]['start']; T['voz_fin'] = V[-1][-1]['end']
    for k in ('camara', 'luz'): T[k] = [[r(c[0]), *c[1:]] for c in P[k]]
    json.dump(T, open(A + 'tiempos.json', 'w'), ensure_ascii=False, separators=(',', ':')); json.dump([w for g in V for w in g], open(A + 'palabras-pelicula.json', 'w'), ensure_ascii=False, indent=0)
    print('voz real' if real else 'voz prevista', '· dura %.2f s' % T['dur']); [print('%5.2f–%5.2f  %s' % (g[0]['start'], g[-1]['end'], ' '.join('%s@%.2f' % (w['text'], w['start']) for w in g))) for g in V]
if __name__ == '__main__': main()
