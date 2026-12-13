/* ==========================================================================
   Ler Brincando — game.js  (interface, áudio, cenas e minijogos)
   Depende de: nucleo.js, data.js, motor.js, validadores.js (e opcionalmente audio/manifest.js)
   ========================================================================== */
(function () {
  'use strict';
  const D = window.DADOS;
  const N = window.Nucleo;
  const Motor = window.criarMotor(D);
  const PARAMS = new URLSearchParams(location.search);
  const DEBUG = PARAMS.get('debug') === '1';
  const CHAVE_LS = 'lerBrincando.v1';
  const $ = (s, r = document) => r.querySelector(s);
  const dormir = (ms) => new Promise((r) => setTimeout(r, ms));

  // ======================================================================
  // 1. ESTADO E ARMAZENAMENTO (localStorage)
  // ======================================================================
  const CONFIG_PADRAO = {
    voz: '', taxa: 0.95, fonemaModo: 'auto', respiroMs: 90, nomesFiguras: 'auto', caixa: 'alta', musica: false, volMusica: 0.5, efeitos: true, volEfeitos: 0.7, volVoz: 1,
    micConsent: false, mic: false, limiteSessaoMin: 20, limiteDiaMin: 40, altoContraste: false, menosEstimulos: false,
    karaokePalavraAPalavra: false, manterTela: false
  };
  const Store = {
    dados: null,
    carregar() {
      try { this.dados = JSON.parse(localStorage.getItem(CHAVE_LS)); } catch (e) { this.dados = null; }
      if (!this.dados || !Array.isArray(this.dados.perfis)) this.dados = { versao: 1, perfis: [], atual: null, config: {} };
      this.dados.config = Object.assign({}, CONFIG_PADRAO, this.dados.config || {});
      if (!this.dados.config.migrou12) { if (this.dados.config.taxa === 0.85 || this.dados.config.taxa === 1) this.dados.config.taxa = 0.95; this.dados.config.migrou12 = true; }
      // completa campos novos em perfis antigos
      this.dados.perfis.forEach((p) => { const base = Motor.novoPerfil(p.nome, p.avatar); Object.keys(base).forEach((k) => { if (p[k] === undefined) p[k] = base[k]; }); Object.keys(base.stats).forEach((k) => { if (p.stats[k] === undefined) p.stats[k] = 0; }); });
      if (DEBUG) { const off = Number(sessionStorage.getItem('lbDebugDias') || 0); Motor.offsetDias = off; }
    },
    salvar() { try { localStorage.setItem(CHAVE_LS, JSON.stringify(this.dados)); } catch (e) { console.warn('Falha ao salvar', e); } },
    get cfg() { return this.dados.config; },
    get perfil() { return this.dados.perfis.find((p) => p.id === this.dados.atual) || null; }
  };
  Store.carregar();

  // ======================================================================
  // 2. UTILITÁRIOS DE INTERFACE
  // ======================================================================
  function el(tag, attrs, ...filhos) {
    const e = document.createElement(tag);
    if (attrs) for (const [k, v] of Object.entries(attrs)) {
      if (v === null || v === undefined || v === false) continue;
      if (k === 'class') e.className = v;
      else if (k === 'html') e.innerHTML = v;
      else if (k.startsWith('on')) e.addEventListener(k.slice(2), v);
      else if (k === 'style' && typeof v === 'object') Object.assign(e.style, v);
      else e.setAttribute(k, v === true ? '' : v);
    }
    filhos.flat().forEach((f) => { if (f === null || f === undefined || f === false) return; e.append(f.nodeType ? f : document.createTextNode(String(f))); });
    return e;
  }
  const app = $('#app');
  function tela(...filhos) { app.innerHTML = ''; filhos.forEach((f) => f && app.append(f)); window.scrollTo(0, 0); }
  // Formata texto conforme a configuração (letra bastão ou minúscula)
  const fmt = (t) => (Store.cfg.caixa === 'baixa' ? N.maiusc(t).toLocaleLowerCase('pt-BR') : N.maiusc(t));
  const mostrarAmbas = () => (estado.mundoAtual >= 6);
  // Imagem: figura própria (figuras/, funciona offline) → emoji nativo do sistema, se não houver figura.
  // emCena = figura que faz parte de uma cena de história (aí valem as figuras de cena; ver figuras.js)
  function fig(emoji, cls, emCena) {
    const span = el('span', { class: cls || 'fig', 'aria-hidden': 'true' });
    const partes = N.separarEmojis(emoji);
    partes.forEach((pt) => {
      const propria = window.Figuras && window.Figuras.palavra(N.codigoEmoji(pt), emCena || partes.length > 1);
      if (!propria) { span.append(el('span', { class: 'emoji-nativo' }, pt)); return; }
      const img = el('img', { src: propria, class: 'fig-propria', alt: '', draggable: 'false', loading: 'lazy', decoding: 'async' });
      img.addEventListener('error', () => img.replaceWith(el('span', { class: 'emoji-nativo' }, pt)));
      span.append(img);
    });
    return span;
  }
  function toast(msg, ms = 2500) { const t = el('div', { class: 'toast', role: 'status' }, msg); document.body.append(t); setTimeout(() => t.remove(), ms); }
  function modal(conteudo, opcoes = {}) {
    return new Promise((resolve) => {
      const fundo = el('div', { class: 'modal-fundo', role: 'dialog', 'aria-modal': 'true' });
      const caixa = el('div', { class: 'modal' });
      const fechar = (v) => { fundo.remove(); resolve(v); };
      caixa.append(...[].concat(conteudo(fechar)));
      fundo.append(caixa); document.body.append(fundo);
      if (opcoes.fecharFora) fundo.addEventListener('click', (e) => { if (e.target === fundo) fechar(null); });
    });
  }
  function aplicarModos() {
    document.body.classList.toggle('alto-contraste', !!Store.cfg.altoContraste);
    document.body.classList.toggle('menos-estimulos', !!Store.cfg.menosEstimulos);
  }
  aplicarModos();
  const reduzMovimento = () => window.matchMedia('(prefers-reduced-motion: reduce)').matches || Store.cfg.menosEstimulos;

  // ======================================================================
  // 3. SERVIÇO DE ÁUDIO  (v1.2)
  //    1) Banco de Áudio pré-gerado (vozes neurais: edge-tts, Kokoro ou Piper), tocado por Web Audio
  //       (sem cortar o início do som) com pequeno intervalo entre um som e outro.
  //    2) Voz do navegador: melhor voz neural disponível, velocidade calma, frases inteiras
  //       e SÍLABAS escritas de forma pronunciável ("ve" → "vé") para nunca soletrar.
  // ======================================================================
  function notaVoz(v) {
    let n = 0;
    if (/pt[-_]BR/i.test(v.lang)) n += 100; else if (/^pt/i.test(v.lang)) n += 10;
    if (/natural|neural|online/i.test(v.name)) n += 60;
    if (/thalita|francisca/i.test(v.name)) n += 15;
    if (/google/i.test(v.name)) n += 40;
    if (/luciana.*(premium|enhanced|aprimorad)/i.test(v.name)) n += 45;
    else if (/luciana|fernanda|felipe/i.test(v.name)) n += 20;
    if (/desktop|maria|daniel|eSpeak|compact/i.test(v.name)) n -= 30;
    if (!v.localService) n += 5;
    return n;
  }
  const ALONGADO = { M: 'mmm', N: 'nnn', L: 'lll', F: 'fff', V: 'vvv', S: 'sss', Z: 'zzz', X: 'chhh', J: 'jjj', NH: 'nhh', LH: 'lhh' };
  // Som das vogais: a fala natural do banco (a mesma do nome da letra), não o fonema isolado do Azure (IPA),
  // que sai esticado e robótico; o "e" isolado (F2 ≈ 2650 Hz) soava como "i". E = é, como no nome da letra.
  // Ê e Ã não têm fala natural no banco: continuam no fonema_*.
  const VOGAL_NATURAL = { A: 'nome_a', E: 'nome_e', 'É': 'nome_e', I: 'nome_i', O: 'palavra_o2', 'Ô': 'palavra_o2', 'Ó': 'nome_o', U: 'nome_u' };
  // Consoantes contínuas (M, S, F...): o arquivo é longo (até 1,8 s); toca só o começo, com fade, sem esticar.
  const CONTINUA_MAX_MS = 600;

  const Som = {
    ctx: null, manifest: window.AUDIO_MANIFEST || null, vozes: [], voz: null, token: 0, falando: false, cache: new Map(), buffers: new Map(), avisoVoz: '', vozNatural: false, fonteAtual: null,
    async desbloquear() {
      try {
        if (!this.ctx) this.ctx = new (window.AudioContext || window.webkitAudioContext)();
        if (this.ctx.state === 'suspended') await this.ctx.resume();
        const b = this.ctx.createBuffer(1, 1, 22050); const s = this.ctx.createBufferSource(); s.buffer = b; s.connect(this.ctx.destination); s.start(0);
      } catch (e) { /* sem Web Audio */ }
      if (!this.manifest && location.protocol.startsWith('http')) {
        try { const r = await fetch('audio/manifest.json', { cache: 'no-cache' }); if (r.ok) this.manifest = await r.json(); } catch (e) { /* sem banco */ }
      }
      Efeito.precarregar();
    },
    carregarVozes() {
      if (!('speechSynthesis' in window)) return;
      const escolher = () => {
        const todas = speechSynthesis.getVoices();
        this.vozes = todas.filter((v) => /^pt/i.test(v.lang)).sort((a, b) => notaVoz(b) - notaVoz(a));
        const br = this.vozes.filter((v) => /pt[-_]BR/i.test(v.lang));
        const pref = Store.cfg.voz && this.vozes.find((v) => v.name === Store.cfg.voz);
        this.voz = pref || this.vozes[0] || null;
        this.vozNatural = !!(this.voz && notaVoz(this.voz) >= 140);
        this.avisoVoz = !br.length ? (this.vozes.length ? 'Nenhuma voz pt-BR instalada: usando voz de Portugal como último recurso.' : 'Nenhuma voz em português instalada neste aparelho.')
          : (!this.vozNatural ? 'A voz deste navegador é sintética (robótica). Para uma voz natural: use o Microsoft Edge (voz "Francisca/Thalita Online (Natural)"), o Chrome ("Google português do Brasil") ou, melhor ainda, gere o Banco de Áudio.' : '');
      };
      escolher();
      speechSynthesis.onvoiceschanged = escolher;
    },
    chave(seg, lento) {
      const mapa = { palavra: 'palavra', silaba: 'silaba', fonema: 'fonema', nome: 'nome', frase: 'frase', hist: 'hist', frasejogo: 'frasejogo', silabado: 'silabado' };
      const base = (mapa[seg.k] || 'frase') + '_' + N.slug(seg.t);
      return lento ? base + '_lento' : base;
    },
    itemBanco(seg, lento) {
      if (!this.manifest || !this.manifest.itens) return null;
      // sílaba dentro de uma palavra: usa o recorte da palavra silabada (o som que ela tem NAQUELA palavra)
      if (seg.k === 'silaba' && seg.w && seg.i >= 0) { const sp = this.manifest.itens['silpal_' + N.slug(seg.w) + '_' + seg.i]; if (sp) return sp; }
      if (seg.k === 'fonema' && VOGAL_NATURAL[seg.t]) { const v = this.manifest.itens[VOGAL_NATURAL[seg.t]]; if (v) return v; }
      const it = lento ? (this.manifest.itens[this.chave(seg, true)] || this.manifest.itens[this.chave(seg)]) : this.manifest.itens[this.chave(seg)];
      return it || null;
    },
    origem(seg) {
      const it = this.itemBanco(seg);
      if (it) return (it.origem || 'banco') + (it.texto ? ' «' + it.texto + '»' : '') + (it.suspeito ? ' ⚠️ revisar' : '');
      if (seg.k === 'fonema' && D.fonemas[seg.t] && D.fonemas[seg.t].tipo === 'continua') return 'voz do navegador (' + this.modoFonema() + ')';
      const t = this.textoTTS(seg);
      return 'voz do navegador' + (t && t !== seg.t ? ' «' + t + '»' : '');
    },
    parar() {
      this.token++;
      if ('speechSynthesis' in window) speechSynthesis.cancel();
      if (this.audioAtual) { this.audioAtual.pause(); this.audioAtual = null; }
      if (this.fonteAtual) { try { this.fonteAtual.stop(); } catch (e) { /* */ } this.fonteAtual = null; }
      Musica.abaixar(false); this.falando = false;
    },
    textoTTS(seg) {
      if (seg.k === 'nome') return D.nomesLetras[seg.t] || seg.t;
      if (seg.k === 'palavra') return N.maiusc(seg.t).toLocaleLowerCase('pt-BR');
      if (seg.k === 'silaba') return N.pronunciavel(seg.t); // nunca soletrar: "ve" → "vé"
      if (seg.k === 'fonema') {
        const f = D.fonemas[seg.t];
        if (!f) return N.pronunciavel(seg.t);
        if (f.tipo === 'vogal') return f.tts;
        if (f.tipo === 'oclusiva') return N.pronunciavel(f.apoio); // oclusiva: SEMPRE dentro da sílaba
        const modo = this.modoFonema();
        if (modo === 'sintese') return null;
        if (modo === 'alongado') return ALONGADO[seg.t] || N.pronunciavel(f.apoio);
        return N.pronunciavel(f.apoio);
      }
      return seg.t;
    },
    modoFonema() {
      const m = Store.cfg.fonemaModo || 'auto';
      if (m !== 'auto') return m;
      return this.vozNatural ? 'alongado' : 'silaba';
    },
    /** Fala uma sequência de segmentos. Textos vizinhos viram UMA fala (entonação natural);
        sons do banco tocam um após o outro com um respiro entre eles. */
    async falar(segs, opc = {}) {
      this.parar();
      const meu = ++this.token;
      this.falando = true; Musica.abaixar(true);
      const respiro = Store.cfg.respiroMs === undefined ? 90 : Store.cfg.respiroMs;
      let tocouAntes = false;
      try {
        let grupo = [];
        const despejar = async () => { if (grupo.length) { const t = grupo.join(' ').replace(/\s+([,.!?])/g, '$1'); grupo = []; await this.tts(t, opc.lento, meu); tocouAntes = true; } };
        // palavra silabada sem gravação no banco: toca sílaba por sílaba, com pausa (cada uma no som da palavra, se houver)
        const lista = [];
        [].concat(segs).forEach((seg) => {
          if (seg && seg.k === 'silabado' && !this.itemBanco(seg)) (seg.s || []).forEach((s, i) => { if (i) lista.push({ k: 'pausa', ms: 500 }); lista.push({ k: 'silaba', t: s, w: seg.t, i }); });
          else lista.push(seg);
        });
        for (const seg of lista) {
          if (meu !== this.token) return false;
          if (!seg) continue;
          if (seg.k === 'pausa') { if (grupo.length && seg.ms <= 450) { if (!/[,.!?:;]$/.test(grupo[grupo.length - 1])) grupo[grupo.length - 1] += ','; continue; } await despejar(); await dormir(seg.ms); tocouAntes = false; continue; }
          const it = this.itemBanco(seg, opc.lento);
          if (it) {
            await despejar(); if (meu !== this.token) return false;
            // devagar = versão _lento gravada (se houver) ou mais pausa entre os sons. Nunca toca mais lento:
            // esticar o arquivo deixava a voz grave e robótica.
            if (tocouAntes) await dormir(opc.lento ? Math.max(respiro, 300) : respiro);
            const curto = seg.k === 'fonema' && D.fonemas[seg.t] && D.fonemas[seg.t].tipo === 'continua' ? CONTINUA_MAX_MS : 0;
            await this.tocarArquivo('audio/' + it.arquivo, meu, 1, curto);
            tocouAntes = true; continue;
          }
          const t = this.textoTTS(seg);
          if (t === null) { await despejar(); await Sintese.fonema(seg.t); await dormir(80); grupo.push(N.pronunciavel(D.fonemas[seg.t].apoio)); continue; }
          if (seg.k === 'silaba' || seg.k === 'fonema' || seg.k === 'nome') { await despejar(); if (meu !== this.token) return false; if (tocouAntes) await dormir(respiro); await this.tts(t, opc.lento, meu, true); tocouAntes = true; continue; }
          grupo.push(t);
        }
        await despejar();
      } finally { if (meu === this.token) { this.falando = false; Musica.abaixar(false); } }
      return true;
    },
    /** Toca um arquivo do banco. Em http(s) usa Web Audio (início exato, sem corte);
        em file:// usa o elemento <audio>. */
    async tocarArquivo(src, meu, taxa = 1, maxMs = 0) {
      if (this.ctx && location.protocol.startsWith('http')) {
        try {
          let buf = this.buffers.get(src);
          if (!buf) { const r = await fetch(src); buf = await this.ctx.decodeAudioData(await r.arrayBuffer()); this.buffers.set(src, buf); if (this.buffers.size > 400) this.buffers.delete(this.buffers.keys().next().value); }
          if (meu !== this.token) return;
          if (this.ctx.state === 'suspended') await this.ctx.resume();
          return await new Promise((resolve) => {
            const fonte = this.ctx.createBufferSource(); const g = this.ctx.createGain();
            fonte.buffer = buf; fonte.playbackRate.value = taxa; g.gain.value = Store.cfg.volVoz;
            fonte.connect(g).connect(this.ctx.destination);
            this.fonteAtual = fonte;
            const durS = maxMs ? Math.min(buf.duration / taxa, maxMs / 1000) : buf.duration / taxa;
            const t = setTimeout(resolve, durS * 1000 + 400);
            fonte.onended = () => { clearTimeout(t); resolve(); };
            const t0 = this.ctx.currentTime + 0.02;
            fonte.start(t0);
            if (maxMs && durS < buf.duration / taxa) {
              // corta com fade de 120 ms (sem estalo)
              g.gain.setValueAtTime(Store.cfg.volVoz, t0 + durS - 0.12);
              g.gain.linearRampToValueAtTime(0.0001, t0 + durS);
              fonte.stop(t0 + durS + 0.01);
            }
          });
        } catch (e) { /* cai para <audio> */ }
      }
      return new Promise((resolve) => {
        let a = this.cache.get(src);
        if (!a) { a = new Audio(src); a.preload = 'auto'; this.cache.set(src, a); }
        a.currentTime = 0; a.volume = Store.cfg.volVoz; a.playbackRate = taxa; if ('preservesPitch' in a) a.preservesPitch = true; this.audioAtual = a;
        let corte = null;
        const fim = () => { a.removeEventListener('ended', fim); a.removeEventListener('error', fim); clearTimeout(seg); clearInterval(corte); if (maxMs) { a.pause(); a.volume = Store.cfg.volVoz; } resolve(); };
        a.addEventListener('ended', fim); a.addEventListener('error', fim);
        const seg = setTimeout(fim, maxMs ? maxMs / taxa + 50 : 20000);
        if (maxMs) { const ini = Date.now() + maxMs / taxa - 120; corte = setInterval(() => { const r = (Date.now() - ini) / 120; if (r > 0) a.volume = Math.max(0, Store.cfg.volVoz * (1 - r)); }, 20); }
        a.play().catch(() => fim());
      });
    },
    async tts(texto, lento, meu, curto) {
      if (!('speechSynthesis' in window) || !texto) return dormir(250);
      await dormir(30);
      const pedacos = texto.length > 180 ? (String(texto).match(/[^.!?;]+[.!?;]*/g) || [texto]) : [texto];
      for (const p of pedacos) {
        if (meu !== undefined && meu !== this.token) return;
        await new Promise((resolve) => {
          const u = new SpeechSynthesisUtterance(p.trim());
          u.lang = (this.voz && this.voz.lang) || 'pt-BR'; if (this.voz) u.voice = this.voz;
          const base = Store.cfg.taxa || 0.95;
          u.rate = Math.max(0.55, base * (lento ? 0.8 : 1) * (curto && !lento ? 0.92 : 1));
          u.pitch = 1; u.volume = Store.cfg.volVoz;
          let feito = false; const fim = () => { if (!feito) { feito = true; clearTimeout(t); resolve(); } };
          u.onend = fim; u.onerror = fim;
          const t = setTimeout(fim, 2500 + p.length * 120 / u.rate);
          speechSynthesis.speak(u);
        });
      }
    },
    /** Pré-carrega os arquivos da próxima fase (o Service Worker guarda em cache) */
    preCarregar(itens) {
      if (!this.manifest || !location.protocol.startsWith('http')) return;
      const urls = new Set();
      const addSeg = (s) => { const it = this.itemBanco(s); if (it) urls.add('audio/' + it.arquivo); };
      itens.forEach((it) => { (it.pedido || []).forEach(addSeg); (it.opcoes || []).forEach((o) => o.falar && addSeg(o.falar)); if (it.palavra) addSeg({ k: 'palavra', t: it.palavra }); });
      urls.forEach((u) => fetch(u).catch(() => {}));
    }
  };
  Som.carregarVozes();

  // ---- Síntese de fonemas contínuos (alternativa quando não há Banco de Áudio)
  const Sintese = {
    ruido(ctx, dur) { const n = Math.floor(ctx.sampleRate * dur); const b = ctx.createBuffer(1, n, ctx.sampleRate); const d = b.getChannelData(0); for (let i = 0; i < n; i++) d[i] = Math.random() * 2 - 1; const s = ctx.createBufferSource(); s.buffer = b; return s; },
    fonema(g, dur = 0.8) {
      const ctx = Som.ctx; if (!ctx) return dormir(300);
      const t0 = ctx.currentTime + 0.02; const saida = ctx.createGain(); saida.connect(ctx.destination);
      const v = Store.cfg.volVoz * 0.5;
      saida.gain.setValueAtTime(0, t0); saida.gain.linearRampToValueAtTime(v, t0 + 0.06); saida.gain.setValueAtTime(v, t0 + dur - 0.08); saida.gain.linearRampToValueAtTime(0, t0 + dur);
      const fricativa = { S: [6000, 2.5, 0.9], Z: [6000, 2.5, 0.5], F: [3500, 0.6, 0.35], V: [3500, 0.6, 0.25], X: [3000, 2, 0.8], J: [3000, 2, 0.45] }[g];
      const vozeada = ['Z', 'V', 'J', 'M', 'N', 'L', 'NH', 'LH'].includes(g);
      if (fricativa) { const r = this.ruido(ctx, dur); const bp = ctx.createBiquadFilter(); bp.type = 'bandpass'; bp.frequency.value = fricativa[0]; bp.Q.value = fricativa[1]; const gg = ctx.createGain(); gg.gain.value = fricativa[2]; r.connect(bp).connect(gg).connect(saida); r.start(t0); r.stop(t0 + dur); }
      if (vozeada) {
        const o = ctx.createOscillator(); o.type = 'sawtooth'; o.frequency.value = 125;
        const lp = ctx.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = g === 'M' ? 320 : g === 'N' ? 420 : g === 'L' ? 900 : 500;
        const gg = ctx.createGain(); gg.gain.value = fricativa ? 0.35 : 0.8; o.connect(lp).connect(gg).connect(saida);
        if (g === 'L' || g === 'N') { const f2 = ctx.createBiquadFilter(); f2.type = 'bandpass'; f2.frequency.value = g === 'L' ? 1200 : 1600; f2.Q.value = 4; const g2 = ctx.createGain(); g2.gain.value = 0.25; o.connect(f2).connect(g2).connect(saida); }
        o.start(t0); o.stop(t0 + dur);
      }
      return dormir(dur * 1000 + 40);
    }
  };

  // ---- Arquivos de som (sons/efeitos e sons/musica, gerados no ElevenLabs): decodifica uma vez e guarda
  const Arquivo = {
    buf: new Map(), pend: new Map(),
    carregar(url) {
      if (this.buf.has(url)) return Promise.resolve(this.buf.get(url));
      if (this.pend.has(url)) return this.pend.get(url);
      const ctx = Som.ctx; if (!ctx || typeof fetch !== 'function') return Promise.resolve(null);
      const p = fetch(url).then((r) => (r.ok ? r.arrayBuffer() : null))
        .then((ab) => (ab ? new Promise((ok, falha) => ctx.decodeAudioData(ab, ok, falha)) : null))
        .then((b) => { if (b) this.buf.set(url, b); return b; })
        .catch(() => null)
        .finally(() => this.pend.delete(url));
      this.pend.set(url, p); return p;
    },
    soltar(url) { this.buf.delete(url); }
  };

  // ---- Efeitos sonoros: arquivo escolhido por escuta; se não carregar, usa o som sintetizado (Web Audio)
  const Efeito = {
    nomes: ['acerto', 'erro', 'estrela', 'moeda', 'bau', 'nivel', 'pagina', 'palma', 'clique'],
    ganhos: { acerto: 0.7, erro: 0.55, estrela: 0.6, moeda: 0.6, bau: 0.75, nivel: 0.75, pagina: 0.6, palma: 0.8, clique: 0.45 },
    url(nome) { return 'sons/efeitos/' + nome + '.mp3'; },
    precarregar() { if (Som.ctx) this.nomes.forEach((n) => Arquivo.carregar(this.url(n))); },
    nota(freq, ini, dur, tipo = 'sine', vol = 0.25) {
      const ctx = Som.ctx; if (!ctx || !Store.cfg.efeitos) return;
      const t = ctx.currentTime + ini; const o = ctx.createOscillator(); const g = ctx.createGain();
      o.type = tipo; o.frequency.setValueAtTime(freq, t);
      const v = vol * Store.cfg.volEfeitos;
      g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(v, t + 0.012); g.gain.exponentialRampToValueAtTime(v * 0.6, t + dur * 0.4); g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
      o.connect(g).connect(ctx.destination); o.start(t); o.stop(t + dur + 0.02);
    },
    tocar(nome) {
      if (!Som.ctx || !Store.cfg.efeitos) return;
      const b = Arquivo.buf.get(this.url(nome));
      if (b) {
        const ctx = Som.ctx; const s = ctx.createBufferSource(); const g = ctx.createGain();
        s.buffer = b; g.gain.value = (this.ganhos[nome] || 0.6) * Store.cfg.volEfeitos;
        s.connect(g).connect(ctx.destination); s.start(); return;
      }
      if (this.nomes.includes(nome)) Arquivo.carregar(this.url(nome));
      this.sintetizado(nome);
    },
    sintetizado(nome) {
      switch (nome) {
        case 'acerto': [523, 659, 784].forEach((f, i) => this.nota(f, i * 0.07, 0.18, 'triangle', 0.22)); break;
        case 'erro': this.nota(330, 0, 0.16, 'sine', 0.12); this.nota(294, 0.13, 0.2, 'sine', 0.1); break;
        case 'estrela': [1047, 1319, 1568].forEach((f, i) => this.nota(f, i * 0.05, 0.15, 'sine', 0.15)); break;
        case 'moeda': this.nota(988, 0, 0.08, 'square', 0.08); this.nota(1319, 0.07, 0.22, 'square', 0.08); break;
        case 'bau': [392, 523, 659, 784, 1047].forEach((f, i) => this.nota(f, i * 0.06, 0.2, 'triangle', 0.18)); break;
        case 'nivel': [523, 659, 784, 1047, 784, 1047].forEach((f, i) => this.nota(f, i * 0.06, 0.18, 'triangle', 0.2)); break;
        case 'pagina': { const r = Sintese.ruido(Som.ctx, 0.2); const f = Som.ctx.createBiquadFilter(); f.type = 'highpass'; f.frequency.value = 2500; const g = Som.ctx.createGain(); g.gain.setValueAtTime(0.12 * Store.cfg.volEfeitos, Som.ctx.currentTime); g.gain.exponentialRampToValueAtTime(0.001, Som.ctx.currentTime + 0.2); r.connect(f).connect(g).connect(Som.ctx.destination); r.start(); break; }
        case 'palma': { const r = Sintese.ruido(Som.ctx, 0.09); const f = Som.ctx.createBiquadFilter(); f.type = 'bandpass'; f.frequency.value = 1400; const g = Som.ctx.createGain(); g.gain.setValueAtTime(0.5 * Store.cfg.volEfeitos, Som.ctx.currentTime); g.gain.exponentialRampToValueAtTime(0.001, Som.ctx.currentTime + 0.09); r.connect(f).connect(g).connect(Som.ctx.destination); r.start(); break; }
        case 'clique': this.nota(880, 0, 0.05, 'sine', 0.08); break;
        default: break;
      }
    }
  };

  // ---- Música de fundo: uma faixa por mundo + uma do mapa (60 s, em loop com fusão suave de 3 s).
  // Abaixa quando a voz fala (ducking). Se o arquivo não carregar, toca a melodia procedural.
  const Musica = {
    ativo: false, ganho: null, timer: null, faixa: 'mapa', fontes: [], token: 0,
    nivelBase() { return 0.22 * Store.cfg.volMusica; },
    url(f) { return 'sons/musica/' + f + '.mp3'; },
    iniciar() {
      if (this.ativo || !Som.ctx || !Store.cfg.musica || Store.cfg.menosEstimulos) return;
      this.ativo = true; const ctx = Som.ctx;
      this.ganho = ctx.createGain(); this.ganho.gain.value = this.nivelBase() * (Som.falando ? 0.25 : 1); this.ganho.connect(ctx.destination);
      this.tocarFaixa(this.faixa);
    },
    // troca a faixa: 'mapa' ou o número do mundo (1 a 8)
    trocar(f) {
      const nova = typeof f === 'number' ? 'm' + f : f;
      if (!nova || nova === this.faixa) return;
      const antiga = this.faixa; this.faixa = nova;
      if (this.ativo) { this.tocarFaixa(nova); Arquivo.soltar(this.url(antiga)); }
    },
    pararFontes(fade = 1.2) {
      const ctx = Som.ctx; clearTimeout(this.timer); this.timer = null;
      this.fontes.forEach(({ s, g }) => { try { g.gain.cancelScheduledValues(ctx.currentTime); g.gain.setTargetAtTime(0, ctx.currentTime, fade / 4); s.stop(ctx.currentTime + fade); } catch (e) { /* */ } });
      this.fontes = [];
    },
    async tocarFaixa(f) {
      const meu = ++this.token; this.pararFontes();
      const b = await Arquivo.carregar(this.url(f));
      if (meu !== this.token || !this.ativo || !this.ganho) return;
      if (!b) { this.procedural(meu); return; }
      const FUSAO = 3; const ctx = Som.ctx;
      const tocarVez = (t0, entrada) => {
        if (meu !== this.token || !this.ativo || !this.ganho) return;
        const s = ctx.createBufferSource(); const g = ctx.createGain(); s.buffer = b;
        const fim = t0 + b.duration;
        g.gain.setValueAtTime(entrada ? 0 : 1, t0); if (entrada) g.gain.linearRampToValueAtTime(1, t0 + 1.5);
        g.gain.setValueAtTime(1, Math.max(t0 + 1.6, fim - FUSAO)); g.gain.linearRampToValueAtTime(0, fim);
        s.connect(g).connect(this.ganho); s.start(t0); s.stop(fim + 0.05);
        const item = { s, g }; this.fontes.push(item);
        s.onended = () => { this.fontes = this.fontes.filter((x) => x !== item); };
        const prox = fim - FUSAO;
        this.timer = setTimeout(() => tocarVez(prox, true), Math.max(0, (prox - ctx.currentTime - 1) * 1000));
      };
      tocarVez(ctx.currentTime + 0.05, true);
    },
    procedural(meu) {
      const ctx = Som.ctx; const escala = [261.6, 293.7, 329.6, 392, 440, 523.3, 587.3]; let i = 2;
      const tocar = () => {
        if (!this.ativo || meu !== this.token || !this.ganho) return;
        i = Math.max(0, Math.min(escala.length - 1, i + [-2, -1, 1, 2, 0][Math.floor(Math.random() * 5)]));
        const t = ctx.currentTime; const o = ctx.createOscillator(); const g = ctx.createGain(); o.type = 'sine'; o.frequency.value = escala[i];
        g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(0.14, t + 0.3); g.gain.exponentialRampToValueAtTime(0.0002, t + 1.8);
        o.connect(g).connect(this.ganho); o.start(t); o.stop(t + 1.9);
        if (Math.random() < 0.3) { const o2 = ctx.createOscillator(); const g2 = ctx.createGain(); o2.frequency.value = escala[i] / 2; g2.gain.setValueAtTime(0, t); g2.gain.linearRampToValueAtTime(0.08, t + 0.5); g2.gain.exponentialRampToValueAtTime(0.0002, t + 2.6); o2.connect(g2).connect(this.ganho); o2.start(t); o2.stop(t + 2.7); }
        this.timer = setTimeout(tocar, 700 + Math.random() * 500);
      };
      tocar();
    },
    parar() {
      this.ativo = false; this.token++; if (Som.ctx) this.pararFontes(0.4); clearTimeout(this.timer);
      const g = this.ganho; this.ganho = null; if (g) setTimeout(() => { try { g.disconnect(); } catch (e) { /* */ } }, 600);
    },
    abaixar(sim) { if (!this.ganho || !Som.ctx) return; const alvo = this.nivelBase() * (sim ? 0.25 : 1); this.ganho.gain.setTargetAtTime(alvo, Som.ctx.currentTime, 0.15); }
  };

  // ---- Microfone (opcional, desligado por padrão, exige consentimento do adulto)
  const Micro = {
    Rec: window.SpeechRecognition || window.webkitSpeechRecognition || null,
    get suportado() { return !!this.Rec; },
    get ativo() { return this.suportado && Store.cfg.mic && Store.cfg.micConsent; },
    get podeGravar() { return !!(navigator.mediaDevices && window.MediaRecorder) && Store.cfg.mic && Store.cfg.micConsent; },
    ouvir(ms = 7000) {
      return new Promise((resolve) => {
        if (!this.ativo) return resolve(null);
        let r; try { r = new this.Rec(); } catch (e) { return resolve(null); }
        r.lang = 'pt-BR'; r.maxAlternatives = 10; r.interimResults = false; r.continuous = false;
        let alts = []; let feito = false;
        const fim = (v) => { if (feito) return; feito = true; clearTimeout(t); try { r.abort(); } catch (e) { /* */ } resolve(v); };
        r.onresult = (ev) => { for (const res of ev.results) for (const a of res) alts.push(a.transcript); fim(alts); };
        r.onerror = () => fim(alts.length ? alts : []); r.onend = () => fim(alts);
        const t = setTimeout(() => fim(alts), ms);
        try { Musica.abaixar(true); r.start(); } catch (e) { fim(null); }
      });
    },
    norm: (t) => N.semAcento(t || '').replace(/Ç/g, 'C').replace(/Ã/g, 'A').replace(/Õ/g, 'O').replace(/[^A-Z ]/g, ' ').replace(/\s+/g, ' ').trim(),
    lev(a, b) { const m = a.length, n = b.length; const d = Array.from({ length: m + 1 }, (_, i) => [i]); for (let j = 1; j <= n; j++) d[0][j] = j; for (let i = 1; i <= m; i++) for (let j = 1; j <= n; j++) d[i][j] = Math.min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1)); return d[m][n]; },
    /** Comparação tolerante: devolve índices das palavras reconhecidas e se passou */
    comparar(alvo, alts) {
      const palavras = this.norm(alvo).split(' ').filter(Boolean);
      const ouvidas = new Set(); (alts || []).forEach((a) => this.norm(a).split(' ').forEach((w) => ouvidas.add(w)));
      const reconhecidas = [];
      palavras.forEach((p, i) => { for (const o of ouvidas) { if (o === p || (p.length >= 4 && this.lev(o, p) <= 1) || (p.length >= 7 && this.lev(o, p) <= 2)) { reconhecidas.push(i); break; } } });
      return { reconhecidas, ok: palavras.length ? reconhecidas.length / palavras.length >= (palavras.length === 1 ? 1 : 0.6) : false };
    },
    async gravar(ms = 4000) {
      if (!this.podeGravar) return null;
      try {
        const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
        const rec = new MediaRecorder(stream); const partes = [];
        rec.ondataavailable = (e) => partes.push(e.data);
        const pronto = new Promise((r) => { rec.onstop = r; });
        rec.start(); await dormir(ms); rec.stop(); await pronto; stream.getTracks().forEach((t) => t.stop());
        return URL.createObjectURL(new Blob(partes, { type: rec.mimeType || 'audio/webm' }));
      } catch (e) { return null; }
    }
  };

  // ======================================================================
  // 4. MASCOTE "LILI" (SVG original que evolui com o nível)
  // ======================================================================
  function mascote(opc = {}) {
    const p = Store.perfil;
    const nivel = opc.nivel !== undefined ? opc.nivel : (p ? Motor.nivel(p) : 0);
    const equip = (p && p.loja.equip) || {};
    const corItem = equip.cor && D.loja.find((x) => x.id === equip.cor);
    const cor = opc.cor || (corItem ? corItem.valor : '#d99c26');   // dourado, como no ícone do app
    // tons claros e escuros da cor (brilho, contorno e sombra), para o visual "brilhante" do ícone
    const tom = (h, f) => { const n = parseInt(h.slice(1), 16), c = [n >> 16, (n >> 8) & 255, n & 255].map((v) => Math.round(f > 0 ? v + (255 - v) * f : v * (1 + f))); return '#' + c.map((v) => v.toString(16).padStart(2, '0')).join(''); };
    const claro = tom(cor, 0.5), escuro = tom(cor, -0.45);
    const uid = 'lili' + (mascote.n = (mascote.n || 0) + 1);
    const enfeite = D.niveis[nivel].enfeite;
    const ac = opc.acessorio !== undefined ? opc.acessorio : equip.acessorio;
    if (window.Figuras && window.Figuras.ativo) {
      // Lili desenhada (figuras/lili): pose pelo humor, cor da Lojinha por giro de matiz, enfeite do nível e acessório por cima
      const F = window.Figuras;
      const caixa = el('span', { class: `mascote lili-fig ${opc.mini ? 'mini' : ''} ${opc.anim ? 'anim-' + opc.anim : ''}`, role: 'img', 'aria-label': 'Lili, a corujinha' });
      const giro = corItem || opc.cor ? F.giroCor(cor) : 0;
      const pose = F.poseLili(opc);
      const corpo = F.img(F.lili(pose), 'lili-corpo'); if (giro) corpo.style.filter = `hue-rotate(${giro}deg) saturate(1.1)`;
      caixa.append(corpo);
      // enfeite do nível e acessório encaixados nos olhos da pose (figuras.js → encaixar)
      // peças 3D (casca do ovo, cachecol) vêm em duas camadas: a parte de trás atrás da Lili e a da frente na frente
      const por = (nome) => {
        if (F.DUAS_CAMADAS.includes(nome)) {
          const tras = F.encaixar(F.img(F.enfeite(nome + '_tras'), 'lili-enf'), nome, pose); tras.style.zIndex = '-1';
          caixa.append(tras, F.encaixar(F.img(F.enfeite(nome + '_frente'), 'lili-enf'), nome, pose));
        } else caixa.append(F.encaixar(F.img(F.enfeite(nome), 'lili-enf'), nome, pose));
      };
      if (!opc.mini && enfeite) por(enfeite);
      if (ac) por(ac);
      return caixa;
    }
    const feliz = opc.humor === 'feliz';
    const olho = (x) => `<circle cx="${x}" cy="56" r="15.5" fill="#fff7e6" stroke="#ecd6a6" stroke-width="2.5"/><circle cx="${x + 1}" cy="57" r="9.5" fill="url(#${uid}i)"/><circle cx="${x + 1}" cy="57" r="4.6" fill="#3a2210"/><circle cx="${x + 3.5}" cy="53.5" r="2.6" fill="#fff"/><circle cx="${x - 1.5}" cy="60.5" r="1.2" fill="#fff" opacity=".8"/>`;
    const olhos = feliz ? `<circle cx="46" cy="56" r="15.5" fill="#fff7e6" stroke="#ecd6a6" stroke-width="2.5"/><circle cx="74" cy="56" r="15.5" fill="#fff7e6" stroke="#ecd6a6" stroke-width="2.5"/><path d="M38 58 q8 -9 16 0" stroke="#5a3214" stroke-width="4" fill="none" stroke-linecap="round"/><path d="M66 58 q8 -9 16 0" stroke="#5a3214" stroke-width="4" fill="none" stroke-linecap="round"/>`
      : olho(46) + olho(74);
    const enf = {
      casca: '<path d="M26 100 l8 -10 l8 10 l8 -10 l8 10 l8 -10 l8 10 l8 -10 l8 10 l8 -10 v18 h-80 z" fill="#fffdf2" stroke="#d9cfae" stroke-width="2"/>',
      broto: '<path d="M60 26 v-12" stroke="#3c9a3c" stroke-width="4"/><ellipse cx="53" cy="13" rx="8" ry="4" fill="#5cc35c"/><ellipse cx="67" cy="13" rx="8" ry="4" fill="#5cc35c"/>',
      flor: '<g transform="translate(60 18)"><circle r="5" fill="#ffd54a"/><circle cx="0" cy="-8" r="5" fill="#ff7aa8"/><circle cx="8" cy="0" r="5" fill="#ff7aa8"/><circle cx="0" cy="8" r="5" fill="#ff7aa8"/><circle cx="-8" cy="0" r="5" fill="#ff7aa8"/><circle r="4" fill="#ffd54a"/></g>',
      chapeuExplorador: '<ellipse cx="60" cy="30" rx="34" ry="7" fill="#c8a165"/><path d="M40 30 q20 -28 40 0z" fill="#d9b27a"/><rect x="40" y="25" width="40" height="5" fill="#7a5530"/>',
      mochila: '<rect x="88" y="66" width="18" height="26" rx="5" fill="#2f6fde"/><rect x="91" y="72" width="12" height="7" rx="2" fill="#7fb0ff"/>',
      lupa: '<circle cx="98" cy="84" r="9" fill="#cfe9ff" stroke="#555" stroke-width="3"/><path d="M104 91 l8 9" stroke="#7a5530" stroke-width="5" stroke-linecap="round"/>',
      capelo: '<path d="M30 26 l30 -12 l30 12 l-30 12z" fill="#222"/><rect x="48" y="28" width="24" height="8" fill="#222"/><path d="M88 27 v14" stroke="#ffd54a" stroke-width="3"/>',
      capa: '<path d="M24 60 q-6 40 14 52 h44 q20 -12 14 -52 z" fill="#e2574c" opacity=".9"/><text x="54" y="104" font-size="14">⭐</text>'
    };
    const aces = {
      laco: '<path d="M44 30 l14 8 l-14 8z M76 30 l-14 8 l14 8z" fill="#ff5c8a"/><circle cx="60" cy="38" r="4" fill="#ff5c8a"/>',
      oculos: '<circle cx="46" cy="56" r="14" fill="none" stroke="#333" stroke-width="3"/><circle cx="74" cy="56" r="14" fill="none" stroke="#333" stroke-width="3"/><path d="M60 56 h0" stroke="#333" stroke-width="3"/>',
      cachecol: '<path d="M32 78 q28 12 56 0 v8 q-28 12 -56 0z" fill="#3fb37f"/><rect x="70" y="84" width="9" height="18" fill="#3fb37f"/>',
      chapeu: '<rect x="44" y="6" width="32" height="24" fill="#333"/><rect x="34" y="28" width="52" height="6" rx="3" fill="#333"/><rect x="44" y="22" width="32" height="4" fill="#e2574c"/>',
      coroa: '<path d="M38 32 l6 -18 l9 12 l7 -16 l7 16 l9 -12 l6 18z" fill="#ffd54a" stroke="#c9a400" stroke-width="2"/>'
    };
    const svg = `<svg viewBox="0 0 120 120" class="mascote ${opc.mini ? 'mini' : ''} ${opc.anim ? 'anim-' + opc.anim : ''}" role="img" aria-label="Lili, a corujinha">
      ${enfeite === 'capa' ? enf.capa : ''}
      <defs>
        <radialGradient id="${uid}c" cx=".38" cy=".3" r=".75"><stop offset="0" stop-color="${claro}"/><stop offset=".55" stop-color="${cor}"/><stop offset="1" stop-color="${escuro}"/></radialGradient>
        <radialGradient id="${uid}i" cx=".4" cy=".35" r=".7"><stop offset="0" stop-color="#d9893a"/><stop offset="1" stop-color="#7a4216"/></radialGradient>
        <radialGradient id="${uid}g"><stop offset=".6" stop-color="#ffe680" stop-opacity=".55"/><stop offset="1" stop-color="#ffe680" stop-opacity="0"/></radialGradient>
      </defs>
      <ellipse cx="60" cy="70" rx="56" ry="52" fill="url(#${uid}g)"/>
      <path d="M27 46 L30 10 L54 32 Z" fill="url(#${uid}c)" stroke="${escuro}" stroke-width="1.5" stroke-linejoin="round"/><path d="M93 46 L90 10 L66 32 Z" fill="url(#${uid}c)" stroke="${escuro}" stroke-width="1.5" stroke-linejoin="round"/>
      <path d="M32 40 L32.5 18 L46 31 Z M88 40 L87.5 18 L74 31 Z" fill="${claro}" opacity=".45"/>
      <ellipse cx="60" cy="71" rx="39" ry="41" fill="url(#${uid}c)" stroke="${escuro}" stroke-width="1.5"/>
      <ellipse cx="60" cy="56" rx="33" ry="21" fill="${escuro}" opacity=".28"/>
      <ellipse cx="60" cy="88" rx="25" ry="22" fill="#fff4dc" stroke="#ead6ac" stroke-width="1.5"/>
      <path d="M44 82 q4 5 8 0 q4 5 8 0 q4 5 8 0 q4 5 8 0 M48 91 q4 5 8 0 q4 5 8 0 q4 5 8 0 M52 100 q4 5 8 0 q4 5 8 0" stroke="#e3caa0" stroke-width="1.8" fill="none" stroke-linecap="round"/>
      <path d="M26 64 q-12 6 -12 22 q10 4 20 -4 q4 -10 -8 -18z" fill="url(#${uid}c)" stroke="${escuro}" stroke-width="1.5"/><path d="M94 64 q12 6 12 22 q-10 4 -20 -4 q-4 -10 8 -18z" fill="url(#${uid}c)" stroke="${escuro}" stroke-width="1.5"/>
      <path d="M18 80 q6 2 12 -2 M102 80 q-6 2 -12 -2" stroke="${escuro}" stroke-width="1.5" fill="none" opacity=".6"/>
      <ellipse cx="46" cy="40" rx="10" ry="5" fill="#fff" opacity=".28" transform="rotate(-20 46 40)"/>
      ${olhos}<path d="M60 64 L66 70 L60 79 L54 70 Z" fill="#f2b233" stroke="#b97a12" stroke-width="1.2" stroke-linejoin="round"/><path d="M60 64 L66 70 L60 72 Z" fill="#ffd77a"/>
      <path d="M46 111 l4 -6 l4 6 M66 111 l4 -6 l4 6" stroke="#e39a1c" stroke-width="3" fill="none" stroke-linecap="round"/>
      ${enfeite !== 'capa' && enf[enfeite] ? enf[enfeite] : ''}${ac && aces[ac] ? aces[ac] : ''}</svg>`;
    const w = el('span', { html: svg }); return w.firstElementChild;
  }
  function animarMascote(anim) { const m = document.querySelector('.barra-jogo .mascote, .mascote'); if (!m || reduzMovimento()) return; m.classList.remove('anim-pula', 'anim-danca', 'anim-pensa'); void m.offsetWidth; m.classList.add('anim-' + anim); }

  // ---- Confete (implementação própria, leve)
  const Confete = {
    lancar(qtd = 80) {
      if (reduzMovimento()) return;
      const cv = $('#confete'); const ctx = cv.getContext('2d'); cv.width = innerWidth; cv.height = innerHeight;
      const cores = ['#ff5c8a', '#ffd54a', '#2f6fde', '#3fb37f', '#ff9f43', '#9f7aea'];
      const ps = Array.from({ length: qtd }, () => ({ x: innerWidth / 2 + (Math.random() - 0.5) * 200, y: innerHeight * 0.4, vx: (Math.random() - 0.5) * 12, vy: -Math.random() * 12 - 4, r: Math.random() * 6 + 4, c: cores[Math.floor(Math.random() * cores.length)], a: Math.random() * 6 }));
      let t = 0; const passo = () => {
        ctx.clearRect(0, 0, cv.width, cv.height); t++;
        ps.forEach((p) => { p.vy += 0.35; p.x += p.vx; p.y += p.vy; p.a += 0.2; ctx.save(); ctx.translate(p.x, p.y); ctx.rotate(p.a); ctx.fillStyle = p.c; ctx.fillRect(-p.r, -p.r / 2, p.r * 2, p.r); ctx.restore(); });
        if (t < 110) requestAnimationFrame(passo); else ctx.clearRect(0, 0, cv.width, cv.height);
      };
      passo();
    }
  };

  // Estado global da sessão
  const estado = { mundoAtual: 1, sessaoInicio: Date.now(), sessaoSeg: 0, pausaSugerida: false, limiteAvisado: false, emJogo: false };

  // ======================================================================
  // 5. CONTINUA NAS PARTES SEGUINTES (cenas e minijogos)
  // ======================================================================
  // o motor (sem DOM) pergunta ao banco de áudio se a palavra silabada existe
  Motor.temSilabado = (p) => !!Som.itemBanco({ k: 'silabado', t: p });
  window.LB = { Store, Som, Efeito, Musica, Micro, Motor, D, N, el, tela, fmt, fig, toast, modal, mascote, animarMascote, Confete, estado, aplicarModos, dormir, DEBUG, $, mostrarAmbas, reduzMovimento, Sintese };
})();
