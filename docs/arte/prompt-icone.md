# Ícone do Ler Brincando · prompt para o Nano Banana

## Por que refazer

A arte atual (`icones/arte-icone.png`) já vem com a moldura (o quadrado arredondado) desenhada. O gerador precisa apagar o fundo de fora dela, e o resultado sai com bordas serrilhadas, um quadrado dentro do círculo no ícone redondo e letras encostadas na borda. As letras também saíram deformadas (o "C" e o "D" viraram rabiscos).

A arte nova vem **sem moldura e sem borda**: o céu azul vai até as quatro bordas da imagem, e a coruja e as letras ficam no miolo. Assim o celular aplica a própria máscara (círculo, quadrado arredondado, gota) e nada é cortado.

## Como usar

1. Anexe `docs/arte/referencia-lili.png` (para manter a mesma Lili dourada).
2. Cole o prompt abaixo, em inglês (o modelo erra menos as letras assim).
3. Gere 4 variações e escolha a que tiver as letras A, B e C bem formadas e a coruja inteira longe das bordas.
4. Salve como `icones/arte-icone.png` (1024 × 1024 ou maior) e rode o gerador.

## Prompt

```
Square 1:1 app icon artwork, 1024x1024, full-bleed: the background fills the entire canvas edge to edge.
NO frame, NO border, NO rounded-square tile, NO drop shadow around the image, NO white or dark margins, NO text other than the three letters.

Subject: the same cute golden owl mascot as the reference image ("Lili"): glossy 3D gold body, two pointed ear tufts, big round eyes with warm brown irises and white highlights, small diamond-shaped beak, cream belly with scale-like feathers, short wings open at the sides in a happy welcoming pose. Friendly, for children aged 5 to 7.

Composition (very important):
- The owl is centered and fits completely inside the central 55% of the canvas (a centered circle about 560 px wide). Ear tufts, wings and belly must all be inside that circle, with clear sky around them.
- Exactly three chunky 3D toy letters, clearly readable capital "A" (red), "B" (yellow) and "C" (blue), floating close around the owl's upper body, also inside the central 65% of the canvas. No other letters, no numbers, no extra symbols.
- Nothing important within 20% of any edge: the outer area is only background.

Background: soft sky-blue radial gradient (#7FD6F5 at the edges to lighter #BDEBFA behind the owl), a gentle golden glow behind the owl, a few tiny sparkles. Smooth and simple so it still reads at 48 px.

Style: polished 3D children's game icon, soft studio lighting, saturated but gentle colors, clean shapes, high contrast between the gold owl and the blue sky. No outline stroke around the whole image.
```

## Se as letras saírem deformadas

Peça de novo só a correção: `Keep everything identical, but redraw the three letters as clean, correctly shaped capital A, B and C.` Se continuar errando, gere **sem letras** (troque o bloco das letras por `No letters.`) e as letras entram depois, desenhadas por código.

## Depois de gerar

```bash
python ferramentas/gerar_icones_arte.py icones/arte-icone.png android/app/src/main/res --sem-moldura --cor '#7FD6F5' --web icones/icone-192.png icones/icone-512.png --loja loja/icone-512.png
```

Com `--sem-moldura` o gerador não apaga nem recorta nada: usa a imagem inteira como fundo do ícone adaptativo e deixa cada celular aplicar a própria máscara. A loja, o iOS e a web recebem o quadrado cheio. Sem a opção, ele continua tratando arte com moldura, como antes.
