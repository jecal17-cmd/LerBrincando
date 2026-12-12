/* Gera ../data.js a partir de fonte_dados.js + fonte_palavras.js
   Uso: node ferramentas/construir_dados.js */
const fs = require('fs');
const path = require('path');
const N = require('../nucleo.js');
const F = require('./fonte_dados.js');
const brutas = require('./fonte_palavras.js');

// 1) Ordem de ensino: unidade → índice da fase em que é introduzida
const ordem = {};
F.fases.forEach((f, i) => { f.mundo = Number(f.id.split('.')[0]); (f.novos || []).forEach((t) => { if (ordem[t] === undefined) ordem[t] = i; }); });

// 2) Banco de palavras com campos derivados
const linhas = brutas.trim().split('\n').map((l) => l.trim()).filter(Boolean);
const palavras = linhas.map((l) => {
  const [p, s, e] = l.split(/\s+/);
  const silabas = s.split('-');
  const an = N.analisar(silabas, p);
  let faseMin = -1; let ok = true;
  an.tags.forEach((t) => { if (ordem[t] === undefined) ok = false; else faseMin = Math.max(faseMin, ordem[t]); });
  return {
    p, s: silabas, e, cod: N.codigoEmoji(e),
    g: an.tags, padrao: N.categoriaPadrao(an),
    faseMin: ok ? faseMin : null,
    mundo: ok ? F.fases[faseMin].mundo : null,
    rima: N.chaveRima(silabas), ini: N.somInicial(silabas, p)
  };
});
// 2b) Sons (fonemas) da palavra, para o Robô dos Sons. Só palavras de vogais e consoantes CONTÍNUAS (sons que dá para
//     esticar sem distorcer: mmm, sss, fff...) em sílabas simples. O som segue a fala do Brasil: S entre vogais = Z,
//     E e O da sílaba final fechados como se escrevem (MOLE = M-Ó-L-Ê; decisão de 12/12/2026), pretônicas fechadas; E/O tônicos sem acento vêm da tabela
//     ferramentas/pronuncia_palavras.json (sem a informação, a palavra fica de fora).
const PRON = JSON.parse(fs.readFileSync(path.join(__dirname, 'pronuncia_palavras.json'), 'utf8'));
const CONT = { F: 'F', V: 'V', M: 'M', N: 'N', L: 'L', S: 'S', Z: 'Z', J: 'J', X: 'X', CH: 'X', NH: 'NH', LH: 'LH' };
const VOG_AC = { 'Á': 'A', 'É': 'É', 'Ê': 'Ê', 'Í': 'I', 'Ó': 'Ó', 'Ô': 'Ô', 'Ú': 'U' };
function fonemasDaPalavra(p, silabas, tags) {
  if (tags.includes('X_VARIOS') || tags.includes('H')) return null;
  const t = N.tonica(silabas); const out = [];
  for (let i = 0; i < silabas.length; i++) {
    const m = /^(CH|NH|LH|[FVMNLSZJX])?([AEIOUÁÉÍÓÚÊÔ])$/.exec(silabas[i]);
    if (!m) return null;
    if (m[1]) out.push(m[1] === 'S' && i > 0 ? 'Z' : CONT[m[1]]);
    let v = m[2];
    if (VOG_AC[v]) v = VOG_AC[v];
    else if (i === t) {
      if (v === 'E' || v === 'O') { const q = (PRON.vogal || {})[p]; if (!q) return null; v = { 'é': 'É', 'ê': 'Ê', 'ó': 'Ó', 'ô': 'Ô' }[q]; if (!v) return null; }
    } else v = { E: 'Ê', O: 'Ô' }[v] || v;   // átonas (inclusive a final): fechadas, nunca I/U
    out.push(v);
  }
  return out;
}
palavras.forEach((w) => { const f = fonemasDaPalavra(w.p, w.s, w.g); if (f) w.fon = f; });

const porRima = {};
palavras.forEach((w) => { (porRima[w.rima] = porRima[w.rima] || []).push(w.p); });
palavras.forEach((w) => {
  w.rimas = porRima[w.rima].filter((x) => x !== w.p).slice(0, 8);
  const par = F.pares.find((x) => x.a === w.p || x.b === w.p);
  w.parMinimo = par ? { par: par.par, com: par.a === w.p ? par.b : par.a } : null;
});

const saida = Object.assign({}, F, { palavras, ordemEnsino: ordem, geradoEm: new Date().toISOString() });

// 3) Escrita: data.js (JSON legível; uma palavra por linha)
let json = JSON.stringify(saida, null, 1);
json = json.replace(/\{\n\s+"p": [\s\S]*?\n\s\s\}/g, (m) => m.replace(/\n\s*/g, ' '));
const cab = '/* Ler Brincando — data.js (GERADO por ferramentas/construir_dados.js — edite a fonte e rode o script)\n' +
  '   Banco de palavras, fases, histórias, elogios, falas e regras. Formato JSON para o gerar_audios.py ler. */\n';
fs.writeFileSync(path.join(__dirname, '..', 'data.js'), cab + 'window.DADOS = ' + json + ';\n');
fs.writeFileSync(path.join(__dirname, '..', 'data.json'), JSON.stringify(saida));
const semMundo = palavras.filter((w) => w.mundo === null).map((w) => w.p);
console.log('palavras:', palavras.length, '| fases:', F.fases.length, '| histórias:', F.historias.length);
console.log('Robô dos Sons:', palavras.filter((w) => w.fon).map((w) => w.p + '=' + w.fon.join('')).join(' '));
console.log('por mundo:', JSON.stringify(palavras.reduce((a, w) => { a[w.mundo] = (a[w.mundo] || 0) + 1; return a; }, {})));
if (semMundo.length) console.log('SEM MUNDO (unidade não ensinada):', semMundo.join(', '));
