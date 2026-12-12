# Contexto do projeto (para retomar o trabalho)

Atualizado em 12/12/2026.

- **O que é:** jogo de alfabetização em português pelo método fônico, para crianças de 5 a 7 anos. Sem anúncios nem rastreadores. Mundos 1 e 2 grátis; versão completa pela Google Play ou pela licença da escola. Funciona no navegador, offline (PWA) e como app Android e iOS (Capacitor). O manual completo está no `LEIAME.md`; a estratégia de monetização, no `ESTRATEGIA.md` do projeto.
- **Abertura (1.4.8):** `vinheta.js` mostra a vinheta da Bentevi Apps (a mesma dos outros apps): o bem-te-vi chega voando, pousa e canta; inteira na 1ª abertura do dia, 1,5 s nas outras, um toque pula. Fica fora com `?intro=0` e em testes automáticos; para ver no teste, `?vinheta=1`. Arte e prompts no repositório `feira-viva`, `docs/arte/vinheta/`.
- **Sons das letras (1.4.9):** `ferramentas/sons_sinteticos.py` gera `audio/fonema_<letra>.mp3` com origem `sintetico`, escolhidos por escuta: S F X = ruído filtrado; M N L V = gravação humana do Wikimedia (CC BY-SA 3.0, crédito em `manifest.atribuicoes`, aparece na Área dos Pais) convertida para voz feminina com o vocoder WORLD; Z J = consoante da Francisca congelada com WORLD e vibração recolocada; P B T D C G = família de sílabas (PA-PE-PI-PO-PU, CA-CE-CI-CO-CU, GA-GE-GI-GO-GU). Fontes em `ferramentas/fontes_sons/`. `gerar_audios.py` (inclusive `--regerar` e banco de versão antiga) não sobrescreve itens `sintetico`; depois de um `--refazer`, rode de novo `python ferramentas/sons_sinteticos.py` (precisa de `pip install pyworld soundfile pyloudnorm`).
- **Sem OpenMoji (1.4.10):** `fig()` em `game.js` usa só figura própria → emoji do aparelho; pasta `imagens/`, CDN e Twemoji removidos. Figuras das histórias/frases em `figuras/cenas/` (`CENAS` e `APELIDO` em `figuras.js`); `fig(e, cls, true)` nas cenas. Campo `om` → `cod`; `codigoOpenMoji` → `codigoEmoji`. `testar.js` reprova palavra sem figura e avisa os emojis de cena que faltam (0: as 37 figuras de cena foram aplicadas em 27/11/2026; o fundo da cena da história também usa `fig()`). Prompts das figuras de cena em `docs/PROMPTS_CENAS.md`.
- **Divulgação (dez/2026):** campanha de famílias testadoras no Instagram de 07/12/2026 a 03/01/2027 em `marca/instagram/dez-2026/` (calendário, legendas, Reels e peças); prompts dos visuais da Play em `loja/prompts-visuais-play.md`. O calendário completo dos dois apps e o modelo que gera as peças ficam no feira-viva, em `docs/marketing/instagram/dez-2026/`.
- **v1.5.0 (correções de jogo e som, 12/12/2026):**
  - Troca-Troca: pares gerados no motor (`paresTrocar`, 466 trocas de uma sílaba simples) + `D.trocar`; a palavra de partida nunca é opção (idem Troca-Letra). Some-Some sem NOVO (não existe no banco: aparecia 🪄 sem nome); entraram CEBOLA, CAMARÃO, BOCA, PILHA.
  - Sem pergunta repetida: `novoUnico`/`assinatura`/`semVizinhosIguais` em `motor.js` (lição, regra, guardião, fases comuns e revisão); o item errado não volta colado nele mesmo (`cenas.js`). Ainda repetem, não seguidas, as fases com pouco material (Caça às Vogais, Gêmeos P/B e T/D).
  - Memória: as cartas ficam abertas 3–9 s (barra de tempo) e depois viram; figuras maiores.
  - Histórias: a figura da resposta (rima ou lacuna) fica escondida (“?”) até a criança responder.
  - Sílaba tocada dentro de uma palavra soa como naquela palavra (`S.sp` em chips, frases, Bate-Palmas, Trem, Fatiador, Ditado).
  - Jogo novo **Robô dos Sons** (`G.sons`, fases 3.13 juntar e 3.14 contar): `w.fon` calculado em `construir_dados.js` (só vogais e consoantes contínuas; 37 palavras), toca os `fonema_*` do banco. `faseLiberada` não tranca quem já jogou fases depois das novas.
  - Áudio: sílaba isolada com E/O fechados (TO = tô) em `nucleo.js` e `gerar_audios.py`; `silabado.ipa_azure` troca os símbolos que o Azure pt-BR ignora (ɐ → a, ʁ → x); sílabas de início fraco (R fraco, LH, NH) faladas com a vogal anterior da palavra e recortadas (`cortar_portador`), o que corrige ORELHA = “o, e, ia”. **Pendente:** rodar o fluxo Banco de Áudio (azure) com os tipos `silaba,silabado,frase` e escutar.
- **Versão atual:** 1.5.0.
  - **v1.4.0** integrada ao `main` em 20/11/2026 (PR #11). **v1.4.1** no PR #12 (ramo `silabas-e-vozes`), aguardando integração; compilações Android e iOS aprovadas.
  - **v1.4.1 (som):** palavra silabada (`ferramentas/silabado.py`, `ferramentas/pronuncia_palavras.json`, tipo de áudio `silabado` + recortes `silpal_<palavra>_<n>`; `S.sp`/`S.sb` no motor); Junta-Junta toca a palavra silabada; consoantes contínuas recortadas de fala natural (`ferramentas/consoantes.py`); frases das histórias faladas inteiras no Azure com tempos estimados. Revisão das pronúncias em `docs/pronuncia_silabada.md`.
  - **v1.4.0 (monetização):**
    - versão completa: `premium.js` + plugin `CobrancaPlugin.java` (Play Billing 8); produtos `completo_vitalicio` e `completo_anual`; ajustes em `config.js`; guia em `ANDROID.md` §8;
    - medidor de fluência (`fluencia.js`, Área dos Pais → 📈);
    - nuvem opcional no Supabase (`nuvem.js`, `supabase/esquema.sql`, `supabase/consultas.sql`): código de turma, licença da escola, estatísticas anônimas com consentimento; painel `professor.html`; guia em `docs/NUVEM.md`;
    - fluxos do GitHub: **Banco de Áudio (voz licenciada)**, **App iOS** (guia em `IOS.md`) e trava de licença das vozes no **App Android**;
    - teste `python ferramentas/teste_monetizacao.py`.
  - **v1.3.0:** onze melhorias vindas de uma avaliação como usuário novo:
    - etiqueta da tarefa na tela;
    - nomes nos ícones do mapa;
    - convite ao teste para pular fases;
    - adiantar a fala (⏩);
    - revisão no fim da fase;
    - bolinhas de progresso;
    - ajuda (🛟);
    - Área técnica separada;
    - Sobre revisado;
    - resumo do progresso para os pais;
    - portão dos pais com perguntas sorteadas.
  - **v1.3.1:** ícone novo (a Lili dourada com letras).
  - **v1.3.2:** ícone sem cortes (coruja inteira com a moldura) e a Lili das telas redesenhada para lembrar o ícone: dourada e brilhante, orelhas pontudas, olhos grandes com íris castanha, bico em losango, barriga creme com penas em escamas e asas laterais. As cores da Lojinha continuam valendo (os tons claros e escuros saem da cor escolhida).
  - O relatório da avaliação está em `docs/avaliacao-ler-brincando.docx`.
- **Testes:** `node ferramentas/testar.js` (validadores V1–V12), `node ferramentas/testes_funcionais.js` (inclui F1 fluência e P1 paywall) e `python ferramentas/teste_monetizacao.py` (navegador). Rode depois de qualquer mudança de conteúdo ou código.
- **Dados:** edite `ferramentas/fonte_palavras.js` ou `ferramentas/fonte_dados.js` e rode `node ferramentas/construir_dados.js`. Ao publicar, aumente `versao` em `fonte_dados.js` e `VERSAO` em `sw.js`.
- **Ícone:** a arte está em `icones/arte-icone.png`. Para gerar todos os tamanhos:

  ```bash
  python ferramentas/gerar_icones_arte.py icones/arte-icone.png android/app/src/main/res --cor '#7FD6F5' --web icones/icone-192.png icones/icone-512.png --loja loja/icone-512.png
  ```

  A arte traz a própria moldura sobre um fundo escuro; o script apaga esse fundo e encaixa a coruja inteira em cada formato, sem cortes (no ícone adaptativo, dentro do círculo seguro de 66 dp).
  O antigo `gerar_icones_android.js` agora só gera a imagem de destaque da loja.
- **APK:** aba **Actions → App Android → Run workflow** (não roda sozinho a cada push). O guia da Play Store está no `ANDROID.md`.
- **Pendências:**
  - Criar o projeto Supabase e preencher `config.js` (sem isso, turma e estatísticas ficam desligadas).
  - Pedir a um(a) alfabetizador(a) para revisar `docs/pronuncia_silabada.md` e escutar as letras F, V, M, N, L, S, Z, J, X.
  - Criar o perfil de pagamentos e os produtos na Play Console (`ANDROID.md` §8) e testar a compra com conta de teste de licença.
  - iOS: conta Apple Developer e Secrets para o TestFlight; cobrança no iOS ainda não existe (StoreKit), por isso `paywall.ios` é `false`.
  - As etiquetas de instrução e a tela "Conheça o mapa" são só visuais: para a Lili falar esses textos, inclua-os no Banco de Áudio e rode `gerar_audios`.
  - Nada foi testado com crianças nem em celular real nesta rodada.
