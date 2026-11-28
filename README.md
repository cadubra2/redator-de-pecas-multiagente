# Redator de peças multiagente

Sistema de agentes de IA que redige petições na voz de um escritório de advocacia: uma skill com as regras de estilo, um loop Redator → Revisor ⇄ Crítico e a avaliação de cada versão por três juízes cegos independentes.

> Versão de portfólio de um sistema desenvolvido para um escritório de advocacia. Todos os dados, nomes e números aqui são fictícios.

## O problema

Peça escrita por LLM tem cara de LLM: parágrafos de uma frase, sem conectivo, tom de relatório, adjetivo no lugar do argumento e, no pior caso, julgado inventado. Os sócios do escritório reescreviam quase tudo. E faltava um jeito confiável de saber se uma versão nova estava mesmo melhor, porque a nota que o próprio modelo dava subia a cada rodada.

## A solução

- **Skill com a voz do escritório** ([`skill/SKILL.md`](skill/SKILL.md)): 16 regras extraídas de peças revisadas com os sócios, como parágrafo encorpado de 40 a 60 palavras ligado por conectivo verdadeiro, negrito que se lê sozinho, título que nomeia o direito (e não o fato), norma antes do cumprimento, dois-pontos só antes de bloco, jurisprudência dentro de cada tópico e **nenhum julgado inventado** (o que falta vira `[[ JURISPRUDÊNCIA ]]`).
- **Verificador por código** ([`skill/scripts/verificar.py`](skill/scripts/verificar.py)): aponta mais de 30 desvios mecânicos (texto picado, parágrafo longo, poucos conectivos, "não é X, mas Y", dois-pontos na prosa, negrito escasso ou excessivo, protesto genérico, lei revogada...).
- **Loop de papéis** ([`papeis/`](papeis/)): Redator escreve, Revisor ajusta a forma, Crítico aprova ou devolve até 10 correções, três Juízes cegos dão nota.
- **Rubrica de 100 pontos** ([`rubrica/rubrica.md`](rubrica/rubrica.md)): voz, força, estratégia, forma, jurisprudência, fidelidade e concisão, com escala que diz o que é protocolável.
- **Juízes cegos e consenso:** cada juiz avalia numa conversa nova, sem histórico. A nota é a média dos três, e a lista de correções da rodada seguinte começa pelos defeitos que pelo menos dois juízes apontaram.
- **Orquestrador para qualquer LLM** ([`orquestrador/`](orquestrador/)): OpenAI, Anthropic ou qualquer modelo por linha de comando (Ollama, llama.cpp...), com um provedor diferente por papel, e um modo simulado que roda sem chave.

## A descoberta: juiz com memória infla a nota

O caso de exemplo ([`exemplos/evolucao-parnaiba/`](exemplos/evolucao-parnaiba/)) mostra o histórico real de notas de uma peça:

| Versão | 1 juiz com memória | 1 juiz cego por rodada | 3 juízes cegos (média) |
|---|---|---|---|
| v0 | 81,5 | | |
| v3 | 99,5 | | |
| v4 | **99,5** | **82,0** | |
| v9 | | 92,0 | **87,2** |
| v10 a v14 | | | 84,1 a 86,5 (descartadas) |

- **O mesmo texto (v4) levou 99,5 de um juiz que acompanhou as rodadas e 82,0 de um juiz novo.** O juiz com memória premiava a obediência às correções que ele mesmo tinha pedido.
- **Um juiz cego sozinho oscila** cerca de 3 pontos sem mudança relevante no texto.
- **Três juízes cegos com média** formam uma régua estável (diferença de 2,5 a 4,5 pontos entre eles), e o **teto prático ficou perto de 87 a 90**: depois do platô, mais polimento troca um defeito por outro. Por isso o loop guarda a melhor versão e descarta a que piora.

## Arquitetura

```mermaid
flowchart TD
    F[fontes do caso] --> R[Redator<br/>skill + fontes + melhor versão + consenso]
    R --> V{verificar.py<br/>alertas mecânicos}
    V -- alertas --> RV[Revisor<br/>muda a forma, nunca o conteúdo]
    RV --> V
    V -- ok --> C{Crítico<br/>APROVADO ou CORRIGIR}
    C -- CORRIGIR, até 3x --> RV2[Revisor aplica as correções]
    RV2 --> C
    C -- APROVADO --> J1[Juiz cego 1]
    C -- APROVADO --> J2[Juiz cego 2]
    C -- APROVADO --> J3[Juiz cego 3]
    J1 --> M[média + consenso<br/>defeito apontado por 2 ou mais juízes]
    J2 --> M
    J3 --> M
    M --> D{melhor versão?}
    D -- sim --> B[nova referência]
    D -- não --> X[descarta e volta à melhor]
    B --> P{meta 2x seguidas, platô<br/>ou limite de rodadas?}
    X --> P
    P -- não --> R
    P -- sim --> FIM[melhor.md + placar.json]
```

Decisões técnicas importantes:

- **Contexto isolado para o juiz.** O juiz recebe só a rubrica, a skill, as fontes e a peça. Notas antigas, versões anteriores e listas de mudanças ficam de fora, porque contaminam o julgamento.
- **Três juízes, média e consenso.** A média reduz o ruído de um avaliador só. O consenso evita que o Redator persiga o gosto de um juiz isolado: na v10 do exemplo, aplicar um argumento pedido por um juiz só derrubou a média.
- **A soma dos critérios manda.** Se o juiz declara uma nota que não bate com a soma dos critérios, o orquestrador usa a soma e registra a diferença (aconteceu de verdade com um dos juízes da v9: declarou 87, os critérios somavam 86,5).
- **Melhor versão, e não última versão.** Cada rodada parte da versão com maior média; versão pior é descartada.
- **Fidelidade acima da nota.** Nenhum papel pode acrescentar fato, valor ou julgado que não esteja nas fontes. O que falta vira marca (`[[ CONFIRMAR ]]`, `[[ JURISPRUDÊNCIA ]]`, `[[ NOVO ]]`) para o advogado decidir: humano no circuito.
- **Código onde dá, LLM onde precisa.** Os desvios mecânicos são pegos pelo verificador, de graça e sem variação. O LLM fica com o que exige julgamento: força do argumento, estratégia, conectivo falso, repetição.

## Estrutura

```
skill/
  SKILL.md                    as 16 regras, a estratégia da peça e o protocolo de jurisprudência
  references/                 estrutura da peça, vocabulário proibido e exemplos "como está → como fica"
  scripts/verificar.py        verificador de estilo por código
papeis/                       briefings do Redator, do Revisor, do Crítico e do Juiz cego
rubrica/rubrica.md            régua de 100 pontos (A a G) e regras de decisão do loop
casos/
  ms-pretericao-parnaiba/     mandado de segurança por preterição em concurso (fictício)
  plano-de-saude-home-care/   ação contra plano de saúde por negativa de home care (fictício)
exemplos/evolucao-parnaiba/   versões, notas reais, consenso e placar das três fases
orquestrador/                 o loop (Python, só biblioteca padrão)
respostas_gravadas/           respostas do modo simulado
testes/                       testes automatizados
```

## Stack

- Python 3.10+ (só biblioteca padrão no modo simulado)
- LLMs: OpenAI, Anthropic ou qualquer modelo via linha de comando, configuráveis por papel
- Execução paralela dos juízes (`concurrent.futures`)
- unittest

## Como rodar

```bash
git clone https://github.com/cadubra2/redator-de-pecas-multiagente.git
cd redator-de-pecas-multiagente

# modo simulado: sem chave e sem instalar nada (reproduz duas rodadas do caso de exemplo)
python -X utf8 -m orquestrador
```

Saída esperada (resumida):

```
[rodada 1]
  redator: v1 escrita (1755 palavras)
  verificador (1): 13 alerta(s), 11 bloqueante(s)
  crítico (1): CORRIGIR 3 correção(ões)
  crítico (2): APROVADO 0 correção(ões)
  juízes cegos: [81.5, 80.0, 83.0] | média 81.5 | consenso: 4 defeito(s)
[rodada 2]
  redator: v2 escrita (1632 palavras)
  crítico (1): APROVADO 0 correção(ões)
  juiz 2: declarou 87.0, mas os critérios somam 86.5 (vale a soma)
  juízes cegos: [85.0, 86.5, 89.5] | média 87.0 | consenso: 9 defeito(s)
fim: limite de 2 rodadas. Melhor versão: v2 (média 87.0).
```

As versões, as notas de cada juiz, o consenso de cada rodada e o `placar.json` ficam em `execucoes/<caso>/`. No modo simulado, os textos são as versões gravadas do exemplo (v0 e v9), então o Revisor devolve o texto como recebeu. As notas da rodada 2 são as reais dos três juízes cegos da v9; as da rodada 1 são ilustrativas, montadas a partir da avaliação real da v0.

**Só o verificador:**

```bash
python -X utf8 skill/scripts/verificar.py exemplos/evolucao-parnaiba/v9.md
python -X utf8 skill/scripts/verificar.py --negrito exemplos/evolucao-parnaiba/v9.md   # só os destaques de cada parágrafo
```

## Como orquestrar o loop com qualquer LLM

**1. Com o orquestrador (OpenAI, Anthropic ou um comando qualquer):**

```bash
cp .env.example .env                       # escolha o provedor e preencha a chave
pip install anthropic                      # ou: pip install openai
python -X utf8 -m orquestrador --caso casos/plano-de-saude-home-care --rodadas 6 --meta 90 --paciencia 2
```

- `LLM_PROVEDOR=openai | anthropic | comando` vale para todos os papéis; `LLM_PROVEDOR_REDATOR`, `LLM_PROVEDOR_REVISOR`, `LLM_PROVEDOR_CRITICO` e `LLM_PROVEDOR_JUIZ` trocam o provedor de um papel. Juízes de outro fornecedor que o Redator ajudam a evitar que o modelo "goste do próprio texto".
- `LLM_PROVEDOR=comando` com `LLM_COMANDO="ollama run llama3.1"` usa qualquer modelo local ou CLI: o prompt vai pela entrada padrão e a resposta sai na saída padrão.
- Para um caso novo, crie uma pasta em `casos/` com os fatos em `.txt` (e os precedentes que o advogado já separou, se houver).

**2. À mão, em qualquer chat de LLM.** O protocolo não depende do código:

1. **Redator:** numa conversa, cole `papeis/redator.md`, a skill (`skill/SKILL.md` e `skill/references/`) e as fontes do caso. Peça a v1.
2. **Verificador:** rode `verificar.py` na v1 e mande os alertas para o **Revisor** (outra conversa, com `papeis/revisor.md` e a skill).
3. **Crítico:** em outra conversa, com `papeis/critico.md`, a skill, as fontes e a versão revisada. Se vier `CORRIGIR`, leve as correções ao Revisor; no máximo três idas e voltas.
4. **Três juízes cegos:** abra **três conversas novas** e, em cada uma, cole só `papeis/juiz-cego.md`, a rubrica, a skill, as fontes e a peça. Nunca reaproveite a conversa de um juiz para a versão seguinte: é isso que mantém a nota honesta.
5. **Consenso:** junte os defeitos que pelo menos dois juízes apontaram (mesmo trecho, ainda que com outras palavras). Eles vão primeiro para o Redator, na rodada seguinte, junto com a melhor versão até agora.
6. **Pare** quando a média passar da meta em duas rodadas seguidas, quando duas rodadas não superarem a melhor versão, ou no limite de rodadas. Entregue a melhor versão, e não a última.

## Testes

```bash
python -X utf8 -m unittest discover -s testes -v
```

Os testes cobrem o agrupamento de defeitos em consenso, o verificador (texto picado e "não é X, mas Y"), o loop simulado de ponta a ponta (notas, melhor versão, correção da soma dos critérios e arquivos gerados) e os critérios de parada (meta atingida duas vezes e platô com descarte da versão pior).

## Resultados no projeto original

- Uma peça real reescrita pelo loop chegou a **90,2** de média dos três juízes cegos, a primeira na faixa "protocolável como está" da rubrica; o caso fictício do exemplo estabilizou em **87,2**.
- Num lote de 8 peças antigas reescritas por revisores com a skill e conferidas por dois críticos, todas foram aprovadas em 2 ou 3 rodadas, e as falhas encontradas no caminho viraram regras novas da skill (repetição do fato decisivo, conectivo de causa falso, variantes do "não X, mas Y", "Lá... Aqui... Com mais razão" só quando o caso do cliente é mais forte).
- A troca do juiz com memória por três juízes cegos derrubou uma nota inflada de 99,5 para a faixa real de 82 a 87, o que mudou a decisão sobre quando a skill estava boa.

## Autor

**Carlos Eduardo Brandão Benedito**: [github.com/cadubra2](https://github.com/cadubra2)

## Licença

[MIT](LICENSE). O verificador se inspira no projeto [jusmanizer](https://github.com/brunoflma/jusmanizer) (MIT).
