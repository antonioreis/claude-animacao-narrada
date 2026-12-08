# Legendas

## Blocos

`alinhar.py` divide cada cena em blocos de legenda:

- até `--max-palavras` (3) palavras e `--max-letras` (21) caracteres;
- quebra depois de pontuação (`, . ; : ! ? …`);
- um bloco nunca atravessa duas cenas.

Com `--fonte-legenda fontes/X.ttf` (e `--tamanho-legenda`, `--espacamento-legenda`), o bloco também é
limitado pela **largura real** (`--largura-legenda`, padrão 740 px para 1080 de largura): a palavra que não
cabe vai para o bloco seguinte, nunca para uma segunda linha. Se essa divisão terminar numa palavra curta
("e", "com", "o"), ela vai junto para o bloco seguinte (desligue com `--sem-palavra-curta`). Isso só vale
quando a largura é o único motivo da divisão; blocos que já cabiam não mudam. Sem fonte, vale só a regra
de letras.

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
- **centrada** (x = 540) numa faixa de 752 px, com 164 px de margem dos dois lados, simétrica à coluna de
  botões das redes, que começa em ≈ 916 px;
- **uma linha só**, terminando acima de ≈ 1595 px (83% da altura), onde começam a foto e o nome do perfil;
- use na página a **mesma fonte** passada em `--fonte-legenda`, para a medida valer; com fonte do sistema
  (`system-ui`) a largura muda de aparelho para aparelho;
- as medidas vêm de um print do Instagram Reels (detalhes em `referencias/player.md`). TikTok e Shorts têm
  interface parecida, mas confira com a área segura (tecla `G`).

## Sem legenda

Use `op.legenda` para esconder na prévia; para um vídeo sem legenda, não desenhe o bloco. Os blocos
continuam úteis no painel "Agora" do player.

## Arquivo de legenda separado

Para publicar legenda fechada (SRT/VTT), os blocos de `timeline.json` já têm início, fim e palavras:
converta com um script curto (`i`, `f` e o texto das palavras de cada bloco).
