# Armadilhas conhecidas

Problemas que já aconteceram em produção, com a causa e a solução.

| Sintoma | Causa | Solução |
|---|---|---|
| Troca de cena come o começo de uma palavra ou o silêncio some | o Whisper cola a pausa no início da palavra seguinte | cortes pelo silêncio real (`silencedetect`), já feito em `alinhar.py` |
| Palavra destacada antes de ser dita | mesma causa, dentro da cena | correção de início por energia, já feita; confira as interpoladas |
| "Legendas pela comunidade Amara.org" (ou "Thanks for watching") no fim | Whisper inventa texto em chiado, música ou silêncio | ignore; o alinhamento descarta, `verificar.py` avisa |
| "2", "1", "5" na transcrição; palavra não casa | Whisper escreve números como dígitos | tabela de números em `comum.py`; casos próprios em `numeros.json` |
| "Dr." no áudio, "doutor" no roteiro | abreviação | `numeros.json`: `{"dr": "doutor"}` |
| Duas palavras viram uma ("bem vindo" → "bem-vindo") | Whisper junta termos | a palavra fica interpolada; confira no player, ajuste com `numeros.json` ou escreva o roteiro como é falado |
| Ação da cena não termina antes do corte | a fala real é mais rápida que a estimativa | durações relativas às palavras: `Math.max(0.9, T(...) - C.s4.inicio)` |
| Ação acontece no segundo errado depois da narração real | tempo fixo em segundos na cena | sempre `T('cena', 'palavra')` |
| Render diferente da prévia | `Date.now`, `Math.random`, CSS `transition`/`animation`, estado entre quadros | `renderAt` só com `t`; `Player.mat.rng(semente)` |
| Partes do render paralelo não batem na emenda | estado acumulado entre quadros | mesma causa acima |
| Fonte diferente no render | fonte não carregada ou não instalada no Chromium | `@font-face` com arquivo local; o player espera `document.fonts.ready` |
| `fetch('timeline.json')` falha ao abrir o arquivo local | navegadores bloqueiam `fetch` em `file://` | a timeline vai como `timeline.js` (`window.TIMELINE = ...`) |
| Áudio da prévia fora de sincronia num servidor local | servidor sem suporte a `Range` não deixa pular no áudio | abra o arquivo direto (duplo clique) ou use um servidor com `Range`; o player cai no relógio interno quando detecta |
| Erro ao ler mp3 com bibliotecas Python de áudio | incompatibilidade de versões de decodificador | os scripts decodificam tudo pelo ffmpeg |
| Script `.ps1` no Windows quebra caminhos com acento | PowerShell 5.1 lê UTF-8 sem BOM como ANSI | salve `.ps1` em UTF-8 **com** BOM, ou chame os scripts Python direto |
| Episódio importa funções de outro e herda a timeline real dele | módulo carrega a timeline ao ser importado | em séries, separe biblioteca (personagens, cenários) de episódio; caches com nome por episódio |
| Narração regenerada para "melhorar" e o ritmo muda | cada geração de TTS é diferente | um take aprovado; regenerar só se o usuário pedir, e refazer o alinhamento |
| Corte dentro de uma pausa curta entre cenas | pausa abaixo de `--silencio-min` | narre com pausa longa entre cenas, ou reduza `--silencio-min` |
