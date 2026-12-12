/* ==========================================================================
   Ler Brincando — config.js  (ajustes de negócio: edite aqui, sem mexer no código)
   ========================================================================== */
window.LB_CONFIG = {
  // ---- Nuvem (Supabase) — painel do professor, código de turma e estatísticas anônimas.
  // Deixe em branco para o jogo funcionar 100% offline, sem nada disso. Guia: docs/NUVEM.md
  // A chave "anon" é pública por natureza: o que protege os dados são as regras do banco (supabase/esquema.sql).
  supabaseUrl: '',
  supabaseAnon: '',

  // ---- Versão completa (paywall)
  // Mundos grátis: 1 e 2 (consciência fonológica e vogais). Do 3 ao 8, precisa da versão completa
  // (compra na Google Play ou licença da escola pelo código de turma).
  mundosGratis: 2,
  // Onde a versão completa é cobrada. iOS fica livre até existir a compra pela App Store (StoreKit).
  paywall: { android: true, web: true, ios: false },
  // Produtos cadastrados na Play Console (Monetizar → Produtos). Os IDs precisam ser exatamente estes.
  produtos: [
    { id: 'completo_vitalicio', tipo: 'inapp', nome: 'Compra única', detalhe: 'Pague uma vez e use para sempre, até 4 crianças.' }
    // Assinatura anual: reservada para escolas e professores (uso por vários anos). Fica desligada até existirem
    // parcerias com escolas. Para religar, volte esta linha e ative o plano "anual" de completo_anual na Play Console.
    // { id: 'completo_anual', tipo: 'subs', nome: 'Assinatura anual', detalhe: 'Com 7 dias grátis para experimentar. Cancele quando quiser na Google Play.' }
  ],
  // Preço mostrado quando a loja não responde (na Play, o preço oficial vem da própria loja)
  precoReferencia: { completo_vitalicio: 'R$ 39,90' },
  // Página do app na Google Play (para quem joga no navegador)
  linkPlay: 'https://play.google.com/store/apps/details?id=com.lerbrincando.app',
  // Contato para escolas e redes (aparece na tela da versão completa)
  contatoEscolas: '',

  // ---- Código de acesso (revisão da Google Play e testes): digitado na tela "Versão completa", libera os mundos pagos
  // neste aparelho sem compra. Só o resumo SHA-256 de "lerbrincando:" + código fica aqui, então ler este arquivo não
  // revela o código. Para trocar: python ferramentas/codigo_acesso.py NOVO-CODIGO. Deixe '' para desligar.
  codigoAcessoHash: '283a6d9421b138d395d71c1aaa5815719897a8f479f8eb58bc9793817bb3a4ee',
  // Chave de teste em texto (só para testes locais; o fluxo do App Android a esvazia no build da Play). Deixe ''.
  chaveTeste: ''
};
