"""Pronúncia de cada sílaba DENTRO da palavra (IPA), para a "palavra silabada" do Banco de Áudio.

O som isolado de uma sílaba (silaba_ra = "RÁ", com R forte e tônica) não serve para todas as palavras:
em PE-RA o R é fraco, em CA-SA o S soa Z e em PE-RA o E é fechado. O E e o O da sílaba final ficam fechados como se escrevem
(GA-TO = "ga-tô", LEI-TE = "lei-tê"), sem virar "u"/"i": a criança está aprendendo a ler sílaba por sílaba.
Aqui cada sílaba recebe a pronúncia que ela tem naquela palavra; só a sílaba tônica leva acento (ˈ).
Regras do português do Brasil + tabela manual (ferramentas/pronuncia_palavras.json) para o que a escrita não diz
(E/O abertos ou fechados na tônica, tônica irregular, X com som de KS)."""
import json, os, re, unicodedata

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VOGAIS = 'aeiouáéíóúâêôãõàü'
ACENTO = 'áéíóúâêô'
_ONSET = ['ch', 'lh', 'nh', 'qu', 'gu', 'br', 'bl', 'cr', 'cl', 'dr', 'fr', 'fl', 'gr', 'gl', 'pr', 'pl', 'tr', 'tl', 'vr',
          'b', 'c', 'ç', 'd', 'f', 'g', 'h', 'j', 'k', 'l', 'm', 'n', 'p', 'r', 's', 't', 'v', 'w', 'x', 'y', 'z']
_ACENTUADA = {'á': 'a', 'à': 'a', 'â': 'ɐ', 'é': 'ɛ', 'ê': 'e', 'í': 'i', 'ó': 'ɔ', 'ô': 'o', 'ú': 'u', 'ã': 'ɐ̃', 'õ': 'õ', 'ü': 'u'}
_NASAL = {'a': 'ɐ̃', 'ɐ': 'ɐ̃', 'ɛ': 'ẽ', 'e': 'ẽ', 'i': 'ĩ', 'ɔ': 'õ', 'o': 'õ', 'u': 'ũ'}
_TAB = {'é': 'ɛ', 'ê': 'e', 'ó': 'ɔ', 'ô': 'o'}

def carregar_tabela():
    p = os.path.join(RAIZ, 'ferramentas', 'pronuncia_palavras.json')
    if not os.path.exists(p): return {'vogal': {}, 'palavras': {}}
    d = json.load(open(p, encoding='utf-8')); d.setdefault('vogal', {}); d.setdefault('palavras', {}); return d

def tonica(silabas):
    """Igual ao Nucleo.tonica do jogo."""
    S = [s.upper() for s in silabas]
    for i, s in enumerate(S):
        if re.search('[ÁÉÍÓÚÂÊÔ]', s): return i
    for i, s in enumerate(S):
        if re.search('[ÃÕ]', s): return i
    if len(S) == 1: return 0
    if re.search('(A|E|O|AS|ES|OS|AM|EM|ENS)$', ''.join(S)): return len(S) - 2
    return len(S) - 1

def _termina_vogal(s):
    return bool(s) and s[-1] in VOGAIS

def ipa_silaba_na_palavra(silabas, i, t, qual_tonica=None):
    s = silabas[i].lower(); prev = silabas[i - 1].lower() if i > 0 else ''; nxt = silabas[i + 1].lower() if i + 1 < len(silabas) else ''
    tonica_ = (i == t); final = (i == len(silabas) - 1); pos = i > t
    on = next((o for o in _ONSET if s.startswith(o) and len(s) > len(o) and (o not in ('qu', 'gu') or s[len(o)] in VOGAIS)), '')
    r = s[len(on):]
    if not r or r[0] not in VOGAIS: return None
    # ---- vogal (núcleo)
    v = r[0]; resto = r[1:]; v_escrita = v   # C/G antes de E/I (CIA, GIA): decide pela letra escrita, antes do ditongo
    # ditongos crescentes do tipo "ia", "ua" (GUA já tratado pelo onset)
    pre = ''
    if v in 'iu' and resto[:1] and resto[0] in VOGAIS and not (resto[0] in 'iu'):
        pre = 'j' if v == 'i' else 'w'; v = resto[0]; resto = resto[1:]
    if v in _ACENTUADA and v not in 'aeiou': nuc = _ACENTUADA[v]
    elif tonica_:
        nuc = {'a': 'a', 'i': 'i', 'u': 'u'}.get(v) or _TAB.get(qual_tonica or '', 'e' if v == 'e' else 'o')
    elif pos and final and resto in ('', 's'):   # átona final: E e O fechados como se escreve (GA-TO = "ga-tô",
        nuc = {'a': 'ɐ', 'e': 'e', 'o': 'o', 'i': 'i', 'u': 'u'}[v]   # LEI-TE = "lei-tê"; antes era "tu"/"tchi", decisão do responsável em 12/12/2026)
    elif i == 0 and v == 'e' and on == '' and resto in ('s', 'x'):   # ES-CO-LA, ES-PE-LHO: "is"
        nuc = 'i'
    else:                 # pretônica (ou átona no meio): vogais fechadas
        nuc = {'a': 'a', 'e': 'e', 'o': 'o', 'i': 'i', 'u': 'u'}[v]
    # ---- ditongo decrescente e coda
    glide = ''
    if resto[:1] in ('i', 'u') and (len(resto) == 1 or resto[1] in 'smnrlz'):
        glide = 'j' if resto[0] == 'i' else 'w'; resto = resto[1:]
        if nuc == 'o' and glide == 'w': glide = ''   # OU → ô (como se fala: "pegô" → "pegou" com O fechado)
    if resto[:1] == 'o' and nuc == 'ɐ̃': glide = 'w̃'; resto = resto[1:]          # ÃO
    if resto[:1] == 'e' and nuc in ('ɐ̃', 'õ'): glide = 'j̃'; resto = resto[1:]     # ÃE, ÕE
    coda = ''
    if resto in ('m', 'n', 'ms', 'ns'):
        if nuc in ('e', 'ɛ') and resto.startswith('m') and final: nuc, glide = 'ẽ', 'j̃'
        elif nuc in ('a', 'ɐ') and resto.startswith('m') and final and not tonica_: nuc, glide = 'ɐ̃', 'w̃'   # -AM átono: "bateram"
        else: nuc = _NASAL.get(nuc, nuc)
        coda = 's' if resto.endswith('s') else ''
        resto = ''
    # Tônica antes de M, N ou NH na sílaba seguinte: no Brasil a vogal sai pelo nariz (CA-MA = "cã-ma",
    # BA-NA-NA = "ba-nã-na", CAS-TA-NHA = "cas-tã-nha"). Sem isso a sílaba isolada não soa como dentro da palavra.
    # Só A, E e O: no I e no U a diferença quase não se ouve e a sílaba isolada ficava estranha.
    if tonica_ and not glide and not coda and resto == '' and nuc in ('a', 'ɐ', 'e', 'ɛ', 'o', 'ɔ') and re.match('(nh|m|n)[aeiouáéíóúâêôãõ]', nxt):
        nuc = _NASAL[nuc]
    for ch in resto:
        if ch in 'sz':
            if not (nxt[:1] == 's'): coda += 's'        # OS-SO: o S dobrado soa uma vez só
        elif ch == 'r':
            if not (nxt[:1] == 'r'): coda += 'ɾ'        # CA-CHOR-RO: o RR soa uma vez só
        elif ch == 'l': coda += 'w'
        elif ch == 'x': coda += 'ks'
        else: return None
    # ---- consoante inicial (depende da vizinhança)
    antes_i = nuc in ('i', 'ĩ') and not pre
    ant_c = prev[-1:] if prev else ''
    if on == 'r':
        oi = 'ʁ' if (i == 0 or (ant_c and ant_c not in VOGAIS)) else 'ɾ'        # R fraco só entre vogais
    elif on == 's':
        oi = 'z' if (i > 0 and _termina_vogal(prev)) else 's'                    # S entre vogais = Z
    elif on in ('qu', 'gu'):
        oi = ('k' if on == 'qu' else 'g') + ('' if v in 'eéêií' else 'w')
    elif len(on) == 2 and on[1] in 'rl' and on not in ('lh', 'nh', 'ch'):
        oi = {'b': 'b', 'c': 'k', 'd': 'd', 'f': 'f', 'g': 'g', 'p': 'p', 't': 't', 'v': 'v'}[on[0]] + ('ɾ' if on[1] == 'r' else 'l')
    else:
        dur = v_escrita in 'eiéêí'
        oi = {'b': 'b', 'c': 's' if dur else 'k', 'ç': 's', 'd': 'dʒ' if antes_i else 'd', 'f': 'f', 'g': 'ʒ' if dur else 'g',
              'h': '', 'j': 'ʒ', 'k': 'k', 'l': 'l', 'm': 'm', 'n': 'n', 'p': 'p', 't': 'tʃ' if antes_i else 't', 'v': 'v',
              'w': 'w', 'x': 'ʃ', 'y': 'j', 'z': 'z', 'ch': 'ʃ', 'lh': 'ʎ', 'nh': 'ɲ', '': ''}[on]
    return ('ˈ' if tonica_ else '') + oi + pre + nuc + glide + coda

def ipa_palavra(palavra, silabas, tab=None):
    tab = tab or carregar_tabela(); P = palavra.upper()
    esp = tab['palavras'].get(P, {})
    if esp.get('ipa'): return list(esp['ipa'])
    t = esp.get('tonica', tonica(silabas))
    q = tab['vogal'].get(P)
    out = []
    for i in range(len(silabas)):
        x = ipa_silaba_na_palavra(silabas, i, t, q if i == t else None)
        if x is None: return None
        out.append(x)
    return out

LEITURA = {'tʃ': 'tch', 'dʒ': 'dj', 'ɐ̃': 'ã', 'w̃': 'u', 'j̃': 'i', 'ɾ': 'r', 'ʁ': 'rr', 'ʃ': 'ch', 'ʒ': 'j', 'ɲ': 'nh', 'ʎ': 'lh',
           'ɛ': 'é', 'ɔ': 'ó', 'e': 'ê', 'o': 'ô', 'ɐ': 'a', 'k': 'c', 'j': 'i', 'w': 'u', 'ˈ': ''}
_RX = re.compile('|'.join(sorted(map(re.escape, LEITURA), key=len, reverse=True)))
def leitura(ipa):
    """Grafia aproximada para revisão humana: ɾa → 'ra' (R fraco), ʁa → 'rra', zɐ → 'za'. Tônica em MAIÚSCULAS."""
    t = _RX.sub(lambda m: LEITURA[m.group(0)], unicodedata.normalize('NFC', ipa))
    return t.upper() if ipa.startswith('ˈ') else t

# ----------------------------------------------------------------------------- recorte da palavra silabada nas pausas
def dividir(x, taxa, n, pausa_min_ms=110):
    """Divide a fala "pê … ra" (sílabas separadas por pausas) em n pedaços, cortando no meio das n-1 maiores pausas.
    Devolve a lista de trechos ou None se não achar pausas suficientes."""
    import numpy as np
    if n == 1: return [x]
    hop = int(.01 * taxa)
    rms = np.array([np.sqrt(np.mean(x[i:i + hop] ** 2) + 1e-12) for i in range(0, len(x) - hop, hop)])
    lim = rms.max() * 10 ** (-38 / 20)
    som = rms > lim
    idx = np.where(som)[0]
    if len(idx) < 2: return None
    a0, a1 = idx[0], idx[-1]
    pausas = []; i = a0
    while i < a1:
        if not som[i]:
            j = i
            while j < a1 and not som[j]: j += 1
            if (j - i) * 10 >= pausa_min_ms: pausas.append((j - i, i, j))
            i = j
        else: i += 1
    if len(pausas) < n - 1: return None
    cortes = sorted((i + j) // 2 for _, i, j in sorted(pausas, reverse=True)[:n - 1])
    lim_amostra = [0] + [c * hop for c in cortes] + [len(x)]
    partes = [x[lim_amostra[k]:lim_amostra[k + 1]] for k in range(n)]
    for p in partes:
        r = np.array([np.sqrt(np.mean(p[i:i + hop] ** 2) + 1e-12) for i in range(0, max(1, len(p) - hop), hop)])
        if (r > lim).sum() * 10 < 50: return None   # pedaço sem som: corte errado
    return partes

def ipa_azure(ipa):
    """IPA → símbolos que o Azure aceita em pt-BR (tabela "pt-BR" em learn.microsoft.com, speech-ssml-phonetic-sets).
    O Azure IGNORA o que não está na tabela, e a sílaba sai errada: o "a" final reduzido ɐ (LHA de ORELHA saía "ia")
    e o R forte ʁ (no Azure é x). Também só aceita o til combinante e o 'g' comum (não o ɡ fonético)."""
    t = unicodedata.normalize('NFD', ipa).replace('ɡ', 'g').replace('ʁ', 'x')
    return re.sub('ɐ(?!\u0303)', 'a', t)

def ssml_silabado(ipas, grafias, pausa_ms=450):
    """Corpo SSML para o Azure: cada sílaba com a pronúncia exata, separadas por pausa."""
    from xml.sax.saxutils import escape
    partes = []
    for k, (ipa, g) in enumerate(zip(ipas, grafias)):
        if k: partes.append(f"<break time='{pausa_ms}ms'/>")
        partes.append(f"<phoneme alphabet='ipa' ph='{escape(ipa_azure(ipa))}'>{escape(g.lower())}</phoneme>")
    return ''.join(partes)

# ----------------------------------------------------------------------------- sílabas de início fraco (R fraco, LH, NH)
# Depois de uma pausa, a voz engole o R fraco ("o … re … lha" saía "o … e … ia"): na fala ele só existe ENTRE vogais.
# Então essas sílabas são faladas junto com a vogal que vem antes NA PRÓPRIA PALAVRA ("oˈɾe", "eʎa") e a vogal de
# apoio é cortada logo antes da consoante: fica o pedaço da própria palavra, com a consoante inteira.
ONSET_FRACO = ('ɾ', 'ʎ', 'ɲ')
_VOGAL_IPA = 'aeiouɛɔɐ'

def precisa_portador(ipas, j):
    return j > 0 and ipas[j].replace('ˈ', '').startswith(ONSET_FRACO)

def ipa_portador(ipas, j):
    """'o' + 'ˈɾe' → 'oˈɾe'. A vogal de apoio é a última vogal da sílaba anterior (sem semivogal nem coda)."""
    ant = unicodedata.normalize('NFD', ipas[j - 1]).replace('ˈ', '')
    vog = [c for c in ant if c in _VOGAL_IPA]
    v = vog[-1] if vog else 'a'
    alvo = ipas[j]
    return (v + alvo) if 'ˈ' in alvo else ('ˈ' + v + alvo)

def ssml_portador(ipas, j, grafias):
    from xml.sax.saxutils import escape
    return f"<phoneme alphabet='ipa' ph='{escape(ipa_azure(ipa_portador(ipas, j)))}'>{escape(grafias[j].lower())}</phoneme>"

def cortar_por_visemas(x, taxa, visemas):
    """Corte EXATO da vogal de apoio com os instantes dos fonemas que o Azure informa (eventos de visema do Speech SDK).
    visemas: [(segundos desde o começo do áudio, id)]; id 0 é silêncio. Em "oˈɾe" vêm: o, ɾ, e → corta logo antes do
    2º som (a consoante). Funciona onde a energia não ajuda: LH, NH e o R fraco quase não baixam o volume depois da vogal.
    Devolve None se a sequência não fizer sentido (aí o corte volta a ser pela energia)."""
    import numpy as np
    seq = []
    for t, i in sorted(visemas):
        if i == 0: continue
        if seq and seq[-1][1] == i: continue        # mesmo visema repetido = mesmo som
        seq.append((t, i))
    if len(seq) < 3: return None                    # vogal de apoio, consoante e vogal da sílaba
    t0, ini = seq[0][0], seq[1][0]
    dur = len(x) / taxa
    if ini - t0 < .03 or ini > dur - .12: return None
    c = max(0, int((ini - .006) * taxa))            # 6 ms antes: não come o começo do toque do R
    y = np.asarray(x[c:], dtype='float32').copy()
    n = min(len(y) // 4, int(taxa * .004))
    if n > 0: y[:n] *= np.linspace(0, 1, n)
    return y

def cortar_portador(x, taxa):
    """Corta a vogal de apoio de "oˈɾe": acha o pico da 1ª vogal, o vale da consoante e corta onde a energia começa a
    cair (início da consoante). Devolve o trecho da consoante em diante, ou None se não achar o vale."""
    import numpy as np
    hop = max(1, int(.005 * taxa)); w = int(.02 * taxa)
    if len(x) < w * 6: return None
    env = np.array([np.sqrt(np.mean(x[i:i + w] ** 2) + 1e-12) for i in range(0, len(x) - w, hop)])
    env = np.convolve(env, np.ones(3) / 3, mode='same')
    alto = np.where(env > 0.3 * env.max())[0]
    if len(alto) < 4: return None
    a, b = alto[0], alto[-1]
    if b - a < 12: return None
    p1 = a + int(np.argmax(env[a:a + max(3, int((b - a) * .4))]))
    meio = a + (b - a) // 2
    p2 = meio + int(np.argmax(env[meio:b + 1]))
    if p2 <= p1 + 3: return None
    val = p1 + int(np.argmin(env[p1:p2 + 1]))
    if env[val] > 0.85 * min(env[p1], env[p2]): return None      # sem vale: a consoante não apareceu
    c = next((k for k in range(p1, val + 1) if env[k] < 0.6 * env[p1]), val)
    ini = max(0, c * hop)
    y = x[ini:].copy()
    n = min(len(y) // 4, int(taxa * .008))
    if n > 0: y[:n] *= np.linspace(0, 1, n)
    return y
