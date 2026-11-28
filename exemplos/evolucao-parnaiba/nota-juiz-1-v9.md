> Exemplo real do loop. Na versão pública, os julgados que a peça citava (pesquisados numa ferramenta de jurisprudência) foram trocados por marcas `[[ JURISPRUDÊNCIA ]]` e os nomes de relatores foram retirados; números de parágrafo, trechos e notas se referem ao texto avaliado.

# Nota do juiz cego 1 sobre a v9 (exemplo real, com julgados omitidos)

Caso: MS de preterição em concurso de professor de Parnaíba (fictício). Fonte: `casos/ms-pretericao-parnaiba/fonte-fatos.txt`. Régua de 100 pontos do `rubrica/rubrica.md`.

Observações de método:
- Os julgados não foram pesquisados de novo na ferramenta de pesquisa de jurisprudência, por ordem expressa ("não acrescente outros nem pesquise"). Por isso, a existência deles não foi descontada. Conferi só se a chamada diz o que o trecho transcrito prova e se o corte com "(...)" esconde algo contra a tese.
- O `verificar.py` não deu nenhum alerta. Ficaram 8 marcas `[[ ... ]]` (P004, P009, P010, P023, P030, P033, P038, P040).

## Notas por critério

| Critério | Peso | Nota |
|---|---|---|
| A. Voz encorpada e encadeada | 20 | 17,5 |
| B. Força e assertividade | 20 | 17,0 |
| C. Estratégia | 15 | 12,5 |
| D. Regras de forma | 15 | 14,0 |
| E. Jurisprudência | 10 | 7,5 |
| F. Fidelidade | 15 | 12,5 |
| G. Concisão sem repetição | 5 | 4,0 |
| **Total** | **100** | **85,0** |

**Veredito: 85, "bom, com ajustes pontuais".** A peça está bem construída. Os fatos abrem pela queixa, o tópico principal abre pela tese, o contraste com o TJPI está bem usado, a tempestividade é enfrentada antes que a defesa a alegue e o pedido vem em degraus. Mesmo assim, os sócios não a protocolariam sem mexer. Há um fato deduzido que a fonte não traz, a liminar admite contra o cliente uma tese de direito escrita de memória, falta enfrentar a objeção mais comum contra liminar de nomeação e o requisito da vaga do Tema 784 está apoiado num pedido de exibição frágil.

## Defeitos, do mais grave ao menos grave

### 1. Fato deduzido sem apoio na fonte (F, −2,0)
- **Trecho:** "Em 10/03/2026, depois do início dos contratos temporários, o Impetrante protocolou…" (P021)
- **Problema:** a fonte diz só que os contratados "começaram a trabalhar em março de 2026". Nada prova que o exercício começou antes do dia 10. A peça transforma uma inferência em fato.
- **Correção:** "Em 10/03/2026, o Impetrante protocolou na Secretaria Municipal de Educação requerimento de nomeação no cargo (protocolo nº 2026/0458, doc. 07) [[ CONFIRMAR: se os temporários já estavam em exercício nessa data ]]."

### 2. Liminar admite contra o cliente uma tese escrita de memória (B e E, −2,5)
- **Trecho:** "que não será recomposta depois, uma vez que a nomeação tardia por decisão judicial não gera pagamento retroativo" (P059)
- **Problema:** (a) a frase afirma uma tese de direito como certa antes de qualquer precedente conferido, o que a skill proíbe ("antes de uma marca [[ JURISPRUDÊNCIA ]], a chamada descreve o que o precedente precisa provar, sem afirmar"); (b) ela concede à parte contrária que o cliente nunca receberá o atraso, o que pode atrapalhar um pedido futuro de indenização. A jurisprudência sobre posse tardia costuma ressalvar justamente a arbitrariedade, que é a tese desta peça. (c) O fato concreto que o cliente deu para a urgência ("está sem emprego") ficou só nos fatos e não aparece na liminar.
- **Correção:** "O risco de ineficácia da medida também é concreto, porque o Impetrante está sem emprego e, a cada mês sem nomeação, deixa de receber a remuneração do cargo, de natureza alimentar, enquanto as funções são exercidas por temporários. [[ JURISPRUDÊNCIA: precedente sobre o prejuízo remuneratório irreparável do candidato preterido ]]"

### 3. Falta enfrentar a vedação de liminar com efeito financeiro (C, −1,5)
- **Trecho:** "para determinar às autoridades coatoras que nomeiem e deem posse ao Impetrante" (P067)
- **Problema:** a objeção mais previsível contra a liminar de nomeação e posse (art. 7º, § 2º, da Lei 12.016/2009 e art. 2º-B da Lei 9.494/1997, inclusão em folha antes do trânsito em julgado) não é enfrentada. É o primeiro argumento das informações do Município e um dos motivos mais comuns de indeferimento.
- **Correção (no 2º parágrafo da liminar, depois da reversibilidade):** "A medida não esbarra no art. 7º, § 2º, da Lei 12.016/2009, porque a nomeação não concede aumento nem estende vantagem, e a remuneração corresponderá ao serviço efetivamente prestado. [[ NOVO: enfrentamento da vedação de liminar ]] [[ JURISPRUDÊNCIA: liminar de nomeação em caso de preterição não ofende o art. 7º, § 2º, da Lei 12.016/2009 nem o art. 2º-B da Lei 9.494/1997 ]]"

### 4. Requisito da vaga do Tema 784 apoiado numa exibição frágil (B, C e D, −2,0)
- **Trecho:** "Como a relação desses cargos está em poder do Município, o Impetrante requer a sua exibição (art. 6º, § 1º…)" (P041) e o pedido em P070
- **Problema:** a existência de cargo efetivo vago é o requisito que decide a causa, mas no meio da tese aparece só como `[[ CONFIRMAR ]]`, o que enfraquece o tópico. Esse requisito decide a preterição por contratação temporária, e a peça o deixa para um pedido baseado no art. 6º, § 1º, que pressupõe recusa da repartição, o que a fonte não traz (o requerimento pediu a nomeação, e não documentos). A própria marca `[[ NOVO ]]` admite o problema. Além disso, o pedido avulso quebra a ordem dos pedidos do rito (entra entre a notificação e a ciência).
- **Correção:** fundir o pedido na notificação, que não depende de recusa: "a notificação da Secretária Municipal de Educação de Parnaíba e do Prefeito Municipal de Parnaíba para que prestem informações no prazo de 10 dias (art. 7º, I, da Lei 12.016/2009), acompanhadas da relação dos cargos efetivos vagos de Professor de Matemática do Ensino Fundamental II e dos contratos firmados com base no Edital de Seleção Simplificada nº 05/2026;". Em P041: "Como a relação desses cargos está em poder do Município, ela deve acompanhar as informações."

### 5. Precedente do STJ com dados incompletos e turma duvidosa (E, −1,0)
- **Trecho:** "(STJ - RMS 57.045, Primeira Turma, julgado em 05/06/2018)" (P031)
- **Problema:** faltam UF e DJe, e a turma está em dúvida (o relator integra, em regra, outra turma). A própria peça deixou um `[[ CONFIRMAR ]]`. Peça com referência incompleta não se protocola.
- **Correção:** conferir no inteiro teor e completar: "(STJ - RMS 57.045/[UF], [Turma], julgado em 05/06/2018, DJe [data]) (grifo nosso)", retirando a marca.

### 6. Tensão com o ônus "cabal" da tese do STF não enfrentada de frente (E, −0,5)
- **Trecho:** "a ser demonstrada de forma cabal pelo candidato" (bloco do STF) × "cabe ao Município provar a excepcionalidade de cada uma" (P043)
- **Problema:** o trecho transcrito do Tema 784 põe o ônus no candidato, e a peça logo depois o transfere ao Município sem ligar uma coisa à outra. O juiz percebe o atrito.
- **Correção:** "Assim, a demonstração cabal exigida pelo Tema 784 está nos atos publicados pela própria Administração, e cabe ao Município provar a excepcionalidade de cada contratação, como fixou o TJPI no precedente transcrito."

### 7. Frase defensiva e truncada (A e B, −2,0)
- **Trecho:** "O precedente ter saído de ação de obrigação de fazer não altera a conclusão, porque…" (P043)
- **Problema:** abre pela negação, com o infinitivo pessoal como sujeito, construção pesada. A diferença do rito deve ser enfrentada de forma afirmativa.
- **Correção:** "Embora proferida em ação de obrigação de fazer, a conclusão do TJPI vale para o mandado de segurança, porque a prova do Impetrante está pré-constituída nesses atos, e a excepcionalidade, que só a Administração pode invocar, deve vir com as informações."

### 8. Parágrafo com três ideias (A e G, −1,0)
- **Trecho:** "A contratação temporária, por sua vez, só se admite para necessidade temporária…" (P043)
- **Problema:** o parágrafo junta o art. 37, IX, o ônus da prova e a diferença de rito do precedente. Fica denso e passa do tamanho dos vizinhos.
- **Correção:** encerrar o parágrafo em "…como fixou o TJPI no precedente transcrito." e abrir um novo parágrafo com a frase corrigida do defeito 7.

### 9. Inexistência da lei reafirmada sem a marca (F, −0,5)
- **Trecho:** "e, como narrado, nenhuma lei municipal declarou situação excepcional que a justifique" (P043)
- **Problema:** a fonte diz "não há notícia" da lei. Nos fatos, a afirmação veio com `[[ CONFIRMAR ]]`. No direito, volta como certeza.
- **Correção:** "e, como narrado nos fatos, não há lei municipal que declare situação excepcional capaz de justificá-la."

### 10. Repetição da posição do Impetrante (G, −0,5)
- **Trecho:** "e as seis contratações impõem a nomeação do Impetrante, primeiro da lista de espera." (P045)
- **Problema:** "primeiro da lista de espera" ou "próximo da lista" já aparece em P017 e P039, e "seis" aparece em P015, P039 e P045. O fecho do tópico repete o fato em vez de dizer só a consequência.
- **Correção:** "Estão presentes, portanto, os requisitos do Tema 784, e a nomeação do Impetrante é devida."

### 11. Pequenas sobras de redação (A e D, −1,5)
- **Trecho:** "durante a validade do certame, o Município contratou temporariamente seis professores (…) enquanto o Impetrante aguarda a nomeação" (P015)
- **Problema:** "durante a validade" e "enquanto aguarda" dizem a mesma coisa.
- **Correção:** "Ocorre que, durante a validade do certame, o Município contratou temporariamente **seis professores** de Matemática para a rede municipal, razão pela qual o Impetrante busca, com este mandado de segurança, a nomeação e a posse no cargo."
- **Trecho:** "para o qual foi aprovado em 2º lugar no concurso regido pelo Edital nº 02/2024" (P067)
- **Problema:** o pedido carrega fundamentação.
- **Correção:** "…no cargo de Professor de Matemática do Ensino Fundamental II do concurso regido pelo Edital nº 02/2024;"

## O que a peça faz bem
- Os fatos abrem pela queixa e pelo pedido, e o resto da narrativa tem direção ("Contudo", "Passados quase oito meses").
- O tópico 3.1 abre pela tese, com o fundamento constitucional, dois precedentes chamados com precisão e o contraste "Lá… Aqui… Com mais razão" bem aplicado: o caso do cliente (uma vaga e seis contratações) é de fato mais forte que o da candidata distante da última vaga.
- A tempestividade antecipa a defesa mais perigosa (o termo inicial na lista de contratados) e usa um precedente desfavorável no resultado, enfrentando a diferença.
- A liminar remete ao tópico 3.1 sem repetir o argumento e traz o pedido subsidiário de reserva de vaga, marcado como `[[ NOVO ]]`.
- A forma está limpa: títulos curtos, dois-pontos só antes de transcrição e pedidos, documentos citados uma vez, pedidos do rito completos e fecho correto.
