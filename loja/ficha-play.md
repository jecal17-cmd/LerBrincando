# Ficha da Google Play — Ler Brincando

Textos e respostas prontos para colar na Play Console. Os limites de caracteres da Play estão entre parênteses.

## Página principal da loja

**Nome do app** (até 30): `Ler Brincando: aprender a ler`

**Descrição curta** (até 80):
`Alfabetização pelo som das letras para crianças de 5 a 7 anos. Sem anúncios.`

**Descrição completa** (até 4.000):

```
O Ler Brincando ajuda crianças de 5 a 7 anos a darem o passo mais importante da alfabetização: ligar o SOM às letras para ler palavras de verdade.

Com a corujinha Lili, a criança atravessa 8 mundos — da Ilha dos Sons à Biblioteca Encantada — em 95 fases curtas e divertidas, sempre com instruções faladas. Não é preciso saber ler para jogar.

COMO ENSINA
• Método fônico sistemático e explícito, com consciência fonológica: rimas, sílabas, som inicial e final, juntar e separar sons.
• Uma sequência cuidadosa: vogais, consoantes que dá para "esticar" (F, V, M, S...), depois P, B, T, D, C, G, sílabas complexas e as regras do português (CH, LH, NH, RR, Ç, QU, GU...).
• Cada som novo é ensinado em três passos: "Eu mostro", "Fazemos juntos" e "Agora é você".
• Pares que confundem (P/B, T/D, F/V, C/G, S/Z, X/J) têm atividades próprias.
• 363 palavras ilustradas e 11 historinhas com leitura acompanhada (karaokê), feitas só com o que a criança já aprendeu.

FEITO PARA A CRIANÇA
• Erro não é castigo: o jogo repete mais devagar, dá uma dica e ajuda a acertar. Sem "X" vermelho e sem vidas.
• Elogios variados que valorizam o esforço, estrelas, moedas, álbum de figurinhas, medalhas e certificado por mundo.
• Revisão espaçada: o que a criança aprendeu volta nos dias certos para não ser esquecido.
• A fase seguinte só abre quando a criança domina a anterior (85% de acertos).
• Avaliação inicial lúdica de 5 minutos para começar no ponto certo.

PARA PAIS E PROFESSORES
• Área dos Pais protegida: progresso, mapa de calor dos sons, pares mais confundidos e tempo de uso por dia.
• Até 4 crianças no mesmo aparelho.
• Limite de tempo diário e pausa sugerida.
• Modos de alto contraste e de menos estímulos.

SEGURO E SEM DISTRAÇÕES
• Sem anúncios e sem rastreadores. Mundos 1 e 2 grátis; a versão completa é liberada por um adulto (compra única, para usar para sempre).
• Funciona sem internet: tudo já vem no app.
• O progresso fica só no aparelho.
```

**Categoria**: Educação · **Tags sugeridas**: Educacional, Aprender a ler, Alfabetização, Crianças
**E-mail de contato**: (o seu) · **Site**: https://github.com/jecal17-cmd/LerBrincando
**Política de privacidade**: endereço público de `docs/privacidade.html` (ex.: GitHub Pages)

**Imagens**
- Ícone 512×512: `loja/icone-512.png`
- Imagem de destaque 1024×500: `loja/destaque-1024x500.png`
- Celular (2 a 8): `loja/capturas/celular-*.png` (1080×1920)
- Tablet 7" e 10": `loja/capturas/tablet-*.png` (1600×2560)

## Conteúdo do app (questionários)

| Pergunta | Resposta |
|---|---|
| O app contém anúncios? | Não |
| Acesso ao app | **Parte da funcionalidade é restrita**: informe as instruções da seção "Instruções de acesso para a revisão" abaixo |
| Público-alvo | 5 anos ou menos; 6 a 8 anos |
| O app pode atrair crianças sem querer? | (não se aplica: o público é infantil) |
| Programa para Famílias | Sim, aceitar a política |
| Apps de notícias / saúde / finanças / governo | Não |
| Recursos de COVID-19 | Não |
| Ações de jogo de azar / compras | Não |

**Segurança dos dados** (v1.4; respostas detalhadas em `ANDROID.md`, seção 3)
- Sem a nuvem configurada em `config.js`: **não coleta** (o progresso fica só no aparelho).
- Com a nuvem: coleta **opcional** de interações no app (estatísticas anônimas, para análise) e de nome do perfil e progresso
  (só quando a criança entra numa turma, para o professor). Nada é compartilhado com terceiros.
- Microfone (v1.5.3): a voz gravada fica só no aparelho e não é enviada, então **não conta como coleta** de áudio. No Play Console, deixe "Áudio" sem marcar e mantenha a permissão de microfone explicada na declaração para famílias.
- Os dados são criptografados em trânsito? **Sim** (HTTPS).
- O usuário pode pedir a exclusão? **Sim**: "Sair da turma", desligar as estatísticas, "Zerar todos os dados" ou desinstalar o app.

**Classificação de conteúdo (IARC)**: categoria "Todos os outros tipos de app" ou "Jogo" → responder **não** para violência, medo,
sexo, linguagem imprópria, drogas, jogos de azar, interação entre usuários e compartilhamento de localização; **sim** para compras digitais (versão completa).
Resultado esperado: **Livre**.

**Permissões**: `INTERNET` (imagem de reserva, turma e estatísticas opcionais) e `com.android.vending.BILLING` (compra da versão completa, adicionada pela biblioteca da Play). `RECORD_AUDIO` (microfone, só no Microfone Mágico e no teste de fluência, depois que um adulto autoriza em Configurações; a gravação fica no aparelho e não é enviada; desde a v1.5.4 o microfone é opcional, para o app não sumir da Play em aparelhos sem microfone). Não pede câmera, contatos nem localização.

## Notas da versão (até 500)

```
Primeira versão do Ler Brincando! Alfabetização pelo método fônico com a Lili: 8 mundos de sons, letras, sílabas, palavras e histórias, com voz, figuras próprias e funcionamento sem internet. Mundos 1 e 2 grátis; a versão completa é uma compra única.
```

## Instruções de acesso para a revisão (Play Console → Conteúdo do app → Acesso ao app)

Marque "Toda ou parte da funcionalidade está restrita" → "Adicionar instruções". Nome: **Versão completa e Área dos Pais**. Usuário: deixe em branco. Senha: **o código de acesso** (enviado ao dono do projeto; não fica no repositório). Texto (em inglês, para o revisor):

> No account or login is needed. Worlds 1 and 2 are free. Worlds 3 to 8 require the full version.
> To unlock everything without a purchase: open the app, tap "Toque para começar!", create a child profile (any name), tap a locked world (or Menu ☰ → Pais), tap "Sou adulto" and answer the simple adult question (a math question shown on screen, e.g. "How many minutes are in 2 h 20 min?" → 140). On the "Versão completa" screen, type the access code in the "Tenho um código de acesso" field and tap "Aplicar". All worlds open on that device.
> The Parents' Area (Menu ☰ → Pais) is behind the same adult question and needs no code.
