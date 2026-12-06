# Narração

## Princípios

- **Um take** com o roteiro inteiro, cenas separadas por uma pausa longa. Gerar ou gravar por cena
  muda o timbre e a energia entre trechos.
- **Desenhe antes de narrar.** Com `alinhar.py --estimar` as cenas ficam prontas e aprovadas antes de
  gastar créditos ou tempo de gravação.
- **Serviço pago**: estime o custo (caracteres × preço) e peça confirmação antes de gerar. Não regenere
  sem o usuário pedir. Baixe e guarde o arquivo original, que é insubstituível.
- **Texto da narração = texto do roteiro.** As tags entre colchetes podem diferir; as palavras não.

## Opções

| Opção | Tipo | Observações |
|---|---|---|
| Voz gravada | humana | melhor resultado; grave em WAV, ambiente silencioso, 1 take |
| [Piper](https://github.com/rhasspy/piper) | TTS local, CPU | rápido, várias línguas (inclui pt-BR); o projeto continua em OHF-Voice/piper1-gpl; confira a licença de cada voz |
| [Kokoro](https://huggingface.co/hexgrad/Kokoro-82M) | TTS local | modelo pequeno com licença Apache 2.0; vozes em várias línguas |
| [Coqui XTTS-v2](https://huggingface.co/coqui/XTTS-v2) | TTS local, GPU ajuda | clona voz a partir de amostra; licença do modelo não comercial (CPML) |
| Voz do sistema | TTS local | Windows (SAPI), macOS (`say`): útil para rascunho de ritmo |
| Serviços (ElevenLabs e outros) | TTS na nuvem, pago | vozes expressivas, tags de emoção/pausa; cobram por caractere |

Licença de voz e de modelo é parte do projeto. Antes de publicar, confirme que o uso pretendido
(comercial ou não) é permitido.

## Tags de pausa e emoção

Cada serviço tem sua sintaxe (`[pause]`, SSML `<break time="1s"/>`, etc.). O roteiro aceita qualquer texto
entre colchetes e o ignora na legenda. Para SSML, mantenha um arquivo separado só para a narração com o
mesmo texto falado.

## Arquivo

- `audio/narracao.wav` (ou mp3/m4a/flac/ogg). Os scripts decodificam com ffmpeg.
- Não normalize nem corte silêncios à mão depois do alinhamento: os tempos são medidos nesse arquivo.
- Se precisar tratar o áudio (redução de ruído, compressão), trate antes de `transcrever.py`.
