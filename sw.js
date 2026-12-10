/* Ler Brincando — Service Worker: funciona offline após o primeiro acesso (PWA) */
const VERSAO = 'lb-v1.4.13';
const NUCLEO = ['./', 'index.html', 'styles.css', 'vinheta.js', 'nucleo.js', 'data.js', 'motor.js', 'validadores.js', 'game.js', 'minijogos.js', 'cenas.js', 'visual.js', 'figuras.js',
  'config.js', 'nuvem.js', 'premium.js', 'fluencia.js',
  'manifest.webmanifest', 'icones/icone.svg', 'icones/icone-192.png', 'icones/icone-512.png',
  'fontes/fontes.css', 'fontes/andika-latin-400-normal.woff2', 'fontes/andika-latin-700-normal.woff2',
  'fontes/baloo-2-latin-500-normal.woff2', 'fontes/baloo-2-latin-700-normal.woff2', 'fontes/baloo-2-latin-800-normal.woff2'];
self.addEventListener('install', (e) => {
  e.waitUntil((async () => {
    const c = await caches.open(VERSAO);
    await c.addAll(NUCLEO);
    // Efeitos e músicas (sons/): os efeitos entram já; as músicas, uma a uma, sem travar a instalação
    const EFEITOS = ['acerto', 'erro', 'estrela', 'moeda', 'bau', 'nivel', 'pagina', 'palma', 'clique'].map((n) => 'sons/efeitos/' + n + '.mp3');
    await Promise.all(EFEITOS.map((u) => c.add(u).catch(() => {})));
    ['mapa', 'm1', 'm2', 'm3', 'm4', 'm5', 'm6', 'm7', 'm8'].forEach((n) => c.add('sons/musica/' + n + '.mp3').catch(() => {}));
    // Figuras próprias: a lista fica em figuras/lista.json
    try {
      const rf = await fetch('figuras/lista.json', { cache: 'no-cache' });
      if (rf.ok) { const lf = await rf.json(); await Promise.all(lf.map((f) => c.add('figuras/' + f).catch(() => {}))); }
    } catch (err) { /* sem a lista: as figuras entram no cache conforme aparecem */ }
    // Banco de Áudio: se existir, guarda o manifest e todos os arquivos
    try {
      const r = await fetch('audio/manifest.json', { cache: 'no-cache' });
      if (r.ok) {
        const m = await r.clone().json(); await c.put('audio/manifest.json', r); await c.add('audio/manifest.js').catch(() => {});
        const arqs = Object.values(m.itens || {}).map((x) => 'audio/' + x.arquivo);
        for (let i = 0; i < arqs.length; i += 40) await Promise.all(arqs.slice(i, i + 40).map((u) => c.add(u).catch(() => {})));
      }
    } catch (err) { /* sem banco: o jogo usa a voz do navegador */ }
    self.skipWaiting();
  })());
});
self.addEventListener('activate', (e) => {
  e.waitUntil((async () => { for (const k of await caches.keys()) if (k !== VERSAO) await caches.delete(k); await self.clients.claim(); })());
});
// Cache primeiro para o app e o áudio; "stale-while-revalidate" para o resto
self.addEventListener('fetch', (e) => {
  const req = e.request; if (req.method !== 'GET') return;
  e.respondWith((async () => {
    const c = await caches.open(VERSAO);
    const em = await c.match(req, { ignoreSearch: req.mode === 'navigate' });
    const rede = fetch(req).then((r) => { if (r && (r.ok || r.type === 'opaque')) c.put(req, r.clone()).catch(() => {}); return r; }).catch(() => null);
    if (em) { if (!req.url.includes('/audio/') && !req.url.includes('/sons/')) e.waitUntil(rede); return em; }
    const r = await rede; if (r) return r;
    if (req.mode === 'navigate') return c.match('index.html');
    return new Response('', { status: 504 });
  })());
});
