"""Som das consoantes sem gravar voz (v1.4.9; S F X M N L V Z J trocados na v1.4.12), escolhido por escuta.

Voz sintética comum não diz consoante isolada, e recortar e esticar a fala gera ruído. Aqui cada grupo é feito de um jeito:
  S F X M N L V Z J  ElevenLabs (voz Graziella, narradora infantil pt-BR, modelo eleven_v3), texto "[softly] Ssssssssssss…"
                   (X = "Shhhhhhhhhhh…"); só o trecho da consoante é recortado (janela em ELEVEN). Escolha do
                   responsável em 05/12/2026, take a take, em comparação com os sons da v1.4.9.
                   O J veio de um take do próprio responsável (eleven_v4, voz lWq4KDY8znfkV0DrK8Vb).
  P B T D C G  só a consoante (v1.5.1; antes era a família PA-PE-PI-PO-PU, que a criança ouvia como sílabas): recorte
               da sílaba da Francisca com E fechado (PÊ, BÊ, TÊ, DÊ, QUÊ, GUÊ) da explosão até o comecinho da vogal
               (VOGAL_MS, que some num fade); nas sonoras entra o fim do murmúrio vozeado antes da explosão
O resultado vai para audio/fonema_<letra>.mp3 com origem "sintetico" (gerar_audios.py não sobrescreve esses itens).

Fontes em ferramentas/fontes_sons/ (<letra>_elevenlabs = take original do ElevenLabs). Precisa de: pip install soundfile pyloudnorm + ffmpeg.
Uso: python ferramentas/sons_sinteticos.py [--letras S,F,...]"""
import argparse, json, os, shutil, subprocess
from scipy.signal import resample_poly
import numpy as np, soundfile as sf, pyloudnorm as pyln

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUDIO = os.path.join(RAIZ, 'audio')
FONTES = os.path.join(RAIZ, 'ferramentas', 'fontes_sons')
TAXA = 24000
MARGEM_INI, MARGEM_FIM = .07, .06

ELEVEN = {  # trecho da consoante no take do ElevenLabs (s): sem a respiração inicial nem a vogal/estalo do fim
    'S': (.08, 1.15), 'F': (.05, .78), 'X': (.05, 1.15), 'M': (.12, 1.45),
    'N': (.12, .98), 'L': (.30, 1.95), 'V': (.12, 1.50), 'Z': (.05, .72),
    'J': (.05, 1.30),   # outra voz (lWq4KDY8znfkV0DrK8Vb), modelo eleven_v4: escolha do responsável
}
OCLUSIVA = {'P': 'pe', 'T': 'te', 'C': 'que', 'B': 'be', 'D': 'de', 'G': 'gue'}   # sílaba de onde sai a consoante
SONORAS = {'B', 'D', 'G'}
VOGAL_MS = 45        # quanto da vogal fica depois da explosão (o fade de 30 ms apaga quase tudo: soa "p", não "pê")
MURMURIO_MS = 45     # nas sonoras, quanto do vozeamento antes da explosão entra


def ler(caminho, taxa=TAXA):
    if not shutil.which('ffmpeg'):   # sem ffmpeg: o soundfile (libsndfile >= 1.1) lê MP3
        x, sr = sf.read(caminho); x = x if x.ndim == 1 else x.mean(1)
        return resample_poly(x, taxa, sr) if sr != taxa else x
    out = subprocess.run(['ffmpeg', '-v', 'error', '-i', caminho, '-f', 'f32le', '-ac', '1', '-ar', str(taxa), '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(out, 'float32').astype('float64')


def envelope(n, ataque=.06, soltura=.14):
    e = np.ones(n); a = int(ataque * TAXA); s = int(soltura * TAXA)
    e[:a] = np.sin(np.linspace(0, np.pi / 2, a)) ** 2
    e[-s:] = np.cos(np.linspace(0, np.pi / 2, s)) ** 2
    return e


def gravar(chave, x, man, extra, normalizar=True):
    """Normaliza a −16 LUFS (pico ≤ −1,5 dBFS), põe as margens de silêncio do banco e grava o MP3.
    Som curto demais para medir LUFS (consoante oclusiva) fica no volume da sílaba de onde saiu (já a −16 LUFS)."""
    if normalizar: x = x * 10 ** ((-16 - pyln.Meter(TAXA, block_size=.2).integrated_loudness(x)) / 20)
    if np.abs(x).max() > .84: x *= .84 / np.abs(x).max()
    x = np.concatenate([np.zeros(int(MARGEM_INI * TAXA)), x, np.zeros(int(MARGEM_FIM * TAXA))])
    wav = os.path.join(AUDIO, chave + '.wav')
    if shutil.which('ffmpeg'):
        sf.write(wav, x.astype('float32'), TAXA)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', wav, '-ar', str(TAXA), '-b:a', '64k', os.path.join(AUDIO, chave + '.mp3')], check=True)
        os.remove(wav)
    else:
        sf.write(os.path.join(AUDIO, chave + '.mp3'), x.astype('float32'), TAXA, format='MP3')
    pico = round(20 * np.log10(np.abs(x).max()), 1)
    man['itens'][chave] = dict(arquivo=chave + '.mp3', ms=int(len(x) / TAXA * 1000), origem='sintetico', pico=pico, lufs=-16, **extra)


def oclusiva(g, man):
    """Só a consoante: da explosão (nas sonoras, do fim do murmúrio) até VOGAL_MS depois do início da vogal."""
    x = ler(os.path.join(AUDIO, man['itens']['silaba_' + OCLUSIVA[g]]['arquivo']))
    h = int(.005 * TAXA); w = int(.01 * TAXA)
    rms = np.array([np.sqrt((x[i:i + w] ** 2).mean()) for i in range(0, len(x) - w, h)])
    vogal = int(np.argmax(rms > .4 * rms.max())) * h                      # início da vogal (energia sobe de vez)
    ini = int(np.argmax(rms > .03 * rms.max())) * h                       # explosão (surda) ou começo do murmúrio
    if g in SONORAS: ini = max(ini, vogal - int(MURMURIO_MS / 1000 * TAXA))
    else: ini = max(0, ini - int(.005 * TAXA))
    y = x[ini:vogal + int(VOGAL_MS / 1000 * TAXA)].copy()
    a = int((.02 if g in SONORAS else .003) * TAXA); s = int(.03 * TAXA)
    y[:a] *= np.sin(np.linspace(0, np.pi / 2, a)) ** 2
    y[-s:] *= np.cos(np.linspace(0, np.pi / 2, s)) ** 2
    return y


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--letras', default=None)
    a = ap.parse_args()
    todas = list(ELEVEN) + list(OCLUSIVA)
    letras = a.letras.upper().split(',') if a.letras else todas
    man = json.load(open(os.path.join(AUDIO, 'manifest.json'), encoding='utf-8'))
    for g in letras:
        k = 'fonema_' + g.lower()
        if g in ELEVEN:
            i, f = ELEVEN[g]
            x = ler(os.path.join(FONTES, f'{g.lower()}_elevenlabs.mp3'))[int(i * TAXA):int(f * TAXA)]
            gravar(k, x * envelope(len(x), .06, .12), man, {'metodo': 'elevenlabs', 'voz': 'ElevenLabs v4 (lWq4KDY8znfkV0DrK8Vb)' if g == 'J' else 'Graziella (ElevenLabs v3)'})
            man['atribuicoes'] = [z for z in man.get('atribuicoes', []) if z.get('fonema') != g]   # não usa mais o Wikimedia
        elif g in OCLUSIVA:
            gravar(k, oclusiva(g, man), man, {'metodo': 'oclusiva', 'de': 'silaba_' + OCLUSIVA[g]}, normalizar=False)
        print(k, man['itens'][k]['ms'], 'ms')
    json.dump(man, open(os.path.join(AUDIO, 'manifest.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    with open(os.path.join(AUDIO, 'manifest.js'), 'w', encoding='utf-8') as fh:
        fh.write('window.AUDIO_MANIFEST = ' + json.dumps(man, ensure_ascii=False, separators=(',', ':')) + ';\n')


if __name__ == '__main__':
    main()
