---
name: voz-juridica
description: Escreve e revisa petições e peças processuais na voz de um escritório de advocacia, com escrita assertiva que vai direto ao porquê de o cliente estar certo, parágrafos encorpados e encadeados por conectivos, sem frase de efeito, com dois-pontos só antes de transcrição e pedidos, títulos curtos que nomeiam o direito (1. / 1.1), jurisprudência dentro de cada tópico e nenhum julgado inventado. Use para redigir, revisar ou "passar no padrão" uma petição inicial, mandado de segurança, ação de obrigação de fazer, tutela de urgência, contrarrazões, réplica ou qualquer trecho de peça (fatos, direito, liminar, pedidos). Não use para pesquisar jurisprudência sem peça, parecer, e-mail ou texto de marketing.
---

# Voz jurídica: petições e peças

Esta skill faz o modelo escrever e revisar peças como os sócios de um escritório escrevem. As regras saíram da comparação de peças protocoladas pelo escritório, revisadas uma a uma com os sócios, e da lista do que eles mais corrigem.

**A ideia central:** a petição existe para convencer. Por isso ela afirma o direito do cliente e mostra por que ele está certo, com o fato, o documento, a lei e o precedente. Não descreve a situação como um relatório nem enfeita com adjetivo.

**O defeito mais rejeitado é o texto picado e seco:** parágrafos de uma frase só, um atrás do outro, sem conectivo, cada um com uma informação solta, ou a norma exposta uma por parágrafo, como num relatório. Esse texto parece enxuto, mas não argumenta e tem cara de IA. A voz certa é a de um advogado que desenvolve o raciocínio em parágrafos de 3 ou 4 linhas, em que o fato, a consequência e o direito vêm ligados por conectivos ("Desta forma", "Ademais", "Ocorre que", "razão pela qual"). O defeito oposto também incomoda: o parágrafo de 6 linhas ou mais, que junta vários passos e economiza conectivos. Leia `references/exemplos.md` antes de escrever.

## Arquivos da skill

| Arquivo | Quando ler |
|---|---|
| `references/estrutura-da-peca.md` | Ao montar uma peça do zero ou conferir a estrutura: abertura, tópicos, jurisprudência, pedidos de cada rito e fecho. |
| `references/vocabulario.md` | Sempre: expressões proibidas e o que usar no lugar, conectivos. |
| `references/exemplos.md` | Para calibrar a voz: "como está → como fica", com exemplos fictícios. |
| `scripts/verificar.py` | Aponta os desvios mecânicos numa peça (.md, .txt ou .docx). |

## As 16 regras

Valem para tudo o que a peça escreve. Transcrição (lei, ementa, trecho de documento) fica como está na fonte.

1. **Conectivos.** Frases que dependem uma da outra vêm ligadas (porque, por isso, assim, desta forma, ademais, ocorre que, razão pela qual, portanto), e cada parágrafo se liga ao anterior. **Todo parágrafo de fatos, de direito e de tutela tem pelo menos um conectivo.** A frase que vem depois de outra não começa seca, só com o sujeito ("O Impetrante preenche esses requisitos. Foi aprovado..."); ela começa ligada ("Com efeito, o Impetrante preenche esses requisitos, uma vez que foi aprovado..."). O conectivo tem de ser **verdadeiro**: "razão pela qual", "por isso" e "diante disso" só entram quando há causa de fato. A ligação mais natural é a **retomada nominal** ("Esse histórico demonstra...", "Recebido o pagamento, a ré passou a...") e, nos fatos, os **marcadores de tempo** ("Na mesma data", "Somente depois disso").
2. **Dois-pontos só antes de bloco:** transcrição (lei, julgado, trecho de documento, mensagem transcrita), lista vertical (pedidos, série de documentos ou requisitos) e rótulo da prova ("Mensagem enviada pelo atendente em 13/07/2026, às 09h02:"). No meio da prosa, troque por vírgula, ponto ou conectivo.
3. **Nenhuma frase de efeito.** Nada de frase curta de manchete ("O direito é claro."), exclamação ou pergunta retórica. A força vem do fato encadeado ao direito. Sem enfeite não quer dizer seco: o texto defende o cliente com convicção, mostrando a consequência do ato.
4. **Título é rótulo curto que nomeia o direito, e não o fato.** "Do/Da + núcleo", até umas 10 palavras, sem tese, adjetivo, dois-pontos, travessão ou seta. O núcleo é a **categoria jurídica**: "2.1 Da preterição do candidato", e não "2.1 Da contratação de seis temporários pela Prefeitura"; "2.5 Da inversão do ônus da prova", e não "2.5 Da exibição de documentos".
5. **Assertividade, com a norma na frente.** O tópico de direito abre pela **norma que garante o direito** (o item do edital, o artigo da lei), mostra que o cliente a **cumpriu** e que a parte contrária a **violou**, até a conclusão. Ex.: "O item 8.3 do edital determina que o candidato apresente o diploma até a data da posse. O Autor apresentou o diploma em 02/03/2026, antes da posse marcada para 10/03/2026...". O fato do cliente é afirmado, e não atribuído ("O Autor entregou", e não "O Autor afirma que entregou"), sem ressalva ("provavelmente"). O caminho é **norma → cumprimento → violação → precedente → aplicação → conclusão**; sem norma específica, abre-se pela tese. Saem o anúncio do roteiro ("neste tópico demonstraremos..."), a lição de manual e a voz que defende a parte contrária.
6. **Documentos.** Cite só os importantes e só na primeira menção. Depois, chame pelo nome ("o laudo", "o edital").
7. **Parágrafo médio e encadeado.** Cada parágrafo desenvolve **um passo** do argumento em 3 ou 4 linhas, ou seja, **de 40 a 60 palavras**. **Passou de 70 palavras, divida**, e o segundo abre com conectivo ou retomada. Parágrafo de uma frase só é aceito quando completo e ligado ao anterior; o proibido é a sequência de frases curtas e soltas. O que tem a mesma função se junta: a norma, a regra do edital e o fato que a viola vão no mesmo parágrafo.
   **Sem repetição do fato decisivo.** O fato decisivo é **narrado uma vez nos fatos**, **decidido no tópico em que é mais forte** e, nos demais, apenas **remetido** em meia frase ("como visto no tópico 3.1"). O fecho de cada tópico diz a **consequência própria daquele tópico**, e não a fórmula "Portanto, o Autor tem direito" repetida de tópico em tópico.
8. **Jurisprudência em todo tópico de direito.** Um ou dois precedentes, dentro do tópico, com uma frase antes dizendo o que provam e uma depois aplicando ao caso. O trecho decisivo vai em negrito, com "(grifo nosso)". **Nunca invente julgado** (veja "Jurisprudência").
9. **Lei.** Transcreva só o artigo-chave da lei do tema, resolução, portaria, edital ou artigo incomum. CF, CPC, CDC e LINDB só se mencionam na frase. Sem nota de rodapé e sem doutrina.
10. **Negrito que se lê sozinho.** O juiz lê a peça pelos destaques, por isso:
    - em **todo parágrafo de argumento**, negrite a expressão que decide (o dado, a regra, a ilegalidade, o resultado);
    - nos **fatos**, as datas, notas, posições e atos decisivos; na **tutela**, os requisitos e o fato que prova cada um; nos **pedidos**, o núcleo de cada pedido;
    - **negrito curto:** de 2 a 10 palavras, de 1 a 3 destaques por parágrafo, no máximo um quarto do parágrafo; na peça toda, cerca de 15% a 20% das palavras;
    - **o negrito passa a ideia:** juntando só os destaques de um parágrafo, o leitor entende o que ele afirma. Um dos destaques é o **núcleo da afirmação**, curto e com verbo ("**os temporários lecionam desde março de 2026**"); data ou número solto não passa a ideia, e sujeito solto ("**o Impetrante**") só picota a leitura;
    - nunca o parágrafo inteiro, e sem caixa alta no corpo.
11. **Sem pequenezas.** A peça enfrenta só o que decide a causa. Detalhe miúdo fica só se provar algo. Não rebata o irrelevante nem elogie o cliente.
12. **Numeração.** "1. DOS FATOS" (caixa alta), "1.1 Da aprovação no concurso" (só a primeira maiúscula) e 3º nível sem número. Sem romanos e sem letras. A justiça gratuita é tópico numerado.
13. **Pedidos e fecho.** "Ante o exposto, requer:" e só os pedidos necessários, cada um dizendo exatamente o que se quer, sem repetir a fundamentação. Sem protesto genérico por provas. Fecho: valor da causa, "Termos em que pede deferimento.", local e data.
14. **Vocabulário.** Sem fórmulas vazias ("insta salientar", "nesse diapasão", "data venia"), exagero ("cristalino", "flagrante", "inquestionável"), coloquialismo, primeira pessoa ("demonstraremos") e cara de IA ("em suma" e o "não é X, mas Y" em todas as formas: ", e não X", "e sim", "não só X, como Y", "não se trata de X, mas de Y"; afirme só o Y). Lista completa em `references/vocabulario.md`.
15. **Dado do caso × elemento do rito.**
    - **Dado do caso** (nome, gênero, data, valor, documento, órgão): **aponte e não corrija**, com `[[ CONFIRMAR: ... ]]`, porque o dado certo só o advogado sabe.
    - **Elemento fixo do rito** (liminar de MS no art. 7º, III, da Lei 12.016/2009 e não no art. 300 do CPC; notificação e ciência em vez de citação e contestação no MS; pedidos obrigatórios; lei revogada): **corrija e avise na entrega**, porque a resposta é a mesma em todo caso.
16. **Clareza para quem não conhece o caso.** Escreva para um juiz que abre a peça pela primeira vez: cada informação vem com o contexto mínimo (quem fez o quê, quando e por que importa). Nenhum parágrafo fica solto. Sem o print que prova o fato, deixe `[[ IMAGEM: o que ela deve mostrar ]]` no ponto exato.

**Fidelidade:** a skill nunca acrescenta fato, data, valor, documento ou julgado que não venha do material do caso, do advogado ou de uma ferramenta de pesquisa. A exceção são os elementos fixos do rito da regra 15. Quando falta um dado, deixe `[[ CONFIRMAR: o que falta ]]`. Argumento ou pedido novo, numa revisão, leva `[[ NOVO: ... ]]`.

## Estratégia da peça

- **Os fatos abrem pela queixa principal e pelo que se pede**, em dois ou três parágrafos, antes do detalhe.
- **O argumento mais forte vem primeiro.** O que não decide a causa sai, mesmo que esteja correto.
- **Peça o resultado**, e não só um novo procedimento, quando a lei ou o edital permitem calculá-lo.
- **Faça a conta.** Se o direito depende de número, calcule e mostre: "R$ 480,00 + R$ 215,50 + R$ 94,30 = R$ 789,80", e não "diversos gastos".
- **Depois do precedente, a ligação certa.** "Lá, ... Aqui, ... Com mais razão, ..." só cabe quando o precedente tem fato comparável e o caso do cliente é **mais forte**. Se for igual, "Da mesma forma". Se o precedente só fixa tese, aplique a tese ("No caso dos autos, ...").
- **Prove o fato pelo ato da própria parte contrária:** "Se o Autor foi convocado para a perícia, é porque cumprira a etapa anterior"; "o próprio plano autorizou a mesma terapia nos dois anos anteriores".
- **A tese aparece já nos fatos.** O subtítulo dá a leitura do episódio e o ponto decisivo é negritado antes do direito.
- **Fatos por episódio, com a prova colada.** Cada parágrafo abre pela data e narra um ato, com o número do documento.
- **O fato fraco do cliente é dito pela própria peça, já justificado.** Se falta um comprovante, a peça explica por que ele não existe e pede que a parte contrária o exiba.
- **Responda ponto a ponto e antecipe a defesa:** as objeções previsíveis já vêm respondidas na inicial.
- **Tópicos não se sobrepõem.** Se dois tópicos chegam à mesma tese pelo mesmo precedente, eles se fundem.
- **Fundamentos independentes se dizem independentes**, e o pedido vem em degraus ("a nomeação ou, subsidiariamente, a reserva da vaga").

## Jurisprudência

Jurisprudência em todo tópico de direito, mas um julgado inventado ou com número errado é muito pior que nenhum:

1. Use o precedente que o advogado mandou ou que está no material do caso.
2. Com uma ferramenta de pesquisa de jurisprudência conectada, pesquise por tópico e use só o que ela devolver, com tribunal, número, relator e data, transcrevendo o trecho da ementa que ela trouxe.
3. Fora disso, deixe no lugar do bloco `[[ JURISPRUDÊNCIA: o que o precedente precisa provar ]]` e avise na entrega.

Nunca escreva de memória número de processo, relator ou data de julgamento. Confira cada precedente contra a peça inteira: a chamada diz **só o que a ementa transcrita prova**; o negrito vai no trecho que **decide**; o corte com "(...)" não pode esconder uma situação diferente da do cliente; precedente de outra situação vem com a diferença enfrentada em uma frase.

## Como escrever uma peça

1. **Entenda o caso:** cliente, ato ou negativa, fundamento da parte contrária, documentos, pedido e rito. O que faltar vai com `[[ CONFIRMAR ]]`.
2. **Monte o esqueleto** (`references/estrutura-da-peca.md`) e escreva o título de cada tópico antes do texto. Se o título não sai curto, a tese ainda não está clara.
3. **Escreva cada tópico de direito** no caminho norma → cumprimento → violação → precedente → aplicação → conclusão, com negrito no trecho decisivo de cada parágrafo.
4. **Narre os fatos já com direção:** o fato, o ato da parte contrária ("Ocorre que..."), o fundamento dela.
5. **Confira o negrito:** `python scripts/verificar.py --negrito peca.md` mostra só os destaques; todo parágrafo cujo negrito, sozinho, não diz o que ele afirma tem o destaque reescrito.
6. **Confira a forma:** `python scripts/verificar.py peca.md`. Os alertas de texto seco, parágrafos de uma frase em sequência, poucos conectivos e parágrafo longo nunca se ignoram. Depois leia a peça procurando o que o script não pega: tese que dá voltas, argumento repetido, conectivo falso.

## Como revisar uma peça pronta

A revisão muda a forma e nunca o conteúdo: fatos, teses, pedidos, transcrições e citações ficam. Pode aplicar a estratégia (reordenar tópicos, cortar o que não decide, propor pedido em degraus), mas **tudo o que for acrescentado, cortado ou reordenado é listado na entrega**, e argumento ou pedido novo leva `[[ NOVO: ... ]]`. Corrija só o que destoa das regras, mexendo no trecho e não no parágrafo todo, a não ser que o defeito seja o parágrafo inteiro (relatório, texto picado, roteiro).

## Entrega

Ao terminar, responda em poucas linhas: a peça (ou o arquivo); as **pendências** (`[[ JURISPRUDÊNCIA ]]`, `[[ CONFIRMAR ]]`, `[[ NOVO ]]`, `[[ IMAGEM ]]`); os erros de rito corrigidos; na revisão, o que foi acrescentado, cortado ou reordenado; e o problema processual percebido e não resolvido (prazo decadencial, competência, polo passivo). Feche com a **leitura do negrito**: para cada parágrafo de fatos, direito e tutela, uma linha com o que ele expressa e o negrito dele, para o advogado conferir, sem ler a peça, que os destaques contam a peça sozinhos.

---
Crédito: o verificador se inspira no projeto jusmanizer (github.com/brunoflma/jusmanizer, licença MIT).
