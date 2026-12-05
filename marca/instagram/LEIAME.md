# Ler Brincando · peças de Instagram

> **Peças atuais (dez/2026): `dez-2026/`.** Campanha de famílias testadoras de 07/12/2026 a 03/01/2027, já com "Mundos 1 e 2 grátis", sem "sem compras" e com a Lili dourada. Calendário, legendas e roteiros dos Reels em `dez-2026/LEIAME.md`; prompts dos visuais da Play em `loja/prompts-visuais-play.md`. As peças antigas abaixo continuam valendo só como referência.

> **Desatualizado (dez/2026), não postar como está:** as peças `01-conheca` e `03-feito-para-a-crianca` e a legenda 01 dizem "sem compras" e "sem fins lucrativos", mas desde a v1.4.0 o app tem versão completa paga. As peças também usam a Lili antiga (antes da v1.3.2). Refazer em `lb.html` (repositório `feira-viva`) trocando "Sem compras" por "Mundos 1 e 2 grátis" e usando a Lili dourada.

Esta pasta, **só em português**: o app ensina a ler em português e o público são famílias e escolas brasileiras. A identidade visual é a do próprio app (céu azul, areia, a corujinha Lili e a fonte Andika), diferente da feira do Quitanda. A Lili em vetor está em `lili.svg`.

| Peça | Arquivo |
|---|---|
| Apresentação | `feed/01-conheca.jpg` |
| Carrossel "Como ensina" (5) | `feed/02-como-ensina-1..5.jpg` |
| Confiança para os pais | `feed/03-feito-para-a-crianca.jpg` |
| A mascote | `feed/04-oi-eu-sou-a-lili.jpg` |
| Stories | `stories/story-1-em-breve.jpg` (com espaço para a contagem regressiva) e `stories/story-2-quiz.jpg` |
| Capa do destaque | `destaque/ler-brincando.jpg` |

**Antes de postar:** como o app ainda não está publicado, as peças dizem "em breve" e não usam o selo do Google Play. Quando sair, avise que eu gero as versões com o selo.

**Legendas**
- **01 · Conheça:** Vem aí o Ler Brincando! 🦉 Um app para crianças de 5 a 7 anos aprenderem a ler pelo som das letras, com a corujinha Lili. Sem anúncios, sem compras e funcionando sem internet. É o nosso projeto educativo, sem fins lucrativos. 💙
- **02 · Como ensina:** Como a Lili ensina a ler 👇 8 mundos e 93 fases curtas, do som das vogais às regras do português. O método é fônico: a criança liga o som à letra e lê palavras de verdade. E errar faz parte, porque o jogo ajuda sem castigar.
- **03 · Feito para a criança:** Para quem cuida: o Ler Brincando não tem anúncios, compras nem rastreadores. O progresso fica só no aparelho, e a Área dos Pais mostra o que a criança já domina.
- **04 · Lili:** Prazer, Lili! 🦉 Ela fala cada instrução em voz alta (não precisa saber ler para jogar), comemora os acertos e dá uma dica quando a palavra fica difícil.
- **Em inglês (para contar a história do estúdio lá fora):** Ler Brincando (“learn to read through play”) is our free, ad-free phonics app that helps Brazilian kids aged 5 to 7 learn to read in Portuguese, guided by Lili the owl. 🦉

**Hashtags:** `#LerBrincando #Alfabetização #MétodoFônico #EducaçãoInfantil #AprenderALer #Bentevi #AppEducativo #MaternidadeReal #Professoras`

**No perfil da Bentevi:** crie o destaque "Ler Brincando" e alterne um post dele a cada 3 ou 4 do Quitanda. Se o app crescer, ele pode ganhar perfil próprio, voltado a pais e professores.

## Para gerar de novo

O modelo das peças fica no repositório `feira-viva`, em `docs/marketing/instagram/fonte/lb.html`, e usa o `render2.js` de lá (`TPL=lb.html node render2.js SAIDA l1:pt …`). Depois de gerar, copie as imagens para esta pasta.
