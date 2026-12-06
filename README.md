# Animação narrada com o Claude

Uma skill gratuita para criar vídeos animados e narrados com a ajuda do Claude. Você escreve a história,
escolhe o visual e grava (ou gera) a voz. O Claude desenha as cenas em código, sincroniza a legenda com
cada palavra falada e entrega o vídeo pronto em MP4.

![Três quadros do exemplo incluído: amanhecer, caminho e bilhete na porta](docs/exemplo.png)

## Por que existe

Desenvolvi este processo fazendo minhas próprias séries animadas e resolvi deixar aberto para qualquer
pessoa usar. Aprender a fazer vídeo animado não deveria depender de curso pago nem de programa caro.
Se você tem uma história para contar, já tem o principal. O resto está aqui, e o Claude te acompanha em
cada passo.

## Para começar

Abra uma conversa com o Claude e cole:

> Quero criar meu primeiro vídeo animado e narrado. Use a skill deste repositório:
> https://github.com/antonioreis/claude-animacao-narrada
> Se der, instale a skill no meu computador. Depois me guie passo a passo até o primeiro episódio pronto.
> Nunca fiz isso antes.

A partir daí, o Claude conduz. Ele confere o que falta no seu computador, mostra um exemplo funcionando,
ajuda a escrever o roteiro e segue com você, uma etapa por vez, até o vídeo pronto. Antes de instalar ou
rodar qualquer coisa, ele explica o que vai fazer e pede sua aprovação.

**Onde funciona melhor:**
- **No app do Claude com acesso ao computador** (Claude Code ou a aba Code do app desktop), o processo
  vai do roteiro ao MP4.
- **Numa conversa comum** (claude.ai), o Claude explica cada comando e você roda no seu terminal. Se
  preferir não instalar nada por enquanto, dá para criar e ver as cenas como prévia no próprio chat.

O primeiro episódio sugerido é curto: três cenas, entre 30 e 45 segundos. Dá para terminar no mesmo dia
e entender o caminho inteiro.

## O que você vai ter nas mãos

- **Prévia no navegador**, com um player feito para revisar animação: navegação por cena, quadro a quadro,
  repetição de trecho, marcação da área que as redes cobrem e um botão que copia o ponto exato para você
  pedir uma correção ao Claude.
- **Legenda palavra a palavra**, sincronizada com a voz de verdade e não com uma estimativa.
- **Som ambiente** gerado na hora, com cada efeito preso a uma palavra da narração.
- **Vídeo final em MP4**, gerado a partir da mesma página da prévia: o que você aprovou é o que sai.
- **Uma conferência no fim**, que escuta o vídeo pronto e compara com o roteiro.

## O estilo é seu

A skill não impõe visual. Formato, traço, cores, câmera, legenda e voz são escolhas de quem cria. O
exemplo incluído usa um **estilo básico** (formas chapadas, contorno escuro, paleta curta) pensado para
quem está começando ter de onde partir. Use, mude ou descarte.

## Por dentro

Para quem quer entender ou adaptar o processo:

| Etapa | Ferramenta | Arquivo |
|---|---|---|
| Roteiro com cenas e cortes de câmera | texto | `roteiro.txt` |
| Tempos estimados, antes da voz | Python | `scripts/alinhar.py --estimar` |
| Cenas | HTML com SVG ou Canvas | `index.html` → `renderAt(t)` |
| Prévia | navegador | `player/player.js` |
| Narração | sua voz, voz sintética local ou serviço | — |
| Tempo de cada palavra | faster-whisper, no seu computador | `scripts/transcrever.py` |
| Alinhamento e cortes de cena | programação dinâmica + silêncios do ffmpeg | `scripts/alinhar.py` |
| Som ambiente | numpy | `scripts/ambiente.py` + `som.json` |
| Render quadro a quadro | Playwright (Chromium) → ffmpeg | `scripts/render.py` |
| Mixagem | ffmpeg | `scripts/montar.py` |
| Conferência final | faster-whisper | `scripts/verificar.py` |

Tudo roda localmente. O único passo que pode envolver um serviço pago é a voz sintética, e mesmo ela
tem alternativas gratuitas. A documentação de cada etapa está em `referencias/`.

### Instalação manual

Se preferir instalar sem a ajuda do Claude:

```bash
pip install -r requirements.txt
python -m playwright install chromium   # cerca de 150 MB, uma vez só
# o ffmpeg precisa estar instalado e no PATH: https://ffmpeg.org
```

Para o Claude reconhecer a skill em todas as conversas:
- **Claude Code:** coloque esta pasta em `~/.claude/skills/animacao-narrada/`.
- **Apps do Claude:** compacte a pasta em .zip e envie na área de Skills das configurações.

### Comandos, em ordem

```bash
python scripts/novo_projeto.py meu-video
python scripts/alinhar.py meu-video --estimar --bipes    # desenhe as cenas antes de gravar
# grave a narração em meu-video/audio/narracao.wav (ou .m4a, .mp3)
python scripts/transcrever.py meu-video
python scripts/alinhar.py meu-video
python scripts/ambiente.py meu-video
python scripts/render.py meu-video --processos 2
python scripts/montar.py meu-video
python scripts/verificar.py meu-video
```

Para ver o exemplo, abra `exemplos/estilo-basico/index.html` no navegador.

### Estrutura

```
SKILL.md                 o que o Claude segue
player/player.js         prévia ao vivo e modo de render
scripts/                 o processo em Python
modelos/projeto/         ponto de partida de um vídeo novo
exemplos/estilo-basico/  exemplo completo
referencias/             documentação de cada etapa (guia-iniciante.md é o passo a passo guiado)
```

## Dúvidas, erros e ideias

Abra uma [issue](https://github.com/antonioreis/claude-animacao-narrada/issues). Conte o que tentou e
cole a mensagem de erro completa. Se você fizer um vídeo com a skill, vou gostar de saber.

## Autor

Feito por **Antônio Reis** · [antonioreis.com.br](https://www.antonioreis.com.br/)

## Licença

MIT: use, modifique e compartilhe à vontade, mantendo o aviso de licença. Fontes, vozes e modelos de
terceiros têm licenças próprias. Confira cada uma antes de publicar seus vídeos.

> *English summary:* a free Claude skill for code-drawn narrated animation. Scenes are SVG/Canvas in a
> single HTML page with a deterministic `renderAt(t)`. The same page drives a live browser preview and a
> frame-by-frame Playwright → ffmpeg render. Word timing comes from local Whisper, with script alignment
> and silence-based scene cuts. Includes a guided mode that takes beginners to their first episode.
> Docs are in Brazilian Portuguese.
