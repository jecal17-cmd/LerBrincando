# Análise: Ler Brincando (v1.4.10)

Fonte analisada: código do repositório LerBrincando (main em 27/11/2026), app rodando no navegador em tela de celular (390 × 844), ficha da loja e peças de Instagram. Objetivo assumido: diagnóstico geral antes de publicar na Play.

## Resumo executivo

App de alfabetização pelo método fônico (5 a 7 anos), com 93 fases em 8 mundos, Mundos 1 e 2 grátis e versão completa paga. O núcleo está sólido: os testes automáticos passam (V1–V12, funcionais, fluência e paywall), funciona sem internet e o fluxo da criança é curto e bem guiado pela voz. Os 3 problemas mais importantes:

1. **Comunicação desalinhada com a monetização:** as peças de Instagram dizem "Sem compras" e "sem fins lucrativos", e a ficha da Play se contradiz sobre compras.
2. **Preços invertidos:** a assinatura anual (R$ 89,90) custa mais que a compra única (R$ 39,90), então ninguém escolhe a anual.
3. **Nunca testado com crianças nem em celular real** (registrado no `CONTEXTO.md`).

## Notas (0–10)

| Dimensão | Nota | Justificativa curta |
|---|---|---|
| Estrutura técnica | 7 | JS puro bem separado por módulos e com bons testes; acoplamento por variáveis globais e arquivos grandes (`cenas.js`, `minijogos.js` ~900 linhas) |
| Navegação | 8 | Mapa → fase → mapa, menu com 6 itens, botão voltar do Android tratado, portão dos pais |
| Completude funcional | 7 | Núcleo completo; nuvem, produtos na Play, cobrança no iOS e falas das etiquetas ainda pendentes |
| Usabilidade | 7 | Instrução falada, ajuda progressiva no erro, revisão; poucos atritos (sair sem confirmar, campo de nome cortado) |
| Acessibilidade | 6 | Rótulos (`aria-label`) em quase todos os botões de ícone; alvos pequenos na Área dos Pais; contraste não medido com precisão |

## Estrutura

- **Stack:** HTML/CSS/JS sem framework, PWA com Service Worker (`sw.js`), empacotado com Capacitor 8 (Android minSdk 24, target 36; iOS pelo fluxo `app-ios.yml`).
- **Camadas:** `nucleo.js` (utilidades), `data.js` (conteúdo gerado por `ferramentas/construir_dados.js`), `motor.js` (regras, Leitner, adaptatividade), `game.js` (Store em `localStorage`, som), `minijogos.js`, `cenas.js` (telas), módulos de negócio `premium.js`, `nuvem.js`, `fluencia.js`, `config.js`.
- **Dados e áudio:** 4.352 áudios pré-gerados (Azure e sintéticos, ~45 MB) e 363 figuras próprias (~11 MB). Progresso só no aparelho (chave única no `localStorage`), com exportação na Área técnica.
- **Integrações:** Play Billing 8 (`CobrancaPlugin.java`), Supabase opcional (vazio no `config.js`, portanto desligado). Única permissão: `INTERNET`.

Mapa de telas:

```
Vinheta → Início ("Toque para começar") → Perfis / Nova criança
  → Avaliação inicial (opcional) → Mapa [Conheça o mapa na 1ª vez]
      ├─ Fase (intro → itens → revisão → resultado) → Mapa
      │     └─ Mundos 3–8 → Versão completa → portão do adulto → planos
      ├─ Baú diário
      └─ Menu: Lojinha · Álbum · Medalhas · Tela cheia · Pais (portão) · Trocar criança
            └─ Área dos Pais: Progresso · Configurações · Versão completa · Escola · Fluência
```

Sem telas órfãs encontradas. A tarefa central (jogar a próxima fase) fica a 1 toque do mapa.

## Funcionalidades

| Funcionalidade | Categoria | Status | Evidência |
|---|---|---|---|
| 93 fases fônicas em 8 mundos | Núcleo | Completa | `data.js`, validadores V1–V12 aprovados |
| Ajuda progressiva no erro (repete devagar → dica → destaca a certa) | Núcleo | Completa | `minijogos.js:772-777` |
| Adaptatividade (3 erros → menos opções) e revisão espaçada | Núcleo | Completa | teste B4, `motor.js` |
| Avaliação inicial para pular fases | Onboarding | Completa | `cenas.js` `avaliacaoInicial` |
| Até 4 perfis | Conta | Completa | `cenas.js:119` |
| Lojinha, Álbum, Medalhas, Baú, certificado | Engajamento | Completa | `cenas.js:438-557` |
| Área dos Pais com portão (6 tipos de pergunta) | Pais | Completa | teste T18 |
| Medidor de fluência | Pais | Completa | teste F1 |
| Versão completa (Play Billing) | Monetização | Parcial: produtos ainda não criados na Play Console | `CONTEXTO.md`, pendências |
| Licença da escola / painel do professor | Monetização | Parcial: Supabase não configurado | `config.js:8-9` |
| Cobrança no iOS | Monetização | Ausente (`paywall.ios: false`) | `config.js:16` |
| Lili falar as etiquetas e "Conheça o mapa" | Núcleo | Parcial: só texto | `CONTEXTO.md`, pendências |

## Problemas

| # | Problema | Onde | Sev. | Esforço | Recomendação |
|---|---|---|---|---|---|
| 1 | Peças de Instagram dizem "Sem compras" e "sem fins lucrativos" e usam a Lili antiga | `marca/instagram/feed/01-conheca.jpg`, `03-feito-para-a-crianca.jpg`, legenda 01 | 3 | Baixo | Trocar por "Mundos 1 e 2 grátis · sem anúncios" e refazer com a Lili dourada (modelo `lb.html` no feira-viva) |
| 2 | Ficha da Play responde "Não" para compras e, depois, "sim" para compras digitais | `loja/ficha-play.md:66` × `:76` | 3 | Baixo | Alinhar a resposta: o app tem compras digitais |
| 3 | Assinatura anual (R$ 89,90) mais cara que a compra única (R$ 39,90) | `config.js:23` | 3 | Baixo | Ficar só com a compra única, ou anual bem abaixo dela (ex.: R$ 19,90/ano) |
| 4 | Botão "Tenho um código de turma" leva a "não configurada" | `premium.js:129` → `cenas.js:729` | 2 | Baixo | Esconder o cartão da escola quando `Nuvem.ativa` for falso |
| 5 | Chave de teste do paywall em repositório público e ativa na versão web | `config.js:32` | 2 | Baixo | Tirar a chave do código (variável do build) e esvaziá-la em todo build que não seja de teste |
| 6 | ✖ sai da fase (e da avaliação inicial) sem confirmar, no canto que a criança toca sem querer | `cenas.js:149`, `:289` | 2 | Baixo | Segurar o ✖ por 1 s ou pedir "Sair? ✔ / ↩" |
| 7 | Campo do nome estreito: o texto de ajuda aparece cortado ("Nome da criança (um adu…") | `cenas.js:112`, tela Nova criança | 2 | Baixo | Campo com largura total e ajuda fora do placeholder |
| 8 | Área dos Pais: controles deslizantes com 16 px de altura e caixas de marcar de 28 px | aba Configurações | 2 | Baixo | Altura mínima de 48 px na linha toda (rótulo clicável) |
| 9 | Bolinhas de progresso da fase muito pequenas (~14 px) | barra superior da fase | 1 | Baixo | Aumentar para ~20 px ou usar barra contínua |
| 10 | Ícone do app com moldura desenhada: bordas serrilhadas e quadrado dentro do círculo | `icones/arte-icone.png` | 2 | Baixo | Nova arte sem moldura (`docs/arte/prompt-icone.md`) e `gerar_icones_arte.py --sem-moldura` |
| 11 | Sem teste com crianças nem em celular real | `CONTEXTO.md`, pendências | 3 | Médio | 3 a 5 crianças de 5 a 7 anos, celular Android de entrada, observar sem ajudar |

## Plano de ação

1. **Ganhos rápidos (fazer já):** itens 2, 3, 4 e 5 (texto e configuração, menos de 1 h no total); 7 e 9; refazer as peças do item 1 antes de postar qualquer coisa.
2. **Próximo ciclo:** novo ícone (10); confirmação no ✖ (6); Área dos Pais com alvos de 48 px (8); criar os produtos na Play Console e testar a compra com conta de teste; gravar as falas das etiquetas.
3. **Oportunidades:** licença para escolas (precisa do Supabase e de `contatoEscolas` preenchido), que é o canal de receita mais forte para um app educativo; relatório semanal para os pais (o dado já existe na aba Progresso); versão iOS só depois de StoreKit, para não liberar tudo de graça.

## Limitações da análise

- Rodado em Chromium simulando celular, com a voz desligada: não avaliei a qualidade dos áudios, o tempo de carregamento num aparelho real nem a cobrança da Play.
- O contraste foi verificado visualmente; a medição automática não lida bem com os botões em degradê.
- Não houve usuários reais: as observações de usabilidade são de inspeção, não de teste com crianças.
