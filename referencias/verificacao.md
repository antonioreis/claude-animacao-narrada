# Verificação final

Obrigatória antes de entregar. `verificar.py` transcreve o áudio do **vídeo pronto** e compara com o
roteiro:

```
roteiro 35 palavras | ouvidas 41 | iguais na ordem 34 (97.1%)
últimas ouvidas: volto já. Legendas pela comunidade de Amara .org
fim da fala 23.02 s | fim do vídeo 24.30 s | folga 1.28 s
  replace: ['lu'] → ['luz']
provável texto inventado pelo Whisper (não está no áudio): ['legendas pela comunidade']
OK
```

## O que olhar

- **% de palavras iguais**: abaixo de 95% indica palavra cortada, trecho repetido ou narração diferente
  do roteiro. Acima disso, as diferenças costumam ser do Whisper (acento, número, nome próprio).
- **Diferenças listadas**: `delete` (palavra do roteiro não ouvida) é o caso grave: confira no player se
  ela foi cortada numa troca de cena.
- **Folga**: a última palavra precisa terminar antes do fim do vídeo (padrão ≥ 0,3 s). Folga zero
  significa fala cortada.
- **Texto inventado**: frases como "Legendas pela comunidade Amara.org" aparecem em trechos de chiado,
  música ou silêncio. O script não conta essas palavras no fim da fala.

## Conferência visual

Além do áudio, abra o MP4 e veja:
- início (respiro antes da primeira palavra) e fim (imagem se mantém depois da última);
- uma troca de cena no meio da pausa, sem palavra cortada;
- legenda dentro da área visível e sincronizada.
