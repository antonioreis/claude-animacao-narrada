# Pipeline e arquivos do projeto

## Pasta de um projeto

```
meu-video/
  roteiro.txt        texto falado, dividido em cenas
  index.html         as cenas: window.renderAt(t, op) + Player.montar(...)
  player.js          cópia de player/player.js
  timeline.js        gerado por alinhar.py (window.TIMELINE = {...})
  som.json           camadas e eventos de som
  numeros.json       opcional: abreviações → palavra falada ({"dr": "doutor"})
  fontes/            opcional: fontes com licença aberta (+ arquivo da licença)
  audio/
    narracao.wav     a narração original (ou .mp3/.m4a/.flac/.ogg). Guarde uma cópia: é insubstituível
    palavras.json    gerado por transcrever.py
    timeline.json    gerado por alinhar.py (igual ao timeline.js)
    ambiente.wav     gerado por ambiente.py
    previa.wav       narração + ambiente, já com o respiro inicial; é o que o player toca
  saida/
    video_mudo.mp4   gerado por render.py
    final.mp4        gerado por montar.py
```

## Formato do roteiro

```
// comentário
## s1 | Amanhecer
Todo dia, o Lu acordava antes do sol. [pause]

## s2 | O caminho
Descia a ladeira / contando os passos.
```

- `## id | nome` abre uma cena. O id aparece nos scripts e em `T('s2', ...)`; o nome aparece no player.
- `[qualquer coisa]` é tag de narração (pausas, emoção). Some da legenda e do alinhamento.
- ` / ` (barra entre espaços) marca um corte de câmera antes da palavra seguinte. Vai para `TL.planos`.
- Palavras são separadas por espaço. Pontuação fica grudada na palavra e define quebras de legenda.

## Timeline (`window.TIMELINE`)

Todos os tempos em segundos **do vídeo**: tempo do vídeo = tempo da narração + `respiro.inicio`.

```js
{
  fonte: "narracao" | "estimativa",
  duracao: 126.0, fps: 30,
  respiro: { inicio: 1.2, fim: 1.2 },          // imagem antes da 1ª palavra e depois da última
  cenas:   [{ id: "s1", nome: "Amanhecer", inicio: 0, fim: 21.67 }, ...],   // contíguas
  planos:  [7.47, 9.44, ...],                   // cortes de câmera (das barras do roteiro)
  palavras:[{ p: "Todo", i: 1.20, f: 1.48, cena: "s1" }, ...],   // p = texto do roteiro
  legendas:[{ palavras: [0, 1, 2], i: 1.20, f: 2.10, cena: "s1" }, ...]   // índices em palavras
}
```

## Ordem dos comandos

| Momento | Comando | Gera |
|---|---|---|
| projeto novo | `novo_projeto.py <pasta>` | estrutura + timeline estimada |
| depois de mudar o roteiro (sem voz) | `alinhar.py <pasta> --estimar [--bipes]` | timeline.js, previa.wav |
| com a narração | `transcrever.py <pasta>` | audio/palavras.json |
| | `alinhar.py <pasta>` | timeline.js, previa.wav |
| depois de mudar som.json | `ambiente.py <pasta>` | ambiente.wav, previa.wav |
| teste de render | `render.py <pasta> --de 10 --ate 14` | saida/video_mudo.mp4 |
| render completo | `render.py <pasta> --processos 2` | saida/video_mudo.mp4 |
| | `montar.py <pasta>` | saida/final.mp4 |
| | `verificar.py <pasta>` | relatório (código 0 = OK) |

Mudou o texto do roteiro depois da narração? A narração precisa bater com o texto. Ou se grava de novo,
ou o roteiro volta a dizer exatamente o que foi falado.
