# Legendas

## Blocos

`alinhar.py` divide cada cena em blocos de legenda:

- até `--max-palavras` (3) palavras e `--max-letras` (21) caracteres;
- quebra depois de pontuação (`, . ; : ! ? …`);
- um bloco nunca atravessa duas cenas.

Cada bloco fica na tela do início da primeira palavra até o início do próximo bloco da mesma cena (ou
0,5 s depois da última palavra, limitado ao fim da cena).

## Desenho

A legenda é desenhada pela própria cena, dentro de `renderAt`, para sair igual na prévia e no vídeo:

```js
const lg = op.legenda !== false ? legendaEm(t) : null;   // { palavras: [{p, on}], alfa }
// p = texto do roteiro; on = é a palavra sendo dita; alfa = fade de entrada (0,12 s)
```

Decisões de estilo (do usuário): fonte, tamanho, cor, cor de destaque, contorno ou caixa, posição,
caixa alta, animação de entrada. Referências práticas para 1080 px de largura:

- 70–92 px, peso 700–800, contorno escuro de 10–14 px (`paint-order: stroke`);
- texto terminando acima de 83% da altura (≈ 1590 px em 9:16), fora da área coberta pela interface das redes (tecla `G`; medidas em `referencias/player.md`);
- margem lateral de ≥ 60 px; blocos curtos evitam quebra de linha.

## Sem legenda

Use `op.legenda` para esconder na prévia; para um vídeo sem legenda, não desenhe o bloco. Os blocos
continuam úteis no painel "Agora" do player.

## Arquivo de legenda separado

Para publicar legenda fechada (SRT/VTT), os blocos de `timeline.json` já têm início, fim e palavras:
converta com um script curto (`i`, `f` e o texto das palavras de cada bloco).
