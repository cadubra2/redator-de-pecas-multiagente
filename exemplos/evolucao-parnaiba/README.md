# Exemplo de evolução: MS de preterição em concurso de professor

Caso **fictício** (`casos/ms-pretericao-parnaiba/fonte-fatos.txt`): professor aprovado em 2º lugar para uma vaga imediata, enquanto o Município contrata seis temporários para a mesma função durante a validade do concurso.

Este é o histórico real de notas do loop nesse caso, em três fases. Ele mostra a descoberta mais importante do projeto: **juiz com memória infla a nota**.

## Placar

| Versão | Fase 1: 1 juiz com memória | Fase 2: 1 juiz cego por rodada | Fase 3: 3 juízes cegos (média) |
|---|---|---|---|
| v0 | 81,5 | | |
| v1 | 93,5 | | |
| v2 | 94,5 | | |
| v3 | 99,5 | | |
| v4 | **99,5** (meta atingida) | **82,0** | |
| v5 | | 89,75 | |
| v6 | | 89,0 | |
| v7 | | 86,5 | |
| v8 | | 90,0 | |
| v9 | | 92,0 | **87,2** (85,0 / 87,0 / 89,5) |
| v10 | | | 86,2 (descartada) |
| v11 | | | 84,3 (descartada) |
| v12 | | | 84,3 (descartada) |
| v13 | | | 86,5 (empate técnico) |
| v14 | | | 84,1 (descartada) |

Os dados brutos estão em [`placar.json`](placar.json).

## O que o placar ensinou

1. **Juiz com memória infla a nota.** Na fase 1, o mesmo agente julgou todas as rodadas. Ele via o que tinha pedido, via que o Redator obedecera e premiava a obediência: em quatro rodadas a nota foi de 81,5 a 99,5. A **mesma v4**, avaliada por um juiz novo, sem histórico, levou **82,0**. A diferença de 17,5 pontos é viés de avaliação, e não qualidade da peça.
2. **Um juiz cego sozinho oscila.** Na fase 2, as notas subiram e desceram (89,0 → 86,5 → 90,0) sem mudança grande no texto. Cada juiz tem o seu gosto, e uma nota isolada mistura a qualidade da peça com o humor do avaliador.
3. **Três juízes cegos, com média, dão uma régua estável.** Na fase 3, cada versão foi avaliada por três agentes independentes, cada um numa conversa nova. A diferença entre o juiz mais duro e o mais generoso ficou entre 2,5 e 4,5 pontos, e a média passou a servir para comparar versões.
4. **Há um teto perto de 87 a 90.** Cinco polimentos depois da v9 não a superaram com folga. Num segundo caso, real e não incluído aqui, a melhor versão chegou a 90,2 de média. Passado o platô, mexer mais no texto troca um defeito por outro.
5. **Versão pior se descarta.** Como a média às vezes cai, o loop guarda sempre a melhor versão e a próxima rodada parte dela, e não da última.
6. **Correção pedida por um juiz só é sugestão.** A v10 aplicou um argumento que apenas um dos três juízes pedira, apoiado num dispositivo já declarado inconstitucional, e a média caiu. Desde então, a lista de correções começa pelos defeitos apontados por pelo menos dois juízes (o **consenso**), e os de um juiz só entram com cautela.

## Arquivos

| Arquivo | O que é |
|---|---|
| [`v0.md`](v0.md) | Primeira versão escrita com a skill (81,5 no juiz com memória) |
| [`v9.md`](v9.md) | Melhor versão na régua dos 3 juízes cegos (87,2) |
| [`nota-juiz-1-v9.md`](nota-juiz-1-v9.md) | Avaliação completa de um dos três juízes cegos da v9 |
| [`consenso-v9.md`](consenso-v9.md) | Os defeitos apontados por pelo menos dois juízes, que viraram a lista da rodada seguinte |
| [`placar.json`](placar.json) | Todas as notas, por fase |

Na versão pública, os julgados que as peças citavam (pesquisados numa ferramenta de jurisprudência) foram trocados por marcas `[[ JURISPRUDÊNCIA ]]`, exceto a tese do Tema 784 do STF. As notas se referem ao texto avaliado, que tinha os julgados. A v9 também acusa alertas de negrito no `verificar.py` atual, porque a regra do negrito que se lê sozinho entrou na skill depois que ela foi escrita.
