# Estilo visual

## O estilo é escolha de quem cria

A skill não impõe estilo. Antes de desenhar, defina com o usuário:

| Decisão | Exemplos |
|---|---|
| Formato | 9:16 (1080×1920), 16:9 (1920×1080), 1:1 (1080×1080), 4:5 (1080×1350) |
| Traço | chapado com contorno, sem contorno, recorte de papel, linha fina, pixel art, tipográfico |
| Paleta | 4 a 8 cores fixas; uma cor de destaque; como a luz muda ao longo da história |
| Textura | nenhuma, grão, papel, ruído em Canvas |
| Câmera | fixa, cortes secos, aproximações lentas, panorâmicas |
| Ritmo | cortes a cada frase, planos longos, imagem acompanhando cada palavra |
| Legenda | posição, fonte, tamanho, cor de destaque, quantas palavras por bloco, com ou sem legenda |
| Som | silêncio, ambiente discreto, efeitos marcados, música (com licença) |

Registre as escolhas no topo do `index.html` (um comentário curto). Ajuda a manter vários vídeos de uma
série coerentes.

## Estilo básico (para aprender)

É o estilo do exemplo em `exemplos/estilo-basico`. Serve para começar rápido e entender o pipeline. Não é
um padrão a seguir.

- **Formas chapadas** com um único contorno escuro (`#28232f`, 6 px) em personagens e objetos. Céu e luz
  sem contorno.
- **Paleta curta**: céu muda com a hora do dia; chão e vegetação em tons apagados; cada personagem com
  uma cor forte própria.
- **Personagens simples**: cabeça redonda, corpo oval, pernas em traço. Expressão pelos olhos (piscar,
  fechar) e pela inclinação da cabeça.
- **Câmera**: plano aberto para situar; cortes secos para detalhes (pés, porta, rosto, objeto);
  aproximação lenta para tensão.
- **Vinheta** radial escura nas bordas.
- **Legenda**: grande (76 px a 92 px em 1080 de largura), negrito, contorno escuro grosso, até 3
  palavras e 21 caracteres por bloco, palavra dita em amarelo, entrada com fade de 0,12 s, acima da
  área coberta pela interface das redes.

Para variar sem perder a base: troque a paleta, remova o contorno, mude a fonte da legenda, use Canvas
com textura de papel no fundo. Cada mudança é local no `index.html`.

## Coerência numa série

- Um arquivo JS compartilhado com personagens e cenários (`personagens.js`) evita divergência entre
  episódios.
- Se episódios importam funções de outros, cuide de nomes globais repetidos e de caches com o mesmo nome.
- Fixe as cores em constantes (`const COR = { contorno: '#28232f', ... }`).
