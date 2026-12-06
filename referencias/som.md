# Som

## Ambiente sintetizado (`ambiente.py`)

Todo o som de fundo é gerado com numpy a partir de `som.json`. Nada para baixar, nada com licença de
terceiros, e cada efeito fica preso a uma palavra: se a narração mudar, o som acompanha.

```json
{
 "camadas": [
  {"tipo": "ruido", "de": "inicio", "ate": "fim", "volume": 0.035, "cor": "marrom", "passa_baixa": 400},
  {"tipo": "vento", "de": "s2", "ate": "s3", "volume": 0.06, "fade": 1.0}
 ],
 "eventos": [
  {"tipo": "passo", "em": "s2:descia", "repetir": 10, "intervalo": 0.38, "volume": 0.25},
  {"tipo": "batida", "em": "s3:fechada", "atraso": 0.05, "volume": 0.5}
 ]
}
```

| Camadas (contínuas) | Parâmetros |
|---|---|
| `ruido` | `cor` branco/rosa/marrom, `passa_baixa`, `passa_alta` (Hz) |
| `vento` | ruído rosa filtrado com modulação lenta |
| `chiado` | ruído de rádio (banda 1,8–6,5 kHz) |
| `zumbido` | `freq` (padrão 60) com harmônicos: máquina, transformador |
| `grave` | `freq` (padrão 41): tensão, presença |

| Eventos (pontuais) | Parâmetros |
|---|---|
| `batida` | pancada grave (porta, impacto) |
| `passo` | ruído curto filtrado; use `repetir` + `intervalo` |
| `bipe` | `freq` |
| `sino` | `freq` (padrão 660) |
| `estalo` | `dur`: crepitar elétrico |

Todos têm `volume`; camadas têm `fade` (s). Referências de tempo: número, `inicio`, `fim`, `s2`,
`s2:fim`, `s2:palavra`, `s2:palavra:fim`, `s2:palavra#2`, mais `atraso` (s, pode ser negativo).

Para outros sons, acrescente um tipo em `camada()` ou `evento()`: são funções curtas que devolvem um
array numpy em 48 kHz.

## Onde pôr os efeitos

- Efeitos fortes caem nas **pausas** da fala (fim de palavra + 0,05 s), não em cima dela.
- Ambiente contínuo baixo (0,03–0,08) dá corpo sem disputar com a voz.
- Mudança de ambiente marca mudança de lugar ou de clima: entre na troca de cena.

## Mixagem (`montar.py`, e a mesma na prévia)

- narração deslocada pelo respiro inicial (`adelay`);
- ambiente × 0,55 (`--volume-ambiente`);
- `amix normalize=0` (o volume que você definiu é o que sai) e `alimiter` em 0,95;
- AAC 192 kbps, 48 kHz estéreo.

## Música e efeitos gravados

Música e efeitos de bancos de som só com licença que permita o uso (e atribuição, se exigida). Para
mixar, acrescente a entrada no `montar.py` como mais uma faixa do `amix`.
