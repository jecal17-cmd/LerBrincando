#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Ler Brincando — gerar_audios.py  (v1.2)
Gera o Banco de Áudio (pasta audio/) que o jogo usa automaticamente.

NOVIDADES v1.2
  • Sílabas NUNCA soletradas: cada sílaba é escrita de forma pronunciável ("ve" → "vé", "nha" → "nhá",
    "pan" → "pân") e o script CONFERE o áudio: se detectar dois sons (sinal de "v, e"), tenta outras grafias.
    O que ainda falhar vai para audio/revisar.txt — corrija em ferramentas/pronuncias.json e rode de novo.
  • Fala mais calma (−15% na normal, −35% na lenta 🐢) e sem cortes: margem de silêncio antes e depois,
    corte de bordas relativo ao volume do próprio som (não come o "f", "s", "v" do começo/fim).
  • Bancos gerados pela v1.1 são atualizados automaticamente (sílabas, fonemas e margens).

MOTORES (--motor):  edge (padrão, vozes neurais Microsoft via edge-tts; uso pessoal) · azure (mesmas vozes, com licença
                    para publicar; precisa de AZURE_SPEECH_KEY) · kokoro (offline, Apache-2.0) · piper (offline, robótico)

Uso:
  Windows: duplo clique em gerar_audios.bat
  python gerar_audios.py                         # gera/atualiza tudo
  python gerar_audios.py --amostra               # 16 sons de teste em audio_amostra/
  python gerar_audios.py --tipos silaba,fonema   # só esses tipos (palavra, silaba, fonema, nome, frase, hist, frasejogo)
  python gerar_audios.py --refazer               # regera tudo do zero
  python gerar_audios.py --voz pt-BR-ThalitaMultilingualNeural
  python gerar_audios.py --velocidade -20%       # ainda mais calmo (edge)
  python gerar_audios.py --listar | --qc | --wikimedia
"""
import argparse, asyncio, io, json, os, re, shutil, subprocess, sys, time, unicodedata, urllib.request, urllib.parse, wave

VERSAO_GERADOR = 3   # (v1.5: E/O fechados nas sílabas isoladas e símbolos do Azure corrigidos → regerar os tipos silaba e silabado)
VOZ_NH = 'pt-BR-ThalitaMultilingualNeural'   # voz usada só nas sílabas com NH (motor azure)
RAIZ = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(RAIZ, 'ferramentas'))
import silabado as SIL                     # pronúncia de cada sílaba dentro da palavra (palavra silabada)
try:
    import consoantes as CONS              # som das consoantes contínuas (precisa de numpy e scipy)
except ImportError:
    CONS = None
PASTA = os.path.join(RAIZ, 'audio')
META_LUFS = -16.0
MARGEM_INI_MS, MARGEM_FIM_MS = 70, 160      # silêncio acrescentado antes/depois (evita som "comido" no início)
CONTINUAS = {'F': 'FA', 'V': 'VA', 'M': 'MA', 'N': 'NA', 'L': 'LA', 'S': 'SA', 'Z': 'ZA', 'J': 'JA', 'X': 'XA', 'NH': 'NHA', 'LH': 'LHA'}
ALONGADO = {'M': 'mmmmmm', 'N': 'nnnnnn', 'L': 'llllll', 'F': 'ffffff', 'V': 'vvvvvv', 'S': 'ssssss', 'Z': 'zzzzzz', 'X': 'chhhhhh', 'J': 'jjjjjj', 'NH': 'nhhhhh', 'LH': 'lhhhhh'}
WIKI_BUSCA = {'M': 'Bilabial nasal', 'N': 'Alveolar nasal', 'F': 'Voiceless labiodental fricative', 'V': 'Voiced labiodental fricative',
              'S': 'Voiceless alveolar sibilant', 'Z': 'Voiced alveolar sibilant', 'X': 'Voiceless postalveolar fricative',
              'J': 'Voiced postalveolar fricative', 'L': 'Alveolar lateral approximant', 'NH': 'Palatal nasal', 'LH': 'Palatal lateral approximant'}
VEL = {'edge': ('-15%', '-35%'), 'azure': ('-15%', '-35%'), 'kokoro': (0.88, 0.72), 'piper': (1.1, 1.4)}
VOGAL_TTS_ALT = {'Ã': ['ã', 'ãã', 'lã'], 'Á': ['á', 'aah'], 'Ê': ['ê', 'êê'], 'É': ['é', 'éé'], 'Í': ['í', 'ii'], 'Ô': ['ô', 'ôô'], 'Ó': ['ó', 'óó'], 'Ú': ['ú', 'uu']}

# ----------------------------------------------------------------------------- grafia pronunciável (igual ao nucleo.js → pronunciavel)
MONO_OK = {'SOL', 'MAR', 'MEL', 'SAL', 'GOL', 'PÃO', 'MÃO', 'PÉ', 'CHÁ', 'REI', 'BOI', 'PAU', 'BAÚ', 'TREM', 'FLOR', 'LUZ', 'PAZ', 'NÓS', 'VOZ', 'DOR', 'COR', 'MAL', 'MIL', 'SIM', 'NÃO', 'UM', 'COM', 'TEM', 'SÃO'}
VOG = 'AEIOUÁÉÍÓÚÂÊÔÃÕÀ'
AGUDO = {'A': 'Á', 'E': 'Ê', 'I': 'Í', 'O': 'Ô', 'U': 'Ú'}   # sílaba isolada: E e O fechados, como se fala no Brasil (TO = "tô")
CIRC = {'A': 'Â', 'E': 'Ê', 'O': 'Ô', 'I': 'Í', 'U': 'Ú'}
def pronunciavel(silaba, fechado=False):
    S = silaba.upper()
    if S in MONO_OK or re.search('[ÁÉÍÓÚÂÊÔÃÕÀ]', S): return S.lower()
    i = 0
    while i < len(S) and S[i] not in VOG: i += 1
    if i >= len(S): return S.lower()
    if i > 0 and S[i - 1:i + 1] in ('QU', 'GU') and i + 1 < len(S) and S[i + 1] in VOG: i += 1
    v = S[i]; v2 = S[i + 1] if i + 1 < len(S) else ''
    j = i; tab = CIRC if fechado else AGUDO
    if v + v2 in ('EI', 'EU', 'OU'): tab = CIRC
    elif v + v2 in ('AI', 'AU', 'OI', 'UI'): tab = AGUDO
    elif v in 'IU' and v2 and v2 in VOG: j = i + 1
    elif v2 in ('M', 'N') and not (i + 2 < len(S) and S[i + 2] in VOG): tab = CIRC
    return (S[:j] + tab.get(S[j], S[j]) + S[j + 1:]).lower()

def candidatos_silaba(s):
    """Grafias tentadas, em ordem, até o áudio sair como UM som só."""
    c = [pronunciavel(s), pronunciavel(s, True), s.lower() + '.', pronunciavel(s) + '!', s.lower()]
    return list(dict.fromkeys(c))

# ----------------------------------------------------------------------------- pronúncia fonética (IPA) para o Azure
# Com o Azure, cada sílaba e fonema é enviado como <phoneme alphabet="ipa">: a voz diz EXATAMENTE esses sons,
# então nada sai soletrado ("nha" nunca vira "ene agá a"). Pronúncia de cartilha do Brasil: bá-bê-bí-bô-bú
# (E e O fechados; aberto só com acento escrito: PÉ, PÓ).
IPA_MONO = {'sol': 'sɔw', 'mar': 'maɾ', 'mel': 'mɛw', 'sal': 'saw', 'gol': 'ɡɔw', 'flor': 'floɾ', 'trem': 'tɾẽj̃', 'tem': 'tẽj̃',
            'com': 'kõ', 'um': 'ũ', 'rei': 'ʁej', 'boi': 'boj', 'pau': 'paw', 'cor': 'koɾ', 'dor': 'doɾ', 'mal': 'maw', 'mil': 'miw',
            'sim': 'sĩ', 'não': 'nɐ̃w̃', 'são': 'sɐ̃w̃', 'pão': 'pɐ̃w̃', 'mão': 'mɐ̃w̃', 'luz': 'lus', 'paz': 'pas', 'voz': 'vɔs', 'nós': 'nɔs'}
_ONSET = ['ch', 'lh', 'nh', 'qu', 'gu', 'ss', 'rr', 'sc', 'br', 'bl', 'cr', 'cl', 'dr', 'fr', 'fl', 'gr', 'gl', 'pr', 'pl', 'tr', 'tl', 'vr',
          'b', 'c', 'ç', 'd', 'f', 'g', 'h', 'j', 'k', 'l', 'm', 'n', 'p', 'r', 's', 't', 'v', 'w', 'x', 'y', 'z']
_VOG = {'a': 'a', 'á': 'a', 'à': 'a', 'â': 'ɐ', 'ã': 'ɐ̃', 'e': 'e', 'é': 'ɛ', 'ê': 'e', 'i': 'i', 'í': 'i', 'o': 'o', 'ó': 'ɔ', 'ô': 'o',
        'õ': 'õ', 'u': 'u', 'ú': 'u', 'ü': 'u'}
_NASAL = {'a': 'ɐ̃', 'ɐ': 'ɐ̃', 'ɛ': 'ẽ', 'e': 'ẽ', 'i': 'ĩ', 'ɔ': 'õ', 'o': 'õ', 'u': 'ũ'}
_BASE = {'á': 'a', 'à': 'a', 'â': 'a', 'ã': 'a', 'é': 'e', 'ê': 'e', 'í': 'i', 'ó': 'o', 'ô': 'o', 'õ': 'o', 'ú': 'u'}

def ipa_silaba(silaba):
    """Sílaba (como no jogo, ex.: 'NHA', 'QUE', 'TRÊS') → IPA tônica (ex.: 'ˈɲa'). None se não souber converter."""
    t = silaba.lower()
    if t in IPA_MONO: return 'ˈ' + IPA_MONO[t]
    p = pronunciavel(silaba)
    if p in IPA_MONO: return 'ˈ' + IPA_MONO[p]
    on = next((o for o in _ONSET if p.startswith(o)), '')
    resto = p[len(on):]
    if not resto: return None
    v0 = _BASE.get(resto[0], resto[0])
    # QU/GU: antes de E/I o U não soa; antes de A/O vira /w/
    if on in ('qu', 'gu'):
        oi = ('k' if on == 'qu' else 'ɡ') + ('' if v0 in 'ei' else 'w')
    else:
        dur = v0 in 'ei'
        base = {'b': 'b', 'c': 's' if dur else 'k', 'ç': 's', 'd': 'dʒ' if v0 == 'i' else 'd', 'f': 'f', 'g': 'ʒ' if dur else 'ɡ',
                'h': '', 'j': 'ʒ', 'k': 'k', 'l': 'l', 'm': 'm', 'n': 'n', 'p': 'p', 'r': 'ʁ', 's': 's', 't': 'tʃ' if v0 == 'i' else 't',
                'v': 'v', 'w': 'w', 'x': 'ʃ', 'y': 'j', 'z': 'z', 'ch': 'ʃ', 'lh': 'ʎ', 'nh': 'ɲ', 'ss': 's', 'rr': 'ʁ', 'sc': 's', '': ''}
        if on in base: oi = base[on]
        else:  # encontro consonantal: BR, CL...
            c1 = {'b': 'b', 'c': 'k', 'd': 'd', 'f': 'f', 'g': 'ɡ', 'p': 'p', 't': 't', 'v': 'v'}[on[0]]
            oi = c1 + ('ɾ' if on[1] == 'r' else 'l')
    # núcleo (+ ditongo) e coda
    r = resto
    for fim, som in (('ao', 'aw'), ('áo', 'aw'), ('ão', 'ɐ̃w̃'), ('ãe', 'ɐ̃j̃'), ('õe', 'õj̃'), ('ãos', 'ɐ̃w̃s')):
        if r == fim: return 'ˈ' + oi + som
    # I/U átono antes de vogal acentuada vira semivogal (ciá → sja, viú → vju)
    pre = ''
    if len(r) > 1 and r[0] in 'iu' and r[1] in _VOG and r[1] not in 'iu':
        pre = 'j' if r[0] == 'i' else 'w'; r = r[1:]
    elif r.startswith('iú'): pre = 'j'; r = r[1:]
    if r[0] not in _VOG: return None
    nuc = _VOG[r[0]]; r = r[1:]
    glide = ''
    if r[:1] in ('i', 'u') and (len(r) == 1 or r[1] in 'smnrlz'):
        glide = 'j' if r[0] == 'i' else 'w'; r = r[1:]
    coda = ''
    if r in ('m', 'n', 'ns', 'ms'):
        coda = 's' if r.endswith('s') else ''
        if nuc in ('e', 'ɛ') and r.startswith('m'): return 'ˈ' + oi + pre + 'ẽj̃' + coda  # BEM, TEM (EN, de PENTE, fica ẽ)
        nuc = _NASAL.get(nuc, nuc); r = ''
    if glide and r in ('m', 'n'): r = ''
    for ch in r:
        coda += {'s': 's', 'z': 's', 'r': 'ɾ', 'l': 'w', 'x': 'ks'}.get(ch, '?')
    if '?' in coda: return None
    return 'ˈ' + oi + pre + nuc + glide + coda

# ----------------------------------------------------------------------------- utilidades (iguais ao nucleo.js)
MAPA = {'á': 'a1', 'â': 'a2', 'ã': 'a3', 'à': 'a4', 'é': 'e1', 'ê': 'e2', 'í': 'i1', 'ó': 'o1', 'ô': 'o2', 'õ': 'o3', 'ú': 'u1', 'ç': 'c1', 'ü': 'u2'}
def slug(texto):
    t = (texto or '').lower()
    s = ''.join(MAPA.get(ch, ch) for ch in t)
    s = re.sub(r'[^a-z0-9]+', '_', s).strip('_')
    if len(s) > 40:
        # djb2 sobre unidades UTF-16 (igual ao charCodeAt do JavaScript)
        h = 5381
        b = texto.encode('utf-16-le')
        for i in range(0, len(b), 2):
            h = ((h * 33) + (b[i] | (b[i + 1] << 8))) & 0xFFFFFFFF
        s = s[:30].rstrip('_') + '_' + format(h, 'x')
    return s or 'vazio'

def maiusc(t): return (t or '').upper()

TOKEN = re.compile(r"([A-ZÁÉÍÓÚÂÊÔÃÕÀÇa-záéíóúâêôãõàç]+(?:-[A-ZÁÉÍÓÚÂÊÔÃÕÀÇa-záéíóúâêôãõàç]+)*)|([^A-ZÁÉÍÓÚÂÊÔÃÕÀÇa-záéíóúâêôãõàç]+)")
def tokenizar(frase):
    out = []
    for m in TOKEN.finditer(frase):
        if m.group(1):
            sil = m.group(1).split('-'); out.append({'palavra': ''.join(sil), 'silabas': sil})
    return out

def ler_dados():
    with open(os.path.join(RAIZ, 'data.js'), encoding='utf-8') as f:
        txt = f.read()
    return json.loads(txt[txt.index('{'):txt.rindex('}') + 1])

def pedacos_dica(texto):
    """Igual a pedacosDica() do nucleo.js: 'fale: {Ê}. Vira: {É}' → [('f', 'fale:'), ('som', 'Ê'), ('f', 'Vira:'), ('som', 'É')]"""
    out = []
    for i, p in enumerate(re.split(r'\{([^}]+)\}', texto or '')):
        if i % 2: out.append(('som', p)); continue
        t = re.sub(r'^[\s.,;:!?]+', '', p).strip()
        if t: out.append(('f', t))
    return out


# ----------------------------------------------------------------------------- lista de áudios (espelha validadores.js → listaAudios)
def lista_audios(D):
    itens = {}
    def add(tipo, texto, **extra):
        if not texto: return
        k = tipo + '_' + slug(texto)
        if k not in itens: itens[k] = dict(tipo=tipo, texto=texto, chave=k, **extra)
    def sil(lst):
        for s in lst: add('silaba', maiusc(s))
    def silabado(p, ss):
        if len(ss) >= 2: add('silabado', maiusc(p), silabas=[maiusc(x) for x in ss])
    for w in D['palavras']: add('palavra', w['p']); sil(w['s']); silabado(w['p'], w['s'])
    for f in D['frequentes']: add('palavra', f.replace('-', '')); sil(f.split('-'))
    for h in D['historias']:
        add('frase', h['intro']); add('frase', h['titulo'])
        for q in h['perguntas']:
            add('frase', q['t'])
            if q.get('explica'): add('frase', q['explica'])
        for i, fr in enumerate(h['frases']):
            if h.get('oral'):
                add('frase', fr['t'])
                if fr.get('rima'):
                    for p in fr['rima']['op']: add('palavra', p)
                    add('frase', fr['rima']['antes']); add('palavra', fr['rima']['com'])
                continue
            for tk in tokenizar(fr['t']): add('palavra', maiusc(tk['palavra'])); sil(tk['silabas']); silabado(tk['palavra'], tk['silabas'])
            add('hist', f"{h['id']}_{i}", frase=fr['t'], karaoke=True)
            if fr.get('lac'):
                for o in fr['lac']['op']:
                    add('silaba' if 's' in fr['lac'] else 'fonema', o)
    for i, fr in enumerate(D['frases']):
        for tk in tokenizar(fr['t']): add('palavra', maiusc(tk['palavra'])); sil(tk['silabas']); silabado(tk['palavra'], tk['silabas'])
        add('frasejogo', str(i), frase=fr['t'], karaoke=True)
    for m in D['tirar']:
        add('palavra', m['de'].replace('-', '')); add('palavra', m['fica']); silabado(m['de'].replace('-', ''), m['de'].split('-'))
        if m['modo'] == 'silaba': add('silaba', m['tira'])
    for m in D['trocar']:
        add('palavra', m['de'].replace('-', '')); silabado(m['de'].replace('-', ''), m['de'].split('-')); add('silaba', m['troca']); add('silaba', m['por'])
    for c in 'F V M N L S Z J X P B T D C G'.split():
        for v in 'AEIOU':
            if c in 'CG' and v in 'EI': continue
            add('silaba', c + v)
    for g, f in D['fonemas'].items():
        if f['tipo'] != 'oclusiva': add('fonema', g, continua=(f['tipo'] == 'continua'))
    for l, n in D['nomesLetras'].items(): add('nome', l, fala=n)
    frases = list(D['falas'].values()) + list(D['instrucoes'].values()) + list(D['dicasTipo'].values()) + list(D['dicasPares'].values())
    for t in D['dicasFonema'].values():
        frases += [v for tipo, v in pedacos_dica(t) if tipo == 'f']   # os {sons} já são fonemas da lista (oclusivas: sons_sinteticos.py)
    for r in D['regras'].values(): frases += [r['explica'], r['titulo']]
    for l in D['elogios'].values(): frases += l
    for l in D['elogiosEspecificos'].values():
        for t in l: frases += [p for p in t if not p.startswith('{')]
    frases += [f['nome'] for f in D['fases']] + [m['nome'] for m in D['mundos']] + [n['nome'] for n in D['niveis']] + [m['nome'] for m in D['medalhas']]
    for t in frases: add('frase', t)
    return list(itens.values())

# ----------------------------------------------------------------------------- processamento de sinal
def aparar(x, taxa, limiar_db=-45):
    import numpy as np
    if not len(x): return x
    env = np.abs(x); lim = 10 ** (limiar_db / 20)
    idx = np.where(env > lim)[0]
    if not len(idx): return x
    a = max(0, idx[0] - int(0.01 * taxa)); b = min(len(x), idx[-1] + int(0.02 * taxa))
    return x[a:b]

def fade(x, taxa, ms=30):
    import numpy as np
    n = min(len(x) // 2, int(taxa * ms / 1000))
    if n > 0:
        x = x.copy(); r = np.linspace(0, 1, n); x[:n] *= r; x[-n:] *= r[::-1]
    return x

def recortar_consoante(x, taxa):
    """Acha a fronteira consoante→vogal: a vogal tem sinal periódico, muita energia e
    poucos cruzamentos por zero; S/F/X têm muita energia em alta frequência (ZCR alto);
    M/N/L são vozeados mas com menos energia que a vogal."""
    import numpy as np
    x = aparar(x, taxa)
    j = int(0.010 * taxa); h = j // 2
    quadros = [x[i:i + j] for i in range(0, max(1, len(x) - j), h)]
    if len(quadros) < 6: return None
    en = np.array([np.sqrt(np.mean(q ** 2) + 1e-12) for q in quadros])
    zcr = np.array([np.mean(np.abs(np.diff(np.sign(q)))) / 2 for q in quadros])
    en_n = en / (en.max() + 1e-9)
    # vogal = energia alta (≥ 55% do máximo) e ZCR baixo; a consoante termina no 1º quadro de vogal estável
    vogal = (en_n > 0.55) & (zcr < 0.12)
    for i in range(2, len(vogal) - 3):
        if vogal[i] and vogal[i + 1] and vogal[i + 2]:
            fim = max(int(0.04 * taxa), i * h - int(0.005 * taxa))
            return x[:fim]
    return None

def prolongar(seg, taxa, alvo_ms=800):
    """Prolonga o trecho estável sem alterar o tom (librosa) ou com loop + crossfade."""
    import numpy as np
    alvo = int(taxa * alvo_ms / 1000)
    if len(seg) >= alvo: return fade(seg[:alvo], taxa)
    try:
        import librosa
        r = len(seg) / alvo
        y = librosa.effects.time_stretch(seg.astype('float32'), rate=max(0.05, r))
        return fade(y[:alvo], taxa)
    except Exception:
        meio = seg[len(seg) // 4: 3 * len(seg) // 4] if len(seg) > 400 else seg
        cf = min(len(meio) // 3, int(0.012 * taxa)) or 1
        out = seg[:len(seg) // 4].copy()
        while len(out) < alvo:
            a = out[-cf:]; b = meio[:cf]; r = np.linspace(0, 1, cf)
            out = np.concatenate([out[:-cf], a * (1 - r) + b * r, meio[cf:]])
        return fade(out[:alvo], taxa)

def normalizar(x, taxa):
    import numpy as np
    try:
        import pyloudnorm as pyln
        if len(x) > taxa * 0.4:
            m = pyln.Meter(taxa); l = m.integrated_loudness(x)
            if np.isfinite(l): x = pyln.normalize.loudness(x, l, META_LUFS)
    except Exception:
        rms = np.sqrt(np.mean(x ** 2) + 1e-12); alvo = 10 ** ((META_LUFS - 3) / 20)  # aproximação por RMS
        x = x * (alvo / rms)
    pico = np.max(np.abs(x)) if len(x) else 0
    if pico > 0.98:
        # pico isolado (ex.: toque do R) impediria chegar ao volume: limitador suave em vez de baixar tudo
        lim = lambda y, th=0.8, teto=0.97: np.where(np.abs(y) > th, np.sign(y) * (th + (teto - th) * np.tanh((np.abs(y) - th) / (teto - th))), y)
        x = lim(x).astype('float32')
    return x

def medir(x, taxa):
    import numpy as np
    pico = 20 * np.log10(np.max(np.abs(x)) + 1e-9) if len(x) else -120
    lufs = None
    try:
        import pyloudnorm as pyln
        if len(x) > taxa * 0.4: lufs = round(float(pyln.Meter(taxa).integrated_loudness(x)), 1)
    except Exception:
        rms = np.sqrt(np.mean(x ** 2) + 1e-12); lufs = round(float(20 * np.log10(rms) + 3), 1)
    return round(float(pico), 1), lufs

# ----------------------------------------------------------------------------- Wikimedia (camada 3, opcional)
def wikimedia(fonema):
    termo = WIKI_BUSCA.get(fonema)
    if not termo: return None
    api = 'https://commons.wikimedia.org/w/api.php?'
    q = urllib.parse.urlencode({'action': 'query', 'list': 'search', 'srsearch': termo + ' ogg', 'srnamespace': 6, 'format': 'json', 'srlimit': 5})
    req = urllib.request.Request(api + q, headers={'User-Agent': 'LerBrincando/1.0 (jogo educativo)'})
    res = json.load(urllib.request.urlopen(req))
    for r in res.get('query', {}).get('search', []):
        titulo = r['title']
        if not titulo.lower().endswith('.ogg'): continue
        q2 = urllib.parse.urlencode({'action': 'query', 'titles': titulo, 'prop': 'imageinfo', 'iiprop': 'url|extmetadata', 'format': 'json'})
        info = json.load(urllib.request.urlopen(urllib.request.Request(api + q2, headers={'User-Agent': 'LerBrincando/1.0'})))
        pg = next(iter(info['query']['pages'].values()))
        ii = pg['imageinfo'][0]; meta = ii.get('extmetadata', {})
        return {'url': ii['url'], 'arquivo': titulo, 'licenca': meta.get('LicenseShortName', {}).get('value', '?'),
                'autor': re.sub('<[^>]+>', '', meta.get('Artist', {}).get('value', '')), 'pagina': ii.get('descriptionurl', '')}
    return None

def carregar_audio_url(url):
    import numpy as np, soundfile as sf
    dados = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'LerBrincando/1.0'})).read()
    x, taxa = sf.read(io.BytesIO(dados), dtype='float32')
    if x.ndim > 1: x = x.mean(axis=1)
    # usa só o PRIMEIRO trecho sonoro (as gravações IPA costumam ter o som isolado e depois exemplos)
    env = np.abs(x); lim = 0.05 * env.max(); ativo = env > lim
    ini = int(np.argmax(ativo)); fim = ini
    silencio = int(0.12 * taxa); cont = 0
    for i in range(ini, len(x)):
        if ativo[i]: fim = i; cont = 0
        else:
            cont += 1
            if cont > silencio: break
    return x[ini:fim + 1], taxa

# ----------------------------------------------------------------------------- decodificação
def decodificar(dados):
    import numpy as np
    try:
        import soundfile as sf
        x, taxa = sf.read(io.BytesIO(dados), dtype='float32')
    except Exception:
        if shutil.which('ffmpeg'):
            r = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', 'pipe:0', '-f', 'wav', '-ac', '1', 'pipe:1'], input=dados, capture_output=True, check=True)
            import soundfile as sf
            x, taxa = sf.read(io.BytesIO(r.stdout), dtype='float32')
        else:
            import librosa, tempfile
            with tempfile.NamedTemporaryFile(suffix='.mp3', delete=False) as f: f.write(dados); nome = f.name
            x, taxa = librosa.load(nome, sr=None, mono=True); os.remove(nome)
    if getattr(x, 'ndim', 1) > 1: x = x.mean(axis=1)
    return x.astype('float32'), taxa

# ----------------------------------------------------------------------------- verificação "falou ou soletrou?"
def nucleos(x, taxa):
    """Conta os blocos sonoros (núcleos de vogal) separados por silêncio/queda forte.
       Sílaba bem falada = 1. Soletrada ("v, e") = 2 ou mais."""
    import numpy as np
    if len(x) < taxa * 0.05: return 0
    h = int(taxa * 0.01); w = int(taxa * 0.025)
    env = np.array([np.sqrt(np.mean(x[i:i + w] ** 2) + 1e-12) for i in range(0, max(1, len(x) - w), h)])
    if len(env) > 3: env = np.convolve(env, np.ones(3) / 3, mode='same')
    m = env.max() or 1; alto = env > 0.35 * m; baixo = env < 0.10 * m
    blocos = 0; dentro = False; vale = 0
    for k in range(len(env)):
        if alto[k]:
            if not dentro and (blocos == 0 or vale >= 6): blocos += 1   # vale ≥ 60 ms separa sons
            dentro = True; vale = 0
        else:
            if baixo[k]: vale += 1
            dentro = False if baixo[k] else dentro
    return blocos

def silaba_ok(x, taxa):
    import numpy as np
    dur = len(x) / taxa
    return nucleos(x, taxa) == 1 and dur < 1.15

# ----------------------------------------------------------------------------- motores
class MotorEdge:
    nome = 'edge'
    def __init__(self, voz):
        try:
            import edge_tts  # noqa
        except ImportError:
            sys.exit('Instale:  python -m pip install edge-tts')
        self.voz = voz or 'pt-BR-FranciscaNeural'
    async def _um(self, texto, rate):
        import edge_tts
        try:
            com = edge_tts.Communicate(texto, self.voz, rate=rate, boundary='WordBoundary')
        except TypeError:
            com = edge_tts.Communicate(texto, self.voz, rate=rate)
        audio = bytearray(); palavras = []
        async for ch in com.stream():
            if ch['type'] == 'audio': audio.extend(ch['data'])
            elif ch['type'] == 'WordBoundary':
                palavras.append({'txt': ch['text'], 'ini': ch['offset'] / 1e4, 'fim': (ch['offset'] + ch['duration']) / 1e4})
        return bytes(audio), palavras
    async def lote(self, pedidos, paralelo=6):
        sem = asyncio.Semaphore(paralelo); res = {}
        async def tarefa(k, t, r):
            async with sem:
                for tent in range(4):
                    try:
                        a, pw = await self._um(t, r); x, taxa = decodificar(a); res[k] = (x, taxa, pw); return
                    except Exception as e:
                        if tent == 3: print('  ! falhou', k, e)
                        await asyncio.sleep(1.5 * (tent + 1))
        await asyncio.gather(*[tarefa(*p) for p in pedidos])
        return res
    def sintetizar(self, pedidos):
        return asyncio.run(self.lote(pedidos))

class MotorKokoro:
    nome = 'kokoro'
    def __init__(self, voz):
        try:
            from kokoro import KPipeline
        except ImportError:
            sys.exit('Instale:  python -m pip install kokoro soundfile')
        self.pipe = KPipeline(lang_code='p'); self.voz = voz or 'pf_dora'
    def sintetizar(self, pedidos):
        import numpy as np
        res = {}
        for k, t, vel in pedidos:
            partes = [a for _, _, a in self.pipe(t, voice=self.voz, speed=vel)]
            x = np.concatenate([np.asarray(p, dtype='float32') for p in partes]) if partes else np.zeros(1, 'float32')
            res[k] = (x, 24000, [])
        return res

class MotorPiper:
    nome = 'piper'
    URL = 'https://huggingface.co/rhasspy/piper-voices/resolve/main/pt/pt_BR/faber/medium/'
    def __init__(self, voz):
        try:
            from piper import PiperVoice
        except ImportError:
            sys.exit('Instale:  python -m pip install piper-tts')
        nome = voz or 'pt_BR-faber-medium'; pasta = os.path.join(RAIZ, 'modelos_piper'); os.makedirs(pasta, exist_ok=True)
        for ext in ('.onnx', '.onnx.json'):
            d = os.path.join(pasta, nome + ext)
            if not os.path.exists(d): print('Baixando', nome + ext); urllib.request.urlretrieve(self.URL + nome + ext, d)
        self.v = PiperVoice.load(os.path.join(pasta, nome + '.onnx')); self.voz = nome
    def sintetizar(self, pedidos):
        import numpy as np
        res = {}
        for k, t, escala in pedidos:
            buf = io.BytesIO()
            with wave.open(buf, 'wb') as w:
                try:
                    from piper import SynthesisConfig
                    self.v.synthesize_wav(t, w, syn_config=SynthesisConfig(length_scale=escala))
                except ImportError:
                    w.setnchannels(1); w.setsampwidth(2); w.setframerate(self.v.config.sample_rate); self.v.synthesize(t, w, length_scale=escala)
            buf.seek(0)
            with wave.open(buf, 'rb') as r:
                res[k] = (np.frombuffer(r.readframes(r.getnframes()), dtype=np.int16).astype('float32') / 32768, r.getframerate(), [])
        return res

class MotorAzure:
    """Azure Speech (mesmas vozes neurais do Edge, COM licença para publicar em apps).
    Precisa de AZURE_SPEECH_KEY e AZURE_SPEECH_REGION (ex.: brazilsouth) nas variáveis de ambiente.
    A camada gratuita (F0) cobre o banco inteiro."""
    nome = 'azure'
    def __init__(self, voz):
        self.chave = os.environ.get('AZURE_SPEECH_KEY'); self.regiao = os.environ.get('AZURE_SPEECH_REGION', 'brazilsouth')
        if not self.chave: sys.exit('Defina AZURE_SPEECH_KEY (e AZURE_SPEECH_REGION) com os dados do recurso Speech no portal do Azure.')
        self.voz = voz or 'pt-BR-FranciscaNeural'
        self.url = f'https://{self.regiao}.tts.speech.microsoft.com/cognitiveservices/v1'
        self.ok = 0; self.falhas = 0; self.ultimo_erro = ''
        # confere a chave e a região ANTES de começar (sem isso, um erro de chave virava um banco vazio com o fluxo "verde")
        try: self._um('teste', '0%')
        except Exception as e: sys.exit('O Azure recusou o pedido de teste: ' + MotorAzure.explicar(e))
    @staticmethod
    def explicar(e):
        cod = getattr(e, 'code', None)
        dica = {401: 'chave inválida ou de outra região (confira AZURE_SPEECH_KEY e AZURE_SPEECH_REGION no recurso Speech do portal)',
                403: 'acesso negado: recurso desativado ou região errada', 404: 'região errada em AZURE_SPEECH_REGION',
                429: 'limite do plano atingido (o plano grátis F0 tem cota mensal de caracteres)', 400: 'pedido SSML recusado'}.get(cod)
        return f'HTTP {cod}: {dica}' if cod else f'{type(e).__name__}: {e}'
    def _um(self, texto, rate):
        ssml = self._ssml(texto, rate)
        req = urllib.request.Request(self.url, data=ssml, method='POST', headers={
            'Ocp-Apim-Subscription-Key': self.chave, 'Content-Type': 'application/ssml+xml',
            'X-Microsoft-OutputFormat': 'audio-24khz-96kbitrate-mono-mp3', 'User-Agent': 'LerBrincando-gerador'})
        for tent in range(12):
            try:
                with urllib.request.urlopen(req, timeout=60) as r: return r.read()
            except urllib.error.HTTPError as e:
                # plano gratuito (F0): ~20 pedidos por minuto → espera o tempo pedido pelo Azure e tenta de novo
                if e.code in (429, 500, 503) and tent < 11:
                    time.sleep(float(e.headers.get('Retry-After') or 0) or min(60, 5 * (tent + 1))); continue
                raise
    def _ssml(self, texto, rate):
        from xml.sax.saxutils import escape
        voz = self.voz
        if texto.startswith('voz:'):  # outra voz só para este som: "voz:pt-BR-ThalitaMultilingualNeural|nhá"
            voz, _, texto = texto[4:].partition('|')
        if texto.startswith('ssml:'):  # corpo SSML pronto (palavra silabada: fonemas + pausas)
            corpo = texto[5:]
        elif texto.startswith('ipa:'):  # pronúncia exata: "ipa:ˈɲa|nhá"
            import unicodedata
            ipa, _, graf = texto[4:].partition('|')
            ipa = SIL.ipa_azure(ipa)  # símbolos do conjunto pt-BR do Azure (R forte = x, ɐ → a, til combinante, g comum)
            # vogal nasal SOZINHA ("ã", "en") sai muda no Azure; dobrada ("ãã") sai audível e limpa
            nu = ipa.replace('ˈ', '').replace('ː', '')
            if len(nu) == 2 and nu[1] == '\u0303': ipa = 'ˈ' + nu + nu
            ipa = ipa.replace('ɡ', 'g')  # o Azure IGNORA o 'ɡ' fonético (U+0261): GA saía só 'a'. Usa o 'g' comum.
            corpo = f"<phoneme alphabet='ipa' ph='{escape(ipa)}'>{escape(graf or 'a')}</phoneme>"
        else:
            corpo = escape(texto)
        return (f"<speak version='1.0' xml:lang='pt-BR'><voice name='{voz}'>"
                f"<prosody rate='{rate}'>{corpo}</prosody></voice></speak>").encode('utf-8')
    def sintetizar_visemas(self, pedidos):
        """Como sintetizar(), mas pelo Speech SDK, que devolve também o instante de cada fonema (eventos de visema).
        Serve para cortar a vogal de apoio no ponto exato (silabado.cortar_por_visemas). Sem o pacote
        azure-cognitiveservices-speech devolve {} e o corte volta a ser pela energia."""
        try:
            import azure.cognitiveservices.speech as sdk
        except ImportError:
            if not getattr(self, '_sem_sdk', False):
                print('  (sem o pacote azure-cognitiveservices-speech: vogal de apoio cortada pela energia, menos precisa)'); self._sem_sdk = True
            return {}
        import numpy as np
        from concurrent.futures import ThreadPoolExecutor
        cfg = sdk.SpeechConfig(subscription=self.chave, region=self.regiao)
        cfg.set_speech_synthesis_output_format(sdk.SpeechSynthesisOutputFormat.Raw24Khz16BitMonoPcm)
        res = {}
        def tarefa(p):
            k, t, r = p
            for tent in range(8):
                try:
                    sint = sdk.SpeechSynthesizer(speech_config=cfg, audio_config=None)   # áudio só na memória
                    vis = []
                    sint.viseme_received.connect(lambda e: vis.append((e.audio_offset / 1e7, e.viseme_id)))
                    rr = sint.speak_ssml_async(self._ssml(t, r).decode('utf-8')).get()
                    if rr.reason == sdk.ResultReason.SynthesizingAudioCompleted:
                        x = np.frombuffer(rr.audio_data, dtype='<i2').astype('float32') / 32768
                        res[k] = (x, 24000, vis); self.ok += 1; return
                    msg = f'{rr.cancellation_details.reason}: {rr.cancellation_details.error_details}'
                except Exception as e:
                    msg = f'{type(e).__name__}: {e}'
                if any(s in msg for s in ('429', 'oo many', 'hrottl', 'imeout')) and tent < 7:
                    time.sleep(5 * (tent + 1)); continue
                self.falhas += 1; self.ultimo_erro = msg; print('  ! falhou (SDK)', k, msg); return
        with ThreadPoolExecutor(max_workers=2) as ex: list(ex.map(tarefa, pedidos))
        return res
    def sintetizar(self, pedidos):
        from concurrent.futures import ThreadPoolExecutor
        res = {}
        def tarefa(p):
            k, t, r = p
            try:
                x, taxa = decodificar(self._um(t, r)); res[k] = (x, taxa, [])  # sem tempos por palavra: o karaokê usa o modo palavra a palavra
                self.ok += 1
            except Exception as e:
                self.falhas += 1; self.ultimo_erro = MotorAzure.explicar(e); print('  ! falhou', k, self.ultimo_erro)
        with ThreadPoolExecutor(max_workers=4) as ex: list(ex.map(tarefa, pedidos))
        return res

def criar_motor(nome, voz):
    return {'edge': MotorEdge, 'azure': MotorAzure, 'kokoro': MotorKokoro, 'piper': MotorPiper}[nome](voz)

def carregar_pronuncias():
    p = os.path.join(RAIZ, 'ferramentas', 'pronuncias.json')
    if os.path.exists(p):
        d = json.load(open(p, encoding='utf-8')); return {k: v for k, v in d.items() if not k.startswith('_')}
    return {}

def texto_fala(item, D, PRON):
    if item['chave'] in PRON: return PRON[item['chave']]
    t = item['texto']; tp = item['tipo']
    if tp == 'palavra': return t.lower()
    if tp == 'silaba': return pronunciavel(t)
    if tp == 'nome': return item['fala']
    if tp == 'fonema':
        f = D['fonemas'].get(t)
        if f and f['tipo'] == 'vogal': return f['tts']
        if f and f['tipo'] == 'continua': return ALONGADO.get(t, pronunciavel(f['apoio']))
        if f and f.get('apoio'): return pronunciavel(f['apoio'])  # oclusiva: sempre dentro da sílaba ("bá"), nunca "bê"
        return pronunciavel(t + 'A' if len(t) == 1 else t)
    if tp in ('hist', 'frasejogo'):
        return ' '.join(tk['palavra'].lower() for tk in tokenizar(item['frase'])) + '.'
    return t

# ----------------------------------------------------------------------------- acabamento do som
def aparar_rel(x, taxa, abaixo_db=42):
    """Corta silêncio das bordas com limiar RELATIVO ao pico (preserva f/s/v fracos)."""
    import numpy as np
    if not len(x): return x
    pico = np.max(np.abs(x)) or 1; lim = pico * 10 ** (-abaixo_db / 20)
    w = max(1, int(taxa * 0.005)); env = np.convolve(np.abs(x), np.ones(w) / w, mode='same')
    idx = np.where(env > lim)[0]
    if not len(idx): return x
    a = max(0, idx[0] - int(0.03 * taxa)); b = min(len(x), idx[-1] + int(0.08 * taxa))
    return x[a:b]

def acabamento(x, taxa):
    import numpy as np
    x = aparar_rel(x, taxa)
    n = min(len(x) // 4, int(taxa * 0.006))
    if n > 0: x = x.copy(); r = np.linspace(0, 1, n); x[:n] *= r; x[-n:] *= r[::-1]
    return np.concatenate([np.zeros(int(taxa * MARGEM_INI_MS / 1000), 'float32'), x.astype('float32'), np.zeros(int(taxa * MARGEM_FIM_MS / 1000), 'float32')])

FORMATOS = None
def salvar(x, taxa, nome_base):
    import numpy as np, soundfile as sf
    global FORMATOS
    if FORMATOS is None: FORMATOS = sf.available_formats()
    for ext in ('.mp3', '.wav'):
        try: os.remove(os.path.join(PASTA, nome_base + ext))
        except OSError: pass
    x = np.clip(x, -1, 1)
    if 'MP3' in FORMATOS:
        sf.write(os.path.join(PASTA, nome_base + '.mp3'), x, taxa, format='MP3'); return nome_base + '.mp3'
    if shutil.which('ffmpeg'):
        wav = os.path.join(PASTA, nome_base + '.wav'); sf.write(wav, x, taxa, subtype='PCM_16')
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', wav, '-ac', '1', '-b:a', '96k', os.path.join(PASTA, nome_base + '.mp3')], check=True)
        os.remove(wav); return nome_base + '.mp3'
    sf.write(os.path.join(PASTA, nome_base + '.wav'), x, taxa, subtype='PCM_16'); return nome_base + '.wav'

def tempos_estimados(x, taxa, duracoes):
    """Tempos (ms) de cada palavra numa frase falada de uma vez: proporção pelas durações isoladas + ajuste ao vale de energia."""
    import numpy as np
    hop = int(.005 * taxa)
    rms = np.array([np.sqrt(np.mean(x[i:i + hop] ** 2) + 1e-12) for i in range(0, max(1, len(x) - hop), hop)])
    tot = len(x) / taxa; soma = sum(duracoes) or 1
    lim = [0.0]; acc = 0.0
    for d in duracoes[:-1]:
        acc += d / soma * tot; lim.append(acc)
    lim.append(tot)
    prop = lim[:]
    for j in range(1, len(lim) - 1):   # procura o ponto mais silencioso a até 30 ms da estimativa (erro medido: ~80 ms)
        c = int(prop[j] / .005); a0 = max(1, c - 6); b0 = min(len(rms) - 1, c + 6)
        if b0 > a0:
            t = (a0 + int(np.argmin(rms[a0:b0]))) * .005
            if lim[j - 1] + .03 < t < prop[j + 1] - .03: lim[j] = t   # só aceita se a ordem das palavras continuar válida
    return [{'ini': int(lim[j] * 1000), 'fim': int(lim[j + 1] * 1000)} for j in range(len(duracoes))]

def tempos_silabas(tk, ini, fim):
    tot = sum(len(s) for s in tk['silabas']) or 1; acc = ini; out = []
    for s in tk['silabas']:
        d = (fim - ini) * len(s) / tot; out.append({'ini': int(acc), 'fim': int(acc + d), 'estimado': True}); acc += d
    return out

# ----------------------------------------------------------------------------- principal
def principal():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--motor', default='edge', choices=['edge', 'azure', 'kokoro', 'piper'])
    ap.add_argument('--voz', default=None)
    ap.add_argument('--velocidade', default=None, help='edge: ex. -15%% (normal); a lenta fica 20 pontos abaixo')
    ap.add_argument('--tipos', default=None, help='lista separada por vírgula: palavra,silaba,fonema,nome,frase,hist,frasejogo,silabado')
    ap.add_argument('--listar', action='store_true'); ap.add_argument('--refazer', action='store_true')
    ap.add_argument('--wikimedia', action='store_true'); ap.add_argument('--qc', action='store_true')
    ap.add_argument('--amostra', action='store_true')
    ap.add_argument('--regerar', action='store_true', help='com --tipos: refaz esses tipos mesmo que já existam (o resto do banco fica)')
    ap.add_argument('--chaves', default=None, help='só estes sons (chaves separadas por vírgula, ex. silabado_milho), ou "revisar" para os listados em audio/revisar.txt')
    a = ap.parse_args()
    D = ler_dados(); itens = lista_audios(D); PRON = carregar_pronuncias()
    print(f'{len(itens)} itens de áudio necessários.')
    if a.listar:
        por = {}
        for it in itens: por[it['tipo']] = por.get(it['tipo'], 0) + 1
        print(json.dumps(por, ensure_ascii=False, indent=1)); return
    global PASTA
    if a.amostra:
        PASTA = os.path.join(RAIZ, 'audio_amostra')
        alvo = {'palavra_macaco', 'palavra_borboleta', 'silaba_ma', 'silaba_ve', 'silaba_nha', 'silaba_que', 'silaba_pan', 'silaba_fu',
                'fonema_m', 'fonema_s', 'fonema_a', 'fonema_a3', 'nome_m', 'frase_' + slug(D['falas']['boasVindas']), 'frase_' + slug(D['elogios']['aposErro'][0]), 'hist_h3_1'}
        itens = [it for it in itens if it['chave'] in alvo]; a.refazer = True
    if a.tipos:
        # aceita "sílabas, Silabado, frases": sem acento, minúsculo e no singular
        validos = {'palavra', 'silaba', 'fonema', 'nome', 'frase', 'hist', 'frasejogo', 'silabado'}
        norm = lambda t: unicodedata.normalize('NFD', t.strip().lower()).encode('ascii', 'ignore').decode()
        tipos = set()
        for t in a.tipos.split(','):
            t = norm(t)
            if not t: continue
            if t not in validos and t.endswith('s') and t[:-1] in validos: t = t[:-1]
            if t not in validos: sys.exit(f"Tipo desconhecido em --tipos: '{t}'. Use: {', '.join(sorted(validos))}")
            tipos.add(t)
        print('Tipos:', ', '.join(sorted(tipos)))
        itens = [it for it in itens if it['tipo'] in tipos]
    if a.chaves:
        if a.chaves.strip().lower() == 'revisar':
            arq = os.path.join(PASTA, 'revisar.txt')
            linhas = open(arq, encoding='utf-8').read().splitlines() if os.path.exists(arq) else []
            pedidas = {l.split()[0] for l in linhas if l.strip() and not l[0].isspace()}
        else:
            pedidas = {c.strip() for c in a.chaves.split(',') if c.strip()}
        itens = [it for it in itens if it['chave'] in pedidas]
        print(f'Só as chaves pedidas: {len(itens)} sons ({", ".join(it["chave"] for it in itens[:8])}{" ..." if len(itens) > 8 else ""})')
        if not itens: sys.exit('Nenhuma das chaves pedidas existe na lista de sons (confira --chaves e --tipos).')
    os.makedirs(PASTA, exist_ok=True)
    caminho_man = os.path.join(PASTA, 'manifest.json')
    man = json.load(open(caminho_man, encoding='utf-8')) if os.path.exists(caminho_man) and not a.refazer else {'itens': {}, 'atribuicoes': []}
    if a.qc: return qualidade(man, itens, D)
    if a.regerar:
        alvo = {it['chave'] for it in itens}
        for k in list(man['itens']):
            if man['itens'][k].get('origem') == 'sintetico': continue   # v1.4.9: sons de ferramentas/sons_sinteticos.py
            if k in alvo or (k.endswith('_lento') and k[:-6] in alvo): man['itens'][k]['legado'] = True
        print(f'Regerando {len(alvo)} itens (os demais sons do banco são mantidos).')
    import numpy as np
    vn, vl = VEL[a.motor]
    if a.velocidade and a.motor in ('edge', 'azure'):
        vn = a.velocidade; vl = f"{int(a.velocidade.strip('%')) - 20}%"
    # banco antigo (v1.0/v1.1): refaz o que mudou
    velho = man.get('versaoGerador', 1) < VERSAO_GERADOR and man['itens']
    if velho:
        print('Banco de versão anterior detectado: atualizando sílabas, fonemas, margens e velocidade (pode levar alguns minutos).')
        # mantém os sons das consoantes feitos por ferramentas/sons_sinteticos.py (escolhidos por escuta; v1.4.9)
        man['itens'] = {k: v for k, v in man['itens'].items() if v.get('origem') == 'sintetico'}
    motor = criar_motor(a.motor, a.voz)
    corte_apoio = {'visema': 0, 'energia': 0, 'falhou': 0}

    def cortar_apoio(pedidos):
        """Pede as falas com vogal de apoio ("oˈɾe") e devolve {chave: (trecho sem a vogal, taxa)} ou (None, taxa).
        1º pelo Speech SDK, que diz onde começa cada fonema (corte exato); se não der, pela queda de energia."""
        r = motor.sintetizar_visemas(pedidos) if hasattr(motor, 'sintetizar_visemas') else {}
        faltam = [p for p in pedidos if p[0] not in r]
        if faltam: r.update(motor.sintetizar(faltam))
        out = {}
        for k, (x, taxa, vis) in r.items():
            y = SIL.cortar_por_visemas(x, taxa, vis) if vis and taxa else None
            if y is not None: corte_apoio['visema'] += 1
            else:
                y = SIL.cortar_portador(aparar_rel(x, taxa), taxa)
                corte_apoio['energia' if y is not None else 'falhou'] += 1
            out[k] = (aparar_rel(y, taxa) if y is not None else None, taxa)
        return out
    if man.get('voz') and man.get('voz') != motor.voz and not a.refazer:
        print(f"Aviso: o banco existente usa a voz {man['voz']}. Use --refazer para trocar tudo pela voz {motor.voz}.")
    t0 = time.time(); revisar = []

    def registrar(chave, x, taxa, origem, extra=None, texto=None):
        x = normalizar(acabamento(x, taxa), taxa); pico, lufs = medir(x, taxa)
        arq = salvar(x, taxa, chave)
        man['itens'][chave] = dict(arquivo=arq, ms=int(len(x) / taxa * 1000), origem=origem, pico=pico, lufs=lufs, **({'texto': texto} if texto else {}), **(extra or {}))

    def existe(k):
        # itens "legado" (recuperados de uma geração interrompida) são refeitos com a versão atual
        return k in man['itens'] and not man['itens'][k].get('legado') and os.path.exists(os.path.join(PASTA, man['itens'][k]['arquivo']))

    def salvar_manifest():
        # grava SEMPRE os dois: manifest.json (Service Worker/testes) e manifest.js (o jogo, inclusive por duplo clique).
        # Assim, se a geração for interrompida, o jogo e o modo offline continuam vendo o mesmo banco.
        man['versaoGerador'] = VERSAO_GERADOR
        json.dump(man, open(caminho_man, 'w', encoding='utf-8'), ensure_ascii=False)
        with open(os.path.join(PASTA, 'manifest.js'), 'w', encoding='utf-8') as f:
            f.write('window.AUDIO_MANIFEST = ' + json.dumps(man, ensure_ascii=False) + ';\n')

    # ---- 1) palavras, nomes, frases
    pend = []
    for it in itens:
        if it['tipo'] not in ('palavra', 'nome', 'frase'): continue
        k = it['chave']
        if existe(k): continue
        tx = texto_fala(it, D, PRON); pend.append((k, tx, vn))
        if it['tipo'] == 'palavra': pend.append((k + '_lento', tx, vl))
    print(f'Gerando {len(pend)} palavras/frases (motor {a.motor}, voz {motor.voz}, velocidade {vn})...')
    for i in range(0, len(pend), 60):
        res = motor.sintetizar(pend[i:i + 60])
        txt = {k: t for k, t, _ in pend[i:i + 60]}
        for k, (x, taxa, _) in res.items(): registrar(k, x, taxa, a.motor, texto=txt[k])
        print(f'  {min(i + 60, len(pend))}/{len(pend)}  ({time.time() - t0:.0f}s)')
        salvar_manifest()

    # ---- 2) sílabas: grafia pronunciável + verificação "um som só"
    sil = [it for it in itens if it['tipo'] == 'silaba' and not existe(it['chave'])]
    print(f'Gerando {len(sil)} sílabas com verificação anti-soletração...')
    for n, it in enumerate(sil, 1):
        k = it['chave']
        cands = [PRON[k]] if k in PRON else candidatos_silaba(it['texto'])
        if a.motor == 'azure' and k not in PRON and it['texto'].upper().startswith('NH'):
            # a Francisca não pronuncia bem o NH em início de sílaba (soa "na"/"uó"); a Thalita pronuncia (escolha por escuta)
            cands = ['voz:' + VOZ_NH + '|' + pronunciavel(it['texto'])] + cands
        elif a.motor == 'azure' and k not in PRON and ipa_silaba(it['texto']):
            cands = ['ipa:' + ipa_silaba(it['texto']) + '|' + pronunciavel(it['texto'])] + cands
        escolhido = None
        ipa_s = ipa_silaba(it['texto']) if a.motor == 'azure' and k not in PRON else None
        if ipa_s and ipa_s.replace('ˈ', '').startswith('ʎ'):
            # LH sozinho no começo da fala some ("lha" saía "ia"): fala "aˈʎa" e corta a vogal de apoio (ver silabado.py)
            from xml.sax.saxutils import escape as _esc
            ssml = "ssml:<phoneme alphabet='ipa' ph='" + _esc(SIL.ipa_azure('a' + ipa_s)) + "'>" + _esc(it['texto'].lower()) + '</phoneme>'
            cortes = cortar_apoio([('n', ssml, vn), ('l', ssml, vl)])
            yn, tn_ = cortes.get('n', (None, 0))
            if yn is not None:
                registrar(k, yn, tn_, 'azure-apoio', texto='a' + ipa_s)
                yl, tl_ = cortes.get('l', (None, 0))
                if yl is not None: registrar(k + '_lento', yl, tl_, 'azure-apoio', texto='a' + ipa_s)
                continue
        for c in cands:
            r = motor.sintetizar([('n', c, vn), ('l', c, vl)])
            if 'n' not in r: continue
            xn, tn, _ = r['n']; xs = aparar_rel(xn, tn)
            if float(np.abs(xn).max()) < 0.15: continue  # saiu mudo: tenta a próxima grafia
            if silaba_ok(xs, tn):
                escolhido = (c, r); break
            if escolhido is None: escolhido = (c, r, 'suspeito')
        c, r = escolhido[0], escolhido[1]
        if len(escolhido) == 3:
            revisar.append(f"{k}  (texto '{it['texto']}', tentativas: {', '.join(cands)})")
        registrar(k, r['n'][0], r['n'][1], a.motor, {'suspeito': True} if len(escolhido) == 3 else None, texto=c)
        if 'l' in r: registrar(k + '_lento', r['l'][0], r['l'][1], a.motor, texto=c)
        if n % 50 == 0:
            print(f'  {n}/{len(sil)}  ({time.time() - t0:.0f}s)'); salvar_manifest()

    # ---- 3) fonemas
    for it in [x for x in itens if x['tipo'] == 'fonema']:
        k = it['chave']; g = it['texto']; f = D['fonemas'].get(g)
        if existe(k): continue
        if a.motor == 'azure' and g == 'NH':
            x, taxa, _ = motor.sintetizar([('x', 'voz:' + VOZ_NH + '|' + pronunciavel(CONTINUAS[g]), vl)])['x']
            registrar(k, aparar_rel(x, taxa), taxa, 'azure', {'apoio': CONTINUAS[g], 'voz': VOZ_NH}, texto=pronunciavel(CONTINUAS[g])); continue
        if a.motor == 'azure' and g in ('NH', 'LH'):
            ipa = ipa_silaba(CONTINUAS[g])
            x, taxa, _ = motor.sintetizar([('x', 'ipa:' + ipa + '|' + pronunciavel(CONTINUAS[g]), vl)])['x']
            registrar(k, aparar_rel(x, taxa), taxa, 'azure-ipa', {'apoio': CONTINUAS[g]}, texto=ipa); continue
        if a.motor == 'azure' and CONS and f and f['tipo'] == 'continua' and g in CONS.IPA_VCV and g not in ('NH', 'LH'):
            # v1.4.1: a consoante pedida SOZINHA ("ʒː") saía como chiado sem voz. Agora ela é recortada de fala natural
            # ("aˈʒːa", depois a sílaba "já") e sustentada sem artefato; uma conferência automática checa voz e chiado.
            fontes = []
            r = motor.sintetizar([('vcv', 'ipa:' + CONS.IPA_VCV[g] + '|a' + CONTINUAS[g].lower(), '-30%')])
            if 'vcv' in r: fontes.append(('vcv', r['vcv'][0], r['vcv'][1]))
            ks = 'silaba_' + slug(CONTINUAS[g]) + '_lento'
            if ks in man['itens'] and os.path.exists(os.path.join(PASTA, man['itens'][ks]['arquivo'])):
                xs_, ts_ = decodificar(open(os.path.join(PASTA, man['itens'][ks]['arquivo']), 'rb').read()); fontes.append(('silaba', xs_, ts_))
            melhor = None
            for nome_f, xf, tf in fontes:
                res = CONS.fonema(np.asarray(xf, 'float64'), g, tf)
                if res is None: continue
                y, ok, vz, hf = res
                if melhor is None or (ok and not melhor[5]): melhor = (nome_f, y, tf, vz, hf, ok)
                if ok: break
            if melhor and melhor[5]:
                nome_f, y, tf, vz, hf, ok = melhor
                registrar(k, y, tf, 'azure-recorte', dict(apoio=CONTINUAS[g], fonte=nome_f, vozeado=round(vz, 2), chiado=round(hf, 2)), texto=CONS.IPA_VCV[g])
                continue
            # nenhuma fonte passou na conferência: guarda o candidato em <chave>_candidato para escuta e mantém o som atual
            if melhor:
                nome_f, y, tf, vz, hf, ok = melhor
                registrar(k + '_candidato', y, tf, 'azure-recorte', dict(apoio=CONTINUAS[g], fonte=nome_f, vozeado=round(vz, 2), chiado=round(hf, 2), suspeito=True), texto=CONS.IPA_VCV[g])
                revisar.append(f'{k}  (consoante /{g}/ fora do esperado: vozeado {vz:.2f}, chiado {hf:.2f}; o novo som ficou em {k}_candidato)')
            else:
                revisar.append(f'{k}  (consoante /{g}/: recorte falhou)')
            if k in man['itens']: man['itens'][k].pop('legado', None)
            continue
        if a.motor == 'azure' and (not f or f['tipo'] not in ('vogal', 'continua')):
            apoio = (f or {}).get('apoio') or (g + 'A' if len(g) == 1 else g)
            ipa = ipa_silaba(apoio)
            if ipa:
                x, taxa, _ = motor.sintetizar([('x', 'ipa:' + ipa + '|' + pronunciavel(apoio), vl)])['x']
                registrar(k, aparar_rel(x, taxa), taxa, 'azure-ipa', {'apoio': apoio}, texto=ipa); continue
        if a.motor == 'azure' and f and f['tipo'] == 'vogal':
            ipa = {'A': 'ˈa', 'E': 'ˈe', 'Ê': 'ˈe', 'É': 'ˈɛ', 'I': 'ˈi', 'O': 'ˈo', 'Ô': 'ˈo', 'Ó': 'ˈɔ', 'U': 'ˈu', 'Ã': 'ˈɐ̃'}.get(g)
            if ipa:
                x, taxa, _ = motor.sintetizar([('x', 'ipa:' + ipa + '|' + g.lower(), vl)])['x']; xs = aparar_rel(x, taxa)
                if len(xs) < taxa * 0.5: xs = prolongar(xs, taxa, 650)
                registrar(k, xs, taxa, 'azure-ipa', texto=ipa); continue
        if k in PRON or f is None or f['tipo'] != 'continua':
            cands = [PRON[k]] if k in PRON else ([texto_fala(it, D, PRON)] + VOGAL_TTS_ALT.get((f.get('tts') or '').upper() if f else '', []) if f else candidatos_silaba(g))
            ok = None
            for c in dict.fromkeys(cands):
                x, taxa, _ = motor.sintetizar([('x', c, vl)])['x']; xs = aparar_rel(x, taxa)
                if ok is None or silaba_ok(xs, taxa):
                    ok = (xs, taxa, c)
                    if silaba_ok(xs, taxa): break
            xs, taxa, c = ok
            if not silaba_ok(xs, taxa): revisar.append(f'{k}  (vogal/sílaba: tentativas {", ".join(dict.fromkeys(cands))})')
            if f and f['tipo'] == 'vogal' and len(xs) < taxa * 0.5: xs = prolongar(xs, taxa, 650)
            registrar(k, xs, taxa, a.motor, texto=c); continue
        cand = motor.sintetizar([('a', ALONGADO[g], vl), ('b', pronunciavel(CONTINUAS[g]), vl)])
        xa, ta, _ = cand['a']; xa = aparar_rel(xa, ta)
        seg = None
        if 0.35 * ta < len(xa) < 2.2 * ta:
            s2 = recortar_consoante(xa, ta)
            seg = xa if (s2 is None or len(s2) > 0.7 * len(xa)) else None
        if seg is not None:
            registrar(k, prolongar(seg, ta, 850), ta, a.motor + '-alongado', {'apoio': CONTINUAS[g]}); continue
        xb, tb, _ = cand['b']; seg = recortar_consoante(aparar_rel(xb, tb), tb)
        if seg is not None and len(seg) > 0.035 * tb and medir(seg, tb)[0] > -40:
            registrar(k, prolongar(seg, tb, 850), tb, 'recorte', {'apoio': CONTINUAS[g]}); continue
        if a.wikimedia:
            info = wikimedia(g)
            if info:
                xw, tw = carregar_audio_url(info['url']); registrar(k, prolongar(xw, tw, 850), tw, 'wikimedia')
                man['atribuicoes'] = [z for z in man['atribuicoes'] if z['fonema'] != g] + [dict(fonema=g, arquivo=info['arquivo'], autor=info['autor'], licenca=info['licenca'], url=info['pagina'])]
                continue
        revisar.append(f'{k}  (fonema contínuo /{g}/: rode com --wikimedia ou defina em pronuncias.json)')

    # ---- 4) frases das histórias e das fases (frase inteira + tempos das palavras, deslocados pela margem)
    for it in [x for x in itens if x['tipo'] in ('hist', 'frasejogo')]:
        k = it['chave']
        if existe(k) and existe(k + '_lento'): continue
        toks = tokenizar(it['frase']); tx = texto_fala(it, D, PRON)
        res = motor.sintetizar([(k, tx, vn), (k + '_lento', tx, vl)])
        for nome in (k, k + '_lento'):
            if nome not in res: continue
            x, taxa, pw = res[nome]
            if len(pw) == len(toks):
                pal = [{'ini': int(p['ini']), 'fim': int(p['fim'])} for p in pw]; xo = x
            elif a.motor == 'azure' and len(toks) > 1:
                # O Azure (REST) não informa o tempo de cada palavra. Mantém a frase NATURAL e estima os tempos:
                # a duração de cada palavra dita sozinha vira a proporção, e cada fronteira cai no vale de energia mais próximo.
                wr = motor.sintetizar([(f'w{i}', tk['palavra'].lower(), vn if nome == k else vl) for i, tk in enumerate(toks)])
                dur = [len(aparar_rel(wr[f'w{i}'][0], wr[f'w{i}'][1])) / wr[f'w{i}'][1] if f'w{i}' in wr else 0.3 for i in range(len(toks))]
                xo = aparar_rel(x, taxa); pal = tempos_estimados(xo, taxa, dur)
            else:
                partes, pal, t = [], [], 0
                wr = motor.sintetizar([(f'w{i}', tk['palavra'].lower(), vn if nome == k else vl) for i, tk in enumerate(toks)])
                for i, tk in enumerate(toks):
                    xw, taxa, _ = wr[f'w{i}']; xw = aparar_rel(xw, taxa); d = int(len(xw) / taxa * 1000)
                    pal.append({'ini': t, 'fim': t + d}); partes.append(xw); t += d
                    partes.append(np.zeros(int(taxa * 0.12), 'float32')); t += 120
                xo = np.concatenate(partes)
            # margem só no fim e no início (sem aparar o meio, para manter os tempos)
            ini = int(taxa * MARGEM_INI_MS / 1000)
            xo = np.concatenate([np.zeros(ini, 'float32'), xo.astype('float32'), np.zeros(int(taxa * MARGEM_FIM_MS / 1000), 'float32')])
            pal = [{'ini': p['ini'] + MARGEM_INI_MS, 'fim': p['fim'] + MARGEM_INI_MS} for p in pal]
            sils = [tempos_silabas(tk, p['ini'], p['fim']) for tk, p in zip(toks, pal)]
            xo = normalizar(xo, taxa); pico, lufs = medir(xo, taxa)
            man['itens'][nome] = dict(arquivo=salvar(xo, taxa, nome), ms=int(len(xo) / taxa * 1000), origem=a.motor, pico=pico, lufs=lufs, palavras=pal, silabas=sils)

    # ---- 5) palavra silabada: "pê … ra" com a pronúncia que cada sílaba tem NAQUELA palavra (R fraco, S com som de Z,
    #         vogal aberta/fechada, átona final), recortada nas pausas em silpal_<palavra>_<n>
    sb = [it for it in itens if it['tipo'] == 'silabado' and not existe(it['chave'])]
    if sb and a.motor != 'azure':
        print(f'Palavra silabada: {len(sb)} itens ignorados (precisa do motor azure, que aceita a pronúncia exata).'); sb = []
    if sb:
        TAB = SIL.carregar_tabela(); print(f'Gerando {len(sb)} palavras silabadas...')
        for i in range(0, len(sb), 40):
            lote = []; info = {}
            for it in sb[i:i + 40]:
                ipas = SIL.ipa_palavra(it['texto'], it['silabas'], TAB)
                if not ipas: revisar.append(f"{it['chave']}  (sem pronúncia automática: escreva em ferramentas/pronuncia_palavras.json)"); continue
                lote.append((it['chave'], 'ssml:' + SIL.ssml_silabado(ipas, it['silabas']), vn)); info[it['chave']] = (it, ipas)
            res = motor.sintetizar(lote)
            # sem as pausas esperadas: tenta de novo com pausas mais longas
            refazer = [k for k, (x, taxa, _) in res.items() if not SIL.dividir(aparar_rel(x, taxa), taxa, len(info[k][0]['silabas']))]
            if refazer:
                res2 = motor.sintetizar([(k, 'ssml:' + SIL.ssml_silabado(info[k][1], info[k][0]['silabas'], 750), vn) for k in refazer])
                res.update(res2)
            # sílabas de início fraco (R fraco, LH, NH): faladas com a vogal anterior da palavra e recortadas (ver silabado.py)
            port = [(k, j) for k in res for j in range(len(info[k][1])) if SIL.precisa_portador(info[k][1], j)]
            rp = cortar_apoio([(f'{k}#{j}', 'ssml:' + SIL.ssml_portador(info[k][1], j, info[k][0]['silabas']), vn) for k, j in port]) if port else {}
            for k, (x, taxa, _) in res.items():
                it, ipas = info[k]; n = len(it['silabas'])
                partes = SIL.dividir(aparar_rel(x, taxa), taxa, n)
                if not partes:
                    registrar(k, x, taxa, 'azure-silabado', dict(silabas=n, ipa=ipas, suspeito=True), texto=' · '.join(ipas))
                    revisar.append(f"{k}  (não achou {n - 1} pausa(s) entre as sílabas; o jogo usa as sílabas isoladas)"); continue
                partes = [aparar_rel(pj, taxa) for pj in partes]
                trocadas = []
                for j in range(n):
                    if f'{k}#{j}' not in rp: continue
                    y, tp = rp[f'{k}#{j}']
                    if y is not None and tp != taxa:   # SDK em 24 kHz e REST noutra taxa: iguala para emendar
                        y = np.interp(np.arange(0, len(y), tp / taxa), np.arange(len(y)), y).astype('float32')
                    if y is not None and len(y) > taxa * .12: partes[j] = y; trocadas.append(j)
                    else: revisar.append(f"{k}  (sílaba {j + 1} de início fraco: o recorte com a vogal de apoio falhou; ficou a sílaba da fala pausada)")
                # a palavra silabada inteira é refeita com os mesmos pedaços (o Junta-Junta toca exatamente o que a criança ouve ao tocar cada sílaba)
                pausa = np.zeros(int(taxa * .45), 'float32')
                xs = np.concatenate([np.concatenate([pj.astype('float32'), pausa]) if j < n - 1 else pj.astype('float32') for j, pj in enumerate(partes)])
                registrar(k, xs, taxa, 'azure-silabado', dict(silabas=n, ipa=ipas, **({'apoio': trocadas} if trocadas else {})), texto=' · '.join(ipas))
                base = k[len('silabado_'):]
                for j, pj in enumerate(partes): registrar(f'silpal_{base}_{j}', pj, taxa, 'azure-silabado', dict(de=k), texto=ipas[j])
            print(f'  {min(i + 40, len(sb))}/{len(sb)}  ({time.time() - t0:.0f}s)'); salvar_manifest()

    man['gerado'] = time.strftime('%Y-%m-%d %H:%M'); man['voz'] = motor.voz; man['motor'] = a.motor
    man['margemIniMs'] = MARGEM_INI_MS; man.pop('sincronizado', None)
    salvar_manifest()
    with open(os.path.join(PASTA, 'revisar.txt'), 'w', encoding='utf-8') as f:
        f.write('Sons que a verificação automática considerou suspeitos (possível soletração ou corte).\n'
                'Escute em Área dos Pais → Banco de Áudio. Para corrigir, escreva a grafia desejada em\n'
                'ferramentas/pronuncias.json (ex.: "silaba_ve": "vê") e rode: python gerar_audios.py --tipos silaba,fonema\n\n')
        f.write('\n'.join(revisar) or '(nenhum)')
    if any(corte_apoio.values()):
        print(f"Vogal de apoio: {corte_apoio['visema']} cortes pelos fonemas do Azure, {corte_apoio['energia']} pela energia, {corte_apoio['falhou']} falharam")
    print(f'Banco gerado em {time.time() - t0:.0f}s com a voz {motor.voz}. Suspeitos para revisar: {len(revisar)} (veja audio/revisar.txt)')
    falhas = getattr(motor, 'falhas', 0); oks = getattr(motor, 'ok', 0)
    if falhas: print(f'Pedidos que falharam: {falhas} de {falhas + oks}. Último erro: {motor.ultimo_erro}')
    if falhas and falhas > oks:
        sys.exit(f'A maior parte dos pedidos falhou ({falhas} de {falhas + oks}): {motor.ultimo_erro}. O banco NÃO deve ser publicado.')
    if a.amostra: print('Escute os arquivos em audio_amostra/. Depois rode sem --amostra.')
    qualidade(man, itens, D)


def qualidade(man, itens, D):
    ausentes = [it['chave'] for it in itens if it['chave'] not in man['itens']]
    silenciosos = [k for k, v in man['itens'].items() if v.get('pico', 0) < -40]
    fora = [k for k, v in man['itens'].items() if v.get('lufs') is not None and not (-18 <= v['lufs'] <= -14)]
    anormais = []
    for k, v in man['itens'].items():
        tipo = k.split('_')[0]
        lim = {'silaba': (120, 1800), 'palavra': (180, 3500), 'fonema': (300, 1500), 'nome': (150, 1500)}.get(tipo)
        if lim and not (lim[0] <= v['ms'] <= lim[1] * (1.6 if k.endswith('_lento') else 1)): anormais.append(f"{k} ({v['ms']} ms)")
    print('\n=== CHECAGEM DE QUALIDADE ===')
    print(f'Ausentes: {len(ausentes)}'); [print('  -', x) for x in ausentes[:30]]
    print(f'Silenciosos (pico < −40 dBFS): {len(silenciosos)}'); [print('  -', x) for x in silenciosos[:30]]
    print(f'Volume fora de −16 ±2 LUFS: {len(fora)}  (itens muito curtos podem medir fora da faixa)'); [print('  -', x) for x in fora[:15]]
    print(f'Duração anormal: {len(anormais)}'); [print('  -', x) for x in anormais[:30]]
    print('Escute 100% dos fonemas e sílabas (painel "Banco de Áudio" na Área dos Pais) antes do piloto.')

if __name__ == '__main__':
    principal()
