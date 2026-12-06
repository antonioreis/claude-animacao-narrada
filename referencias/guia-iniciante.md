# Modo guiado: do zero ao primeiro episódio

Use este guia quando a pessoa disser que nunca fez um vídeo assim, pedir para ser guiada ou chegar com
o prompt de início do README. O objetivo é que ela termine com um episódio curto pronto **e** saiba
fazer o segundo sozinha.

## Como conduzir

- **Uma etapa por vez.** Diga o que vai acontecer, faça (ou peça para ela fazer), mostre o resultado e
  espere a confirmação antes de seguir. Nunca despeje várias etapas de uma vez.
- **Explique o porquê em uma frase.** Ex.: "a timeline estimada deixa você desenhar antes de gravar a
  voz". Ela está aprendendo, não só seguindo ordens.
- **Linguagem do tamanho da pessoa.** Para quem nunca usou terminal, explique o que é e como abrir.
  Para quem programa, pule o básico.
- **Grátis primeiro.** Toda vez que existir opção paga (voz, música), apresente antes a gratuita.
- **Algo para ver ao fim de cada etapa:** uma prévia que abre, um bipe que toca, um quadro renderizado.
- **A história é dela.** Ajude a escrever, cortar e ajustar o ritmo, mas não troque a ideia.
- **Erros:** peça a mensagem completa (copiar e colar), explique a causa em linguagem simples e corrija
  um problema por vez.
- **Nunca peça senha, token ou dados de cartão.** Instalações e contas ficam por conta dela, com
  instruções claras.
- **Antes de rodar comandos ou baixar arquivos,** diga o que o comando faz e o tamanho do download.

## Etapa 0 · Conseguir a skill

Descubra em que ambiente a conversa está e siga o caminho certo:

| Ambiente | Como saber | Caminho |
|---|---|---|
| **A** · Claude com acesso ao computador (Claude Code, aba Code do app) | você consegue rodar comandos | o Claude instala e roda tudo, com a aprovação dela |
| **B** · Conversa (claude.ai ou app, sem comandos) | não há ferramenta de terminal | o Claude explica cada comando; ela roda no terminal e cola o resultado |
| **C** · Só prévia | ela não quer instalar nada agora | cenas como artefato HTML no próprio chat; sem MP4 |

**Caminho A**: se a skill ainda não estiver instalada, ofereça instalar:

```bash
git clone https://github.com/antonioreis/claude-animacao-narrada ~/.claude/skills/animacao-narrada
# Windows (PowerShell): git clone https://github.com/antonioreis/claude-animacao-narrada "$env:USERPROFILE\.claude\skills\animacao-narrada"
```

Sem git: baixe o .zip do repositório (botão "Code" → "Download ZIP"), extraia e renomeie a pasta para
`animacao-narrada` dentro de `~/.claude/skills/`. Instalada, a skill vale em todas as conversas futuras.

**Caminho B**: leia o `SKILL.md` e este guia pelo link do repositório. Peça para ela baixar o .zip e
extrair numa pasta fácil (ex.: Documentos). Os comandos de todas as etapas são os mesmos; ela roda e
cola a saída para você conferir. Se o app dela tiver a área de Skills, ensine a enviar o .zip lá.

**Caminho C**: monte a cena num artefato HTML com o conteúdo de `player/player.js` embutido e a
timeline estimada escrita à mão (mesmo formato de `timeline.js`). Ela vê e ajusta a animação; para
narração, render e MP4, explique que precisa do caminho A ou B.

## Etapa 1 · Conhecer a pessoa e a ideia

Pergunte, numa mensagem só e curta:
- qual sistema usa (Windows, Mac, Linux);
- se já usou terminal ou programou;
- qual história quer contar, em duas ou três frases;
- onde vai publicar (define o formato: Reels/TikTok/Shorts = 9:16; YouTube = 16:9).

## Etapa 2 · Preparar o computador

Confira cada item antes de instalar; instale um por vez e confirme que funcionou.

| Item | Conferir | Instalar |
|---|---|---|
| Python 3.10+ | `python --version` (Mac/Linux: `python3 --version`; Windows também `py --version`) | python.org (Windows: marcar "Add python.exe to PATH") · `winget install Python.Python.3.12` · Mac: `brew install python` |
| ffmpeg | `ffmpeg -version` | Windows: `winget install Gyan.FFmpeg` · Mac: `brew install ffmpeg` · Linux: `sudo apt install ffmpeg` |
| Pacotes Python | — | `python -m pip install -r requirements.txt` (na pasta da skill) |
| Navegador do render | — | `python -m playwright install chromium` (≈150 MB) |

Avise antes: o modelo do Whisper (≈480 MB) baixa sozinho na primeira transcrição, mais adiante.
Depois de instalar o Python ou o ffmpeg, o terminal precisa ser fechado e aberto de novo.

## Etapa 3 · Ver o exemplo

```bash
python scripts/alinhar.py exemplos/estilo-basico --estimar --bipes
```

Ela abre `exemplos/estilo-basico/index.html` no navegador (duplo clique). Mostre o player: tocar, mudar
de cena (`[` `]`), quadro a quadro (`,` `.`), área segura (`G`), lista de atalhos (`?`).
Marco: **ela vê uma animação com legenda sincronizada a bipes.**

## Etapa 4 · Roteiro

- Primeiro episódio: **3 cenas, 30 a 45 segundos, 80 a 110 palavras.** Pequeno o bastante para terminar
  no mesmo dia.
- Ajude a escrever no formato do roteiro (`referencias/pipeline.md`): uma cena por momento da
  história, frases curtas, uma imagem forte por cena.
- Marque 1 ou 2 cortes de câmera com ` / ` onde um detalhe merece close.

## Etapa 5 · Estilo

Apresente as decisões de `referencias/estilo.md` de forma curta (traço, cores, câmera, legenda).
Se ela não tiver preferência, ofereça o estilo básico do exemplo e deixe claro que dá para mudar
depois. Anote as escolhas no topo do `index.html`.

## Etapa 6 · Projeto e cenas

```bash
python scripts/novo_projeto.py meu-primeiro-video
# copie o roteiro para meu-primeiro-video/roteiro.txt e rode:
python scripts/alinhar.py meu-primeiro-video --estimar --bipes
```

Desenhe **uma cena por vez**. Ao fim de cada uma, ela recarrega a página e revisa no player. Ensine o
botão **Copiar ponto** (`P`): ela cola o texto copiado ao pedir uma correção, e você sabe a cena, o
tempo e a palavra exatos. Marco: **as 3 cenas aprovadas na prévia.**

## Etapa 7 · Narração

Ofereça nesta ordem (detalhes em `referencias/narracao.md`):
1. **A própria voz.** Celular serve: ambiente silencioso, celular a um palmo da boca, ler o roteiro
   inteiro de uma vez, pausa longa entre as cenas. Salve como `audio/narracao.m4a` (ou .wav/.mp3).
2. **Voz sintética local e gratuita** (ex.: Piper, Kokoro).
3. **Serviço pago**, só se ela quiser: estime o custo antes e gere um take só.

## Etapa 8 · Sincronia

```bash
python scripts/transcrever.py meu-primeiro-video
python scripts/alinhar.py meu-primeiro-video
```

Ela recarrega a prévia: agora com a voz dela. Explique que as cenas se ajustaram sozinhas porque cada
ação está presa a uma palavra. Confira as palavras "interpoladas" que o script listar.

## Etapa 9 · Som

Proponha um `som.json` simples (um ambiente de fundo e um ou dois efeitos nas pausas) e rode
`python scripts/ambiente.py meu-primeiro-video`. Ela ouve na prévia e ajusta volumes.

## Etapa 10 · Render e montagem

```bash
python scripts/render.py meu-primeiro-video --de 0 --ate 4     # teste
python scripts/render.py meu-primeiro-video --processos 2       # completo
python scripts/montar.py meu-primeiro-video
```

Avise quanto tempo leva (≈1 minuto para cada 15 segundos de vídeo com 2 processos, varia com o
computador).

## Etapa 11 · Verificação e entrega

```bash
python scripts/verificar.py meu-primeiro-video
```

Explique o relatório. Ela assiste `saida/final.mp4` do começo ao fim. Marco: **o primeiro episódio
pronto.**

## Etapa 12 · Sozinha no próximo

Resuma em uma lista curta o caminho que ela fez (roteiro → estimar → cenas → voz → transcrever →
alinhar → som → render → montar → verificar) e diga que o episódio 2 é a mesma sequência. Sugira guardar
o `index.html` do episódio 1 como base para os personagens e o cenário. Para dúvidas e erros, aponte as
issues do repositório.

## Tropeços comuns de quem está começando

| Sintoma | Solução |
|---|---|
| `python` não é reconhecido (Windows) | usar `py`, ou reinstalar marcando "Add to PATH"; fechar e abrir o terminal |
| `pip` não é reconhecido | usar `python -m pip ...` |
| `ffmpeg` não é reconhecido logo após instalar | fechar e abrir o terminal |
| erro de caminho com espaços | colocar o caminho entre aspas |
| o comando roda na pasta errada | `cd` para a pasta da skill antes (mostrar como) |
| a página abre em branco | abrir o console do navegador (F12) e copiar o erro em vermelho |
| a prévia não toca som | conferir se `audio/previa.wav` existe; rodar `alinhar.py` de novo |
