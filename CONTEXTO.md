# Contexto do projeto (para retomar o trabalho)

Atualizado em 13/12/2026.

- **O que é:** jogo de alfabetização em português pelo método fônico, para crianças de 5 a 7 anos. Sem anúncios nem rastreadores. Mundos 1 e 2 grátis; versão completa pela Google Play ou pela licença da escola. Funciona no navegador, offline (PWA) e como app Android e iOS (Capacitor). O manual completo está no `LEIAME.md`; a estratégia de monetização, no `ESTRATEGIA.md` do projeto.
- **Abertura (1.4.8):** `vinheta.js` mostra a vinheta da Bentevi Apps (a mesma dos outros apps): o bem-te-vi chega voando, pousa e canta; inteira na 1ª abertura do dia, 1,5 s nas outras, um toque pula. Fica fora com `?intro=0` e em testes automáticos; para ver no teste, `?vinheta=1`. Arte e prompts no repositório `feira-viva`, `docs/arte/vinheta/`.
- **Sons das letras (1.4.9, revisados na 1.4.12):** `ferramentas/sons_sinteticos.py` gera `audio/fonema_<letra>.mp3` com origem `sintetico`, escolhidos por escuta: S F X M N L V Z J = ElevenLabs (voz Graziella no eleven_v3, texto "[softly] Ssss…", X = "Shhh…"; J = take do responsável no eleven_v4, voz lWq4KDY8znfkV0DrK8Vb; take original em `ferramentas/fontes_sons/<letra>_elevenlabs.mp3`, janela de recorte em `ELEVEN`; escolha do responsável em 05/12/2026; o vocoder WORLD não é mais usado); P B T D C G = família de sílabas (PA-PE-PI-PO-PU, CA-CE-CI-CO-CU, GA-GE-GI-GO-GU). O Wikimedia não é mais usado (sem atribuições). `gerar_audios.py` (inclusive `--regerar` e banco de versão antiga) não sobrescreve itens `sintetico`; depois de um `--refazer`, rode de novo `python ferramentas/sons_sinteticos.py` (precisa de `pip install soundfile pyloudnorm`).
- **Efeitos e músicas (1.4.13):** arquivos em `sons/efeitos/<nome>.mp3` (acerto, erro, estrela, moeda, bau, nivel, pagina, palma, clique; ElevenLabs `eleven_text_to_sound_v3`, 4 opções cada, escolhidas por escuta; silêncio cortado, pico −3 dB, mono 96 kbps) e `sons/musica/<mapa|m1..m8>.mp3` (ElevenLabs `eleven_music_v2_5`, 60 s instrumentais, −20 LUFS, 96 kbps). `Arquivo` em `game.js` decodifica e guarda; `Efeito.tocar` usa o arquivo e cai no som sintetizado se não carregar (`ganhos` por efeito); `Musica.trocar('mapa'|mundo)` é chamado em `mapa()` e `jogarFase` e faz loop com fusão de 3 s; ducking e `menosEstimulos` mantidos; sem arquivo, toca a melodia procedural. `sw.js` guarda `sons/` offline; `preparar_app.js` copia `sons/` para o app. Originais (45 MP3) e página de escolha em `sons_efeitos_musicas/` nos arquivos do projeto.
- **Sem OpenMoji (1.4.10):** `fig()` em `game.js` usa só figura própria → emoji do aparelho; pasta `imagens/`, CDN e Twemoji removidos. Figuras das histórias/frases em `figuras/cenas/` (`CENAS` e `APELIDO` em `figuras.js`); `fig(e, cls, true)` nas cenas. Campo `om` → `cod`; `codigoOpenMoji` → `codigoEmoji`. `testar.js` reprova palavra sem figura e avisa os emojis de cena que faltam (0: as 37 figuras de cena foram aplicadas em 27/11/2026; o fundo da cena da história também usa `fig()`). Prompts das figuras de cena em `docs/PROMPTS_CENAS.md`.
- **Divulgação (dez/2026):** campanha de famílias testadoras no Instagram de 07/12/2026 a 03/01/2027 em `marca/instagram/dez-2026/` (calendário, legendas, Reels e peças); prompts dos visuais da Play em `loja/prompts-visuais-play.md`. O calendário completo dos dois apps e o modelo que gera as peças ficam no feira-viva, em `docs/marketing/instagram/dez-2026/`.
- **v1.5.0 (correções de jogo e som, 12/12/2026):**
  - Troca-Troca: pares gerados no motor (`paresTrocar`, 466 trocas de uma sílaba simples) + `D.trocar`; a palavra de partida nunca é opção (idem Troca-Letra). Some-Some sem NOVO (não existe no banco: aparecia 🪄 sem nome); entraram CEBOLA, CAMARÃO, BOCA, PILHA.
  - Sem pergunta repetida: `novoUnico`/`assinatura`/`semVizinhosIguais` em `motor.js` (lição, regra, guardião, fases comuns e revisão); o item errado não volta colado nele mesmo (`cenas.js`). Ainda repetem, não seguidas, as fases com pouco material (Caça às Vogais, Gêmeos P/B e T/D).
  - Memória: as cartas ficam abertas 3–9 s (barra de tempo) e depois viram; figuras maiores.
  - Histórias: a figura da resposta (rima ou lacuna) fica escondida (“?”) até a criança responder.
  - Sílaba tocada dentro de uma palavra soa como naquela palavra (`S.sp` em chips, frases, Bate-Palmas, Trem, Fatiador, Ditado).
  - Jogo novo **Robô dos Sons** (`G.sons`, fases 3.13 juntar e 3.14 contar): `w.fon` calculado em `construir_dados.js` (só vogais e consoantes contínuas; 37 palavras), toca os `fonema_*` do banco. `faseLiberada` não tranca quem já jogou fases depois das novas.
  - Áudio: sílaba isolada com E/O fechados (TO = tô) em `nucleo.js` e `gerar_audios.py`; `silabado.ipa_azure` troca os símbolos que o Azure pt-BR ignora (ɐ → a, ʁ → x); sílabas de início fraco (R fraco, LH, NH) faladas com a vogal anterior da palavra e recortadas (`cortar_portador`), o que corrige ORELHA = “o, e, ia”. Banco regerado no Azure em 12/12/2026 (fluxo nº 7). Em 46 sílabas o recorte com a vogal de apoio não achou o vale e ficou a sílaba da fala pausada (lista em `audio/revisar.txt`). Corrigido em 12/12 (fluxo nº 8: as 47 palavras recortadas, revisar.txt vazio): o gerador pede essas falas pelo Speech SDK do Azure, que informa onde começa cada fonema (`cortar_por_visemas`; a energia fica de reserva), e aceita `--chaves revisar` (entrada "chaves" no fluxo) para refazer só os sons de `audio/revisar.txt`.
- **v1.5.1 (main, PR #32):** revisão de conteúdo de dezembro (E/O isolados fechados ê/ô, figuras parecidas nunca juntas nas opções, elogios e medalhas neutros, figuras novas de FILA, LIMÃO, BANDEIRA, CALÇA).
- **v1.5.2 (sons, 12/12/2026, pedido do responsável depois de testes):**
  - P B T D C G: `fonema_*` é só a consoante (`sons_sinteticos.py`, método `oclusiva`: recorte de PÊ/BÊ/TÊ/DÊ/QUÊ/GUÊ da explosão até 45 ms de vogal com fade; ~200 ms); a família PA-PE-PI-PO-PU saiu. Sem ffmpeg, o script lê e grava MP3 pelo soundfile.
  - Eu mostro: `dicasFonema` sem letra esticada ("aaa", "êee", "mmm"); `{X}` na dica toca o `fonema_X` do banco (`N.pedacosDica`/`pedacos_dica`, `N.dicaTela` na tela). O Azure lia "êee" como "ê-i-i" (F1 ≈ 250 Hz medido). "Esta é a letra"/"O som dela é" viraram falas do banco (`estaLetra`, `somDela`, `somDelaTil`).
  - Fala lenta: o arquivo do banco não toca mais a 0,85× (ficava grave e robótico); devagar = versão `_lento` ou pausa maior.
  - Silabado: E/O átonos finais fechados (GA-TO = ga-tô, LEI-TE = lei-tê, sem "tchi"); Robô dos Sons idem (MOLE = M-Ó-L-Ê). A palavra inteira continua natural.
  - Banco: 30 falas novas + 178 silabados (e seus `silpal_*`) gerados no Azure pelo fluxo Banco de Áudio (tipos `silabado,frase`, chaves `revisar`) em 13/12/2026 00:15 UTC (commit `6a247152`); os 208 sons conferidos em `audio/`, `audio/revisar.txt` vazio. Falta ouvi-los (Área dos Pais → Banco de Áudio).
  - Integrada ao `main` em 12/12/2026 (merge `3640d505`, tag `v1.5.2`), junto com a v1.5.1 (PR #32, feita em outra sessão do Claude).
- **AAB final (1.5.2):** `ler-brincando-play-50.aab` (versionCode 50), no artefato `ler-brincando-android-50` da execução nº 50 do fluxo App Android (tag `v1.5.2`, 13/12/2026, sucesso, testes V1–V12 e funcionais aprovados; artefato expira em 12/01/2027): https://github.com/jecal17-cmd/LerBrincando/actions/runs/49046189381. Contém v1.5.0, v1.5.1, v1.5.2 e os áudios do Azure. Ramos antigos fora dele e dispensáveis: `so-compra-unica-v1.4.11` (já aplicado no `config.js`), `audio-licenciado-4`, `audio-licenciado-5`, `voz-thalita`, `fonemas-francisca`, `corrige-fluxo-android`. Próximo passo: ouvir os sons novos no APK de teste do mesmo artefato e enviar o AAB à Play.
- **v1.5.3 (13/12/2026, ramo `sons-naturais-1.5.3`, pedido do responsável depois de instalar o AAB 50: "o E soa como I" e "letras esticadas e robóticas"):** correção só no código, sem gravar nada.
  - Vogais: `VOGAL_NATURAL` em `game.js` (`Som.itemBanco`) toca a fala natural do banco no lugar do `fonema_*` isolado do Azure (IPA, esticado; o `fonema_e` tem F2 ≈ 2650 Hz e soava "i"): A/E/É/I/Ó/U = `nome_*`, O/Ô = `palavra_o2`. O E passou a soar "é" (como o nome da letra), o que contraria o E fechado da v1.5.1. Ê e Ã continuam no `fonema_*`, porque não há fala natural deles no banco.
  - Dica do E: "Sorria um pouquinho e fale: {É}, como em CAFÉ." (saiu o {Ê}).
  - Consoantes contínuas (M N L F V S Z X J): `CONTINUA_MAX_MS = 600`; `tocarArquivo(src, meu, taxa, maxMs)` corta com fade de 120 ms (Web Audio e `<audio>`). `ALONGADO` da voz do navegador encurtado.
  - APK de teste instalável ao lado do oficial: `debug` com `applicationIdSuffix ".teste"` (pacote `com.lerbrincando.app.teste`, chave de depuração) e nome "Ler Brincando TESTE" (`android/app/src/debug/res/values/strings.xml`). A compra pela Play não funciona nele (use o código de acesso).
- **Versão atual:** 1.5.3 (em teste; a Play está com a 1.5.2).
- **Versão anterior:** 1.4.13 (efeitos sonoros e músicas por mundo do ElevenLabs; 1.4.12: sons de S F X M N L V Z J regravados no ElevenLabs; 1.4.11: ícone novo sem moldura, imagem de destaque e capturas novas, código de acesso para a revisão da Play, barra da fase numa linha só em celulares de 360 px, cartão da escola escondido sem a nuvem).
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
  python ferramentas/gerar_icones_arte.py icones/arte-icone.png android/app/src/main/res --sem-moldura --cor '#7FD6F5' --web icones/icone-192.png icones/icone-512.png --loja loja/icone-512.png
  ```

  Desde a v1.4.11 a arte é **sem moldura** (céu até as bordas, coruja no miolo; prompt em `docs/arte/prompt-icone.md`): no ícone adaptativo ela é o fundo inteiro e o celular aplica a máscara; nos outros formatos entra só o miolo (70%). A imagem de destaque da loja sai de `python ferramentas/gerar_destaque_loja.py .` e as capturas de `node ferramentas/capturas_loja.js` (precisa de `npm i --no-save playwright`).
- **Código de acesso (revisão da Play e testes):** na tela "Versão completa", o campo "Tenho um código de acesso" libera os Mundos 3 a 8 no aparelho. O `config.js` guarda só o resumo SHA-256 (`codigoAcessoHash`); o código fica com o dono do projeto. Para trocar: `python ferramentas/codigo_acesso.py NOVO-CODIGO`.
- **APK:** aba **Actions → App Android → Run workflow** (não roda sozinho a cada push). O guia da Play Store está no `ANDROID.md`.
- **Pendências:**
  - Criar o projeto Supabase e preencher `config.js` (sem isso, turma e estatísticas ficam desligadas).
  - Pedir a um(a) alfabetizador(a) para revisar `docs/pronuncia_silabada.md` e escutar as letras F, V, M, N, L, S, Z, J, X.
  - Criar o perfil de pagamentos e os produtos na Play Console (`ANDROID.md` §8) e testar a compra com conta de teste de licença.
  - iOS: conta Apple Developer e Secrets para o TestFlight; cobrança no iOS ainda não existe (StoreKit), por isso `paywall.ios` é `false`.
  - As etiquetas de instrução e a tela "Conheça o mapa" são só visuais: para a Lili falar esses textos, inclua-os no Banco de Áudio e rode `gerar_audios`.
  - Nada foi testado com crianças nem em celular real nesta rodada.
