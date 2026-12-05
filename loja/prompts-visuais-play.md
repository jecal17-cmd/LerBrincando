# Ler Brincando · prompts para os visuais da Play Store

Escrito em dez/2026. Plano completo da campanha no [documento "Bentevi Apps · Play Store e Instagram"](https://claude.ai/artifact/CNyrsiYoQQ95puPh87ZPib).

O que mais rende agora na página da loja: um gráfico de destaque novo (o atual, `destaque-1024x500.png`, usa uma coruja chapada que não é a Lili do ícone) e capturas com legenda (as de `capturas/` são telas cruas).

## Especificações da Play

| Peça | Tamanho | Formato | Observação |
|---|---|---|---|
| Ícone | 512 × 512 px | PNG 32 bits, até 1 MB | Sem selos, preço ou "nº 1" |
| Gráfico de destaque | 1024 × 500 px | JPG ou PNG 24 bits, sem transparência | Pouco texto. Se houver vídeo, o botão de play cobre o centro |
| Capturas de celular | 1080 × 1920 px | JPG ou PNG 24 bits | De 2 a 8. Use as 8 |
| Capturas de tablet 7" e 10" | 1600 × 2560 px | JPG ou PNG 24 bits | Para aparecer em tablets; ajudam no Programa para Famílias |

## Como usar no Nano Banana

1. Um chat novo para cada peça.
2. Anexe as referências indicadas e, em todas, `docs/arte/referencia-lili.png`.
3. Cole o prompt em inglês e peça a imagem **sem texto**: nome e frases entram depois, em Baloo 2.
4. Gere 4 variações e peça ajustes pontuais na mesma conversa.
5. O modelo não gera 1024 × 500 direto: peça 21:9 e corte as laterais.

**Comece pelo ícone novo**, sem moldura: o prompt está em `docs/arte/prompt-icone.md`.

## A. Gráfico de destaque (1024 × 500)

Anexe: `icones/icone-512.png`, `figuras/lili/acena.webp`, `figuras/lili/le.webp` e `figuras/mundos/mundo1.webp`.

```
Create a wide 21:9 banner illustration for a children's literacy app store page. No text, no letters forming words, no logos.

Character: use EXACTLY the golden owl from the attached images ("Lili"): glossy golden 3D body, pointy ears, big round eyes with brown irises, small diamond-shaped orange beak, cream belly with scale-like feathers, short side wings. Keep her proportions and colors identical to the reference.

Scene: a bright beach island seen from the side. Upper part: clear sky blue (#7FD6F5) with two soft white clouds and a warm sun in the top-right corner. Lower part: pale sand (#FFE8A3) with tiny shells and a small crab, like the attached island.

Composition: Lili stands on the right third of the frame, waving with one wing and holding an open colorful book with the other, looking toward the viewer with a happy expression. Around her, 5 or 6 chunky 3D toy letters float gently: A, B, M, O, U, in red, blue, green, yellow and purple, glossy like clay toys, with soft shadows. The left 50% of the image must stay calm and simple (sky and a little sand), with no objects, because a title will be placed there later.

Style: soft 3D render, rounded shapes, gentle global lighting, saturated but friendly colors, like a modern premium kids' app. High detail on the owl, low detail on the background. Keep all important elements away from the exact center, where a video play button may appear.
```

Depois: corte para 1024 × 500, escreva "Ler Brincando" em Baloo 2 800 ("Ler" branco com contorno `#2147B8`, "Brincando" em `#FFD54A`) e, abaixo, "Aprender a ler pelo som das letras" em Baloo 2 700, branco.

## B. Fundo das capturas (1080 × 1920)

Um fundo só para as 8 capturas, com a tela do app colada por cima. Anexe `figuras/lili/feliz.webp` e `figuras/mundos/mundo1.webp`.

```
Create a vertical 9:16 background plate for app store screenshots. No text, no phone, no device frame.

Top 22% of the image: plain sky blue (#7FD6F5) area with one small soft cloud on the left, kept almost empty so a two-line headline can be placed there.
Middle 70%: a very soft, slightly blurred continuation of the sky fading into pale sand (#FFE8A3) at the bottom; this area will be covered by a large app screenshot, so keep it simple.
Bottom-right corner: a small cheerful golden owl peeking in, identical to the attached "Lili" (glossy golden 3D, pointy ears, big brown eyes, diamond beak, cream belly). She should occupy no more than 15% of the width.
Scatter 3 tiny 3D toy letters (A, M, U) near the edges, never in the middle.

Style: soft 3D, friendly, bright, same look as a premium kids' learning app.
```

Peça também a mesma imagem em 10:16 para as capturas de tablet.

## C. Legendas das capturas

Baloo 2 800, cor `#24304F`, no espaço de cima, nesta ordem:

| # | Tela (`loja/capturas/`) | Legenda |
|---|---|---|
| 1 | celular-1-inicio | Aprender a ler pelo som das letras |
| 2 | celular-3-mapa | 8 mundos e 93 fases com a Lili |
| 3 | celular-4-leia-e-encontre | Tudo falado: não precisa saber ler |
| 4 | celular-5-trem-das-silabas | Sílabas viram palavras, brincando |
| 5 | celular-6-historia | 11 historinhas com leitura acompanhada |
| 6 | celular-7-area-dos-pais | Veja cada som que seu filho aprendeu |
| 7 | celular-2-perfis | Até 4 crianças no mesmo aparelho |
| 8 | (nova) tela de acerto com estrelas | Errar faz parte: a Lili ajuda a acertar |
