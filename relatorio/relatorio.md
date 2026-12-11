---
title: "Triagem de pedidos de manutenção"
subtitle: "Relatório do trabalho prático"
author:
  - Felipe Candido nº54698
  - Kevin Bermudez nº53364
  - Pedro Rego nº55221
date: "11 de dezembro de 2026"
lang: pt-PT
---

::: {custom-style="Capa"}
Universidade da Beira Interior

Inteligência Artificial

Ano letivo 2026/2027
:::

```{=openxml}
<w:p><w:r><w:br w:type="page"/></w:r></w:p>
```

# Problema e tarefa do agente

Um campus recebe pedidos de manutenção de computadores, rede, projetores, climatização e instalações elétricas. O objetivo é estimar, no momento do registo, se um pedido é urgente (`urgente = 1`, intervenção no próprio dia), para apoiar a triagem humana sem mobilizar a equipa para todos os pedidos. A previsão é uma recomendação e não substitui a decisão humana.

A tarefa pode ser descrita como um agente, segundo o enquadramento PEAS:

- **Ambiente:** o campus e o fluxo de pedidos de manutenção.
- **Perceções (sensores):** os dez atributos disponíveis no registo do pedido: equipamento, contexto, utilizadores afetados, interrupção total, alternativa disponível, horas desde a deteção, reincidências em 30 dias, idade do equipamento, sinal de segurança e período.
- **Ação (atuadores):** estimar a probabilidade de o pedido ser urgente e recomendá-lo como urgente ou não urgente.
- **Medida de desempenho:** o custo médio convencionado (4 × FN + FP) / N, em que um falso negativo (urgente não sinalizado) custa quatro vezes mais do que um falso positivo. É complementado pela matriz de confusão, precision, recall, F1 e taxa de sinalização.

Trata-se de um agente que aprende a partir de exemplos rotulados. A variável `urgente` resulta de uma apreciação técnica posterior ao registo e nunca é entrada do modelo, tal como `id_pedido`, que só serve para rastrear pedidos na análise de erros.

# Dados, auditoria e limpeza

Os dados estão divididos em três ficheiros: treino (1 800 pedidos), validação (600) e teste (600). No teste, os rótulos estão num ficheiro separado (`rotulos_teste.csv`), que só é lido na avaliação final. As verificações estruturais confirmaram identificadores únicos em cada ficheiro e nenhum identificador em comum entre conjuntos. Toda a exploração desta fase usou apenas o treino.

**Auditoria.** Não se encontraram identificadores repetidos, linhas duplicadas, categorias fora do domínio, valores fora dos intervalos do enunciado, nem contagens com valores não inteiros. O tipo decimal de `utilizadores_afetados` e `reincidencias_30d` resulta apenas das células vazias. O problema principal são as omissões: há 439 células em falta, em 401 pedidos (22,3% do treino).

![Figura 1 – Percentagem de valores em falta por atributo no treino (n = 1 800). Figura 1 do notebook.](../figuras/fig1_omissoes.png){width=60%}

A Figura 1 mostra que as omissões se concentram em cinco atributos, entre 3,8% e 6,4% dos pedidos: quatro numéricos e um categórico (`alternativa_disponivel`, 4,1%, 73 pedidos). Os restantes estão completos. A figura mostra cada atributo isoladamente e não indica se as omissões ocorrem nos mesmos pedidos nem se dependem da classe.

**Decisões.**

- **Pedidos com omissões:** não foram removidos. Perder-se-iam 22% do treino, e o enunciado exige uma previsão para todos os pedidos da validação e do teste.
- **Preenchimento com zero:** não foi usado, porque uma célula vazia não significa zero nem `nao`. A imputação ficou integrada na preparação dos dados (secção 3), aprendida só no treino.
- **Omissão possivelmente informativa:** em `horas_desde_deteccao`, faltam 7,4% dos valores nos não urgentes e 3,4% nos urgentes. Não se alterou nada; a observação foi registada como hipótese a testar na modelação (secção 4).
- **Valores extremos (critério de Tukey):** foram mantidos. Há 120 pedidos acima de 54,5 em `utilizadores_afetados`, 59 acima de 26,1 h em `horas_desde_deteccao` e 62 acima de 13,15 anos em `idade_anos`. Estão dentro dos domínios do enunciado, não há evidência de erro, e eliminá-los retiraria informação aos modelos. Os 3 pedidos com `utilizadores_afetados` = 240, o máximo do domínio, podem indicar truncagem na recolha; fica registado como limitação (secção 8).

**Experiência de imputação.** Numa cópia de `horas_desde_deteccao`, as 115 omissões foram preenchidas com a mediana dos valores observados no treino (7,10 h). O desvio-padrão desce de 7,41 para 7,19 h, a média passa de 9,05 para 8,92 h e o terceiro quartil de 12,6 para 12,0 h. A forma assimétrica, com cauda até 51,6 h, mantém-se. A imputação pela mediana reduz artificialmente a variabilidade; com 6,4% de omissões o efeito é pequeno, mas justifica que a imputação seja tratada como parte do modelo e não como uma correção dos dados.

![Figura 2 – Proporção de pedidos urgentes por equipamento no treino, com o número de pedidos de cada categoria e a média global. Figura 5 do notebook.](../figuras/fig5_urgentes_por_equipamento.png){width=60%}

A Figura 2 mostra que a proporção global de urgentes no treino é 24,6% (442 em 1 800). O elétrico (29,0%, n = 169) e a rede (27,2%, n = 415) ficam acima da média, e a climatização tem a proporção mais baixa (20,4%, n = 328). Cada barra tem o seu próprio denominador. Com um erro-padrão aproximado de 3,5 pontos no elétrico e de 2,2 pontos na climatização, a diferença de cerca de 9 pontos é um padrão a acompanhar, mas não uma conclusão.

**Síntese da fase 1.** Os dados estão estruturalmente limpos e o problema principal é a omissão. Ficaram duas questões para a modelação: se um indicador de omissão ajuda os modelos (secção 4) e como tratar a cauda longa de `utilizadores_afetados` (secção 3).

# Protocolo e preparação dos dados

**Divisão dos dados.** Mantivemos a divisão fornecida. O treino serviu para a exploração e para aprender todas as transformações e os modelos; a validação, para comparar configurações e limiares; o teste ficou reservado para uma única avaliação, depois de registada a decisão final (secção 7), e nunca orientou nenhuma escolha. A semente aleatória (42) foi fixada antes de qualquer experiência e não foi escolhida pelos resultados.

**Fuga de informação.** Há fuga de informação quando dados que deveriam ficar fora da aprendizagem influenciam a solução; por exemplo, calcular a mediana com os três ficheiros juntos. Para a evitar, a preparação e o classificador estão encadeados num `Pipeline`, e um `ColumnTransformer` aplica operações diferentes às colunas numéricas e às categóricas. Cada configuração usa um `Pipeline` novo, ajustado (`fit`) só com o treino; na validação apenas se aplicam (`transform`) a mediana, as categorias e a escala aprendidas no treino.

**Atributos numéricos.** As omissões são preenchidas com a mediana do treino, que é robusta à cauda longa observada na secção 2. As árvores e a Random Forest dividem cada atributo por limiares e não dependem da escala. Só o MLP leva também `StandardScaler` (com parâmetros do treino): calcula somas ponderadas das entradas e é treinado por gradiente, por isso amplitudes muito diferentes (`utilizadores_afetados` até 240, `reincidencias_30d` até 5) desequilibram o treino e a penalização `alpha`. Foi esta a resposta à questão da cauda longa: o `StandardScaler` iguala as escalas, mas não encurta a cauda, e não se testaram transformações (como a logarítmica) nem escalas robustas.

**Atributos categóricos.** Só `alternativa_disponivel` tem omissões. Essas omissões passam a uma categoria explícita `em_falta`, e não à moda: a moda (`sim`, 934 dos 1 727 valores observados) não é muito mais frequente do que `nao` (793), e uma célula vazia não significa `nao` nem `sim`. A codificação é one-hot, porque as categorias não têm ordem natural, com `handle_unknown="ignore"`: uma categoria nunca vista no treino é codificada como zeros, em vez de dar erro. Depois da preparação ficam 22 colunas.

**Métricas.** A classe positiva é `urgente = 1`. Calculam-se a matriz de confusão (ordem de classes [0, 1]), a accuracy, a precision, o recall e o F1 (com `zero_division=0`, assinalando os casos em que essa convenção se aplica), a taxa de sinalização (pedidos previstos como urgentes / total), que mede a carga de trabalho, e o custo médio. Estas duas últimas foram implementadas no notebook e verificadas com o exemplo do Anexo A do enunciado.

# Referências e comparação de modelos

**Referências simples.** Antes dos modelos aprendidos avaliaram-se três estratégias na validação (Tabela 1). A regra curta foi definida só com o treino, antes de consultar a validação: prever urgente se `interrupcao_total = sim` ou `sinal_seguranca = sim`. No treino, a taxa de urgência é 36,7% com interrupção total (15,2% sem) e 46,2% com sinal de segurança (22,5% sem). Nenhum destes atributos tem omissões.

Table: Tabela 1 – Referências simples na validação (600 pedidos).

| Referência | TN | FP | FN | TP | Accuracy | Recall | F1 | Sinalização | Custo médio |
|----------------------|-----|-----|-----|-----|---------|-------|-------|------------|-----------|
| Classe maioritária (0) | 453 | 0 | 147 | 0 | 0,755 | 0,000 | 0,000 | 0,000 | 0,980 |
| Todos urgentes | 0 | 453 | 0 | 147 | 0,245 | 1,000 | 0,394 | 1,000 | 0,755 |
| Regra curta | 284 | 169 | 45 | 102 | 0,643 | 0,694 | 0,488 | 0,452 | 0,582 |

A Tabela 1 mostra que a accuracy, sozinha, não serve para comparar modelos: a referência maioritária tem accuracy de 0,755, mas não sinaliza nenhum pedido e tem o custo mais alto (0,980); a referência «todos urgentes» tem recall 1, mas sinaliza todos os pedidos. A regra curta (custo 0,582) é a referência que os modelos aprendidos têm de superar.

**Configurações.** Comparámos sete configurações (Tabela 2), todas com os 10 atributos e `random_state = 42`: três árvores de decisão, duas Random Forest e dois MLP com escala, `alpha=0,001` e `max_iter=1000`. A AD2 é igual à AD1, mas com um indicador de omissão nos numéricos. Antes de qualquer treino registou-se uma ordem de preferência dentro de cada família (coluna «Ordem»), usada apenas para desempatar, segundo a simplicidade: menor profundidade e menos entradas nas árvores, menos árvores e menor profundidade na Random Forest, menos camadas e unidades no MLP.

Não se usou ponderação de classes. O custo assimétrico é tratado pelo limiar (secção 5), e juntar os dois mecanismos dificultaria perceber de onde vem cada diferença.

Table: Tabela 2 – Configurações e comparação com limiar 0,50 (treino vs validação). p = max_depth; f = min_samples_leaf; n = n_estimators; nos MLP, as camadas ocultas entre parênteses. ΔF1 = F1 (treino) − F1 (validação); Sinaliz. = taxa de sinalização; val. = validação.

| ID | Hiperparâmetros | Ordem | F1 treino | F1 val. | ΔF1 | Recall val. | Sinaliz. val. | Custo treino | Custo val. |
|-------|------------------------|--------|-------|-------|-------|-------|--------|-------|-------|
| AD1 | p\ =\ 4; f\ =\ 20 | 1 | 0,243 | 0,215 | 0,029 | 0,129 | 0,050 | 0,851 | 0,872 |
| AD2 | p\ =\ 4; f\ =\ 20; + indicador | 2 | 0,243 | 0,215 | 0,029 | 0,129 | 0,050 | 0,851 | 0,872 |
| AD3 | p\ =\ 8; f\ =\ 20 | 3 | 0,469 | 0,296 | 0,172 | 0,218 | 0,115 | 0,673 | 0,828 |
| RF1 | n\ =\ 100; p\ =\ 6; f\ =\ 10 | 1 | 0,325 | 0,257 | 0,068 | 0,156 | 0,053 | 0,793 | 0,842 |
| RF2 | n\ =\ 300; p\ sem\ limite; f\ =\ 5 | 2 | 0,543 | 0,327 | 0,217 | 0,218 | 0,082 | 0,611 | 0,795 |
| MLP1 | (8) | 1 | 0,452 | 0,368 | 0,084 | 0,265 | 0,108 | 0,689 | 0,763 |
| MLP2 | (16, 8) | 2 | 0,652 | 0,398 | 0,253 | 0,340 | 0,173 | 0,474 | 0,737 |

A Tabela 2 mostra três coisas:

- **Sinalização baixa:** a 0,50, a AD1, a AD2 e a RF1 sinalizam apenas cerca de 5% dos pedidos e têm recall entre 0,129 e 0,156; ficam aquém do que a triagem exige.
- **Sobreajustamento:** a AD3, a RF2 e o MLP2 têm ΔF1 entre 0,172 e 0,253. É um sinal de sobreajustamento nas configurações mais flexíveis de cada família.
- **Comparação com a regra curta:** a 0,50, nenhuma configuração tem custo inferior ao da regra curta (o menor é 0,737, do MLP2). Este limiar trata os dois erros da mesma forma, quando um FN custa quatro vezes mais.

Nenhum MLP emitiu aviso de convergência: o MLP1 parou ao fim de 274 iterações e o MLP2 ao fim de 896, perto do limite de 1 000.

**Experiência controlada (AD1 vs AD2).** Esta experiência responde à primeira questão da síntese da fase 1.

- **Alterámos** apenas a preparação dos numéricos: a AD2 acrescenta um indicador de omissão (coluna 0/1) por cada atributo numérico com omissões. O algoritmo, os hiperparâmetros, a semente, o limiar e os restantes passos são iguais aos da AD1.
- **Esperávamos** um efeito pequeno: se a diferença de omissão de `horas_desde_deteccao` entre classes (7,4% vs 3,4%) fosse sinal, a AD2 teria menor custo, mas a omissão afeta só cerca de 6% dos pedidos e, numa árvore de profundidade 4, o indicador deveria pesar pouco.
- **Observámos** que as duas árvores têm a mesma matriz de confusão na validação (TN 442, FP 11, FN 128, TP 19), o mesmo F1 (0,215) e o mesmo custo (0,872); nenhum dos 600 pedidos muda de previsão. A importância dos quatro indicadores é 0, e a estrutura da AD2 (`tree_.feature`) confirma que nenhum dos 12 nós internos usa um indicador.
- **Concluímos** que o efeito foi nulo e que o indicador não foi adotado: acrescenta quatro colunas (26 em vez de 22) sem alterar as previsões. A conclusão vale apenas para esta árvore e esta validação; não prova que a omissão seja irrelevante noutros modelos.

# Limiares e escolha da solução

Para cada configuração, a probabilidade de `urgente = 1` foi obtida da coluna de `predict_proba` correspondente à classe 1, confirmada em `classes_`. Às mesmas probabilidades de validação aplicaram-se os limiares 0,20, 0,35, 0,50, 0,65 e 0,80, sem voltar a treinar. Um pedido é urgente quando a probabilidade é maior ou igual ao limiar.

A regra `>=` tem efeito prático: nas árvores, a probabilidade é a proporção de urgentes na folha, e há pedidos com probabilidade exatamente igual a um limiar (12 a 0,80 na AD1 e na AD2; 5 a 0,35, 3 a 0,50 e 12 a 0,80 na AD3), que ficam classificados como urgentes.

Table: Tabela 3 – Custo médio na validação por configuração e limiar (mínimo global a negrito).

| ID | 0,20 | 0,35 | 0,50 | 0,65 | 0,80 |
|----------------|--------:|--------:|--------:|--------:|--------:|
| AD1 | 0,577 | 0,627 | 0,872 | 0,870 | 0,870 |
| AD2 | 0,577 | 0,627 | 0,872 | 0,870 | 0,870 |
| AD3 | 0,635 | 0,670 | 0,828 | 0,817 | 0,870 |
| RF1 | 0,567 | 0,675 | 0,842 | 0,962 | 0,980 |
| RF2 | 0,595 | 0,672 | 0,795 | 0,917 | 0,980 |
| MLP1 | **0,505** | 0,685 | 0,763 | 0,868 | 0,937 |
| MLP2 | 0,710 | 0,727 | 0,737 | 0,775 | 0,853 |

**O que a Tabela 3 mostra.**

- Ao baixar o limiar, a taxa de sinalização e o recall nunca descem, em todas as configurações (verificado com `assert`).
- A RF1 e a RF2 não sinalizam nenhum pedido a 0,80. A precision fica 0/0 e aparece como 0 por convenção; o custo é 0,980, igual ao da referência maioritária.
- Nas árvores há poucas probabilidades distintas (a AD2 tem 13 folhas). Por isso a AD1 e a AD2 têm o mesmo resultado a 0,65 e a 0,80.

**Seleção.** Escolheu-se o par configuração × limiar com menor custo médio, com os valores sem arredondamento. Em caso de empate, a ordem fixada era: maior F1; família (árvore, depois Random Forest, depois MLP); ordem da configuração; limiar mais próximo de 0,50; menor limiar. O par escolhido é o **MLP1 com limiar 0,20**, com custo médio de 0,505 e F1 de 0,539. Só 1 dos 35 pares tem esse custo, por isso não foi preciso desempatar. Em unidades de custo (4 × FN + FP), o MLP1 a 0,20 soma 4 × 40 + 143 = 303, a RF1 a 0,20 soma 340 e a regra curta 349.

**Porquê 0,20.** O mínimo a 0,20 em todas as configurações é coerente com o limiar teórico para estes custos. Se p é a probabilidade de urgência, prever «não urgente» tem custo esperado 4p e prever «urgente» tem custo esperado 1 × (1 − p); compensa sinalizar quando 4p ≥ 1 − p, isto é, quando p ≥ 1/(1 + 4) = 0,20. O argumento pressupõe probabilidades bem calibradas, o que não foi verificado (secção 8).

# Análise de erros

A análise usa o MLP1 treinado só no treino e o limiar 0,20; depois do novo ajuste em treino + validação, estes pedidos deixariam de ser uma avaliação independente. A matriz de confusão na validação é TN = 310, FP = 143, FN = 40 e TP = 107 (coluna «Validação» da Tabela 5): o modelo deteta 107 dos 147 urgentes (recall 0,728) e sinaliza 250 pedidos (41,7%).

Antes de ver os casos definimos o critério de escolha: os 3 FN com menor probabilidade e os 3 FP com maior probabilidade, ou seja, os erros mais afastados do limiar (Tabela 4).

Table: Tabela 4 – Três FN e três FP da validação (MLP1, limiar 0,20). Interr. = interrupcao_total; altern. = alternativa_disponivel; sinal = sinal_seguranca.

| Tipo | id_pedido | Equipamento | Contexto | Interr. | Altern. | Sinal | Utilizadores | Prob. |
|-------|-----------|-------------|-------------|-------|-------|-------|-------------|-------|
| FN | PM102327 | computador | aula | nao | sim | nao | 22 | 0,037 |
| FN | PM102812 | eletrico | aula | nao | sim | nao | 5 | 0,043 |
| FN | PM102356 | rede | laboratorio | nao | sim | nao | 4 | 0,044 |
| FP | PM100545 | computador | laboratorio | sim | nao | sim | 6 | 0,924 |
| FP | PM102222 | climatizacao | aula | sim | nao | sim | 38 | 0,894 |
| FP | PM102764 | computador | aula | sim | nao | nao | 56 | 0,756 |

**O que os dados mostram.** Os três FP têm `interrupcao_total = sim` e `alternativa_disponivel = nao`, e dois deles têm `sinal_seguranca = sim`. No treino, estas categorias têm taxas de urgência acima da média de 24,6%: 36,7%, 32,9% e 46,2%. Os três FN têm o padrão oposto (`nao`, `sim`, `nao`), com taxas de 15,2%, 17,6% e 22,5% no treino. Nos seis casos, o modelo segue o padrão que aprendeu no treino. Por construção, estes casos não representam os 183 erros, muitos dos quais podem estar perto do limiar.

**Hipótese (não conclusão).** A apreciação técnica que define `urgente` é posterior ao registo e pode depender de informação que não está nos dez atributos. O enunciado também indica que os dados têm incerteza. Seis casos não permitem concluir que um atributo causou o erro.

**Consequências.** Um FN deixa um pedido urgente sem intervenção no próprio dia (custo 4); um FP desloca a equipa sem necessidade (custo 1).

# Resultados no teste

Com a decisão registada, uma nova instância do MLP1 foi ajustada de raiz em treino + validação (2 400 pedidos), com a imputação, a codificação e a escala reaprendidas e os mesmos atributos, hiperparâmetros, semente e limiar (268 iterações, sem avisos). As previsões do teste foram calculadas antes de ler os rótulos, que depois foram juntos por `id_pedido` (600 correspondências verificadas).

Table: Tabela 5 – MLP1, limiar 0,20: validação (modelo treinado só no treino) vs teste (reajustado em treino + validação).

| Métrica | Validação | Teste | Diferença |
|------------------------|--------------------:|--------------------:|------------------:|
| TN / FP / FN / TP | 310 / 143 / 40 / 107 | 285 / 168 / 34 / 113 | −25 / +25 / −6 / +6 |
| Accuracy | 0,695 | 0,663 | −0,032 |
| Precision | 0,428 | 0,402 | −0,026 |
| Recall | 0,728 | 0,769 | +0,041 |
| F1 | 0,539 | 0,528 | −0,011 |
| Taxa de sinalização | 0,417 | 0,468 | +0,052 |
| Custo médio | 0,5050 | 0,5067 | +0,0017 |

A Tabela 5 mostra que, no custo médio (o critério de seleção), o teste é ligeiramente pior: 304 contra 303 unidades de custo. O F1, a precision e a accuracy pioram; o recall melhora (falham 34 dos 147 urgentes, contra 40), mas sinalizam-se mais pedidos: 281 (46,8%) contra 250.

Para a triagem, a equipa verificaria cerca de 47% dos pedidos. Destes, 40% seriam urgentes, e cerca de 23% dos urgentes ficariam por sinalizar.

As diferenças combinam a mudança de amostra e o novo ajuste, que não se conseguem separar. Nada foi alterado depois de ver o teste.

# Limitações

- Toda a seleção assenta numa única validação de 600 pedidos, e a margem do MLP1 sobre a RF1 a 0,20 é pequena (303 contra 340 unidades de custo).
- A calibração das probabilidades não foi verificada, embora o argumento do limiar de 0,20 dependa dela. O limiar escolhido está no extremo inferior da grelha.
- A comparação entre validação e teste mistura duas diferenças: a amostra e o novo ajuste.
- Como o enunciado proíbe avaliar outras estratégias no teste, não se sabe se o MLP1 supera a regra curta nesse conjunto.
- A experiência controlada só testou o indicador de omissão numa árvore de profundidade 4.
- Os 3 pedidos com `utilizadores_afetados` = 240 (o máximo do domínio) podem resultar de truncagem na recolha; foram mantidos, e essa hipótese não foi verificada.
- Para a cauda longa de `utilizadores_afetados` não se testaram alternativas ao `StandardScaler` no MLP, como uma transformação logarítmica ou uma escala robusta.
- Usou-se uma única semente, por isso não se mediu a variação dos resultados com a aleatoriedade do treino.
- Os dados são simulados e podem não refletir a distribuição de pedidos de um campus real.

# Contribuições individuais

**Felipe Candido (nº54698):** (1) Leitura e verificação estrutural dos ficheiros, auditoria, registo das decisões de limpeza e experiência de imputação (fase 1). (2) As cinco figuras obrigatórias, as suas interpretações e a síntese da fase 1. Reviu a preparação dos dados da fase 2 quanto a fuga de informação e executou o notebook completo no próprio computador.

**Kevin Bermudez (nº53364):** (1) Preparação dos dados com Pipeline e ColumnTransformer: imputação, escala e one-hot (fase 2). (2) Métricas (custo médio e taxa de sinalização, verificadas com o Anexo A) e as três referências simples, incluindo a regra curta. Reviu a auditoria e as decisões de limpeza da fase 1, conferindo as contagens com as saídas do notebook.

**Pedro Rego (nº55221):** (1) Fase 3: configurações, comparação de limiares, seleção e análise de erros, com o apoio do Claude e do Claude Code (ver secção 10). (2) Fase 4 (avaliação no teste) e coordenação da limpeza final, do README e do relatório. Reviu as interpretações das secções 5 a 9 do notebook.

# Declaração de utilização de IA

Usámos o Claude (chat, claude.ai) e o Claude Code, ambos da Anthropic; a declaração completa está em `declaracao_IA.txt`.

- **Fases 1 e 2 (limpeza, visualização, preparação e referências):** usámos o Claude Code para auxiliar o código da auditoria, da experiência de imputação, da Pipeline e das métricas, a redação das interpretações e a proposta da regra curta. O grupo reviu e editou cada célula e cada texto, verificou as contagens e percentagens contra as saídas do notebook, verificou as métricas com o exemplo do Anexo A e executou o notebook do início ao fim. A regra curta foi definida com base nas taxas de urgência do treino, antes de avaliar a validação.
- **Fase 3 (modelos, limiares e decisão):** o Claude (chat) desenhou as sete configurações, a ordem de preferência e o critério de desempate e executou uma primeira versão. O Claude Code reimplementou-a de forma independente no notebook, corrigiu incoerências de texto e redigiu rascunhos das interpretações. A coincidência dos resultados das duas implementações foi verificada pelo Claude (chat); houve verificações com `assert` e execuções completas num kernel limpo.
- **Fase 4 (avaliação no teste):** o Claude Code escreveu o código da secção 9 e o rascunho da comparação; os rótulos foram disponibilizados pela equipa docente. Verificação: os rótulos só foram verificados estruturalmente antes de serem usados, duas execuções deram métricas de teste idênticas e nada foi alterado depois de ver o teste.
- **Fase 5 (reprodutibilidade):** o Claude Code escreveu o README.txt e o requirements.txt; o notebook foi executado num ambiente novo, numa pasta separada, com resultados idênticos.
- **Orientação das fases 3 a 6:** o Claude (chat) escreveu as instruções de cada passo dadas ao Claude Code, reviu os relatórios e os resultados do Claude Code e reviu o primeiro rascunho deste relatório, apontando o excesso de páginas, uma incoerência sobre a truncagem de `utilizadores_afetados`, a questão da cauda longa por fechar e a formatação da Tabela 2.
- **Fase 6 (relatório):** foi redigido pelo Claude Code a partir do notebook e corrigido por ele depois dessa revisão, e cada número foi conferido com as saídas do notebook. No notebook, alterou-se só o aspeto das Figuras 1 e 5 (tamanho da letra e dimensões), sem mudar dados nem resultados. Revisão pelo grupo: Pedro Rego reviu e aprovou as interpretações das secções 5 a 9; Felipe Candido reviu a preparação da fase 2 e executou o notebook no próprio computador; Kevin Bermudez reviu a auditoria e a limpeza da fase 1.

```{=openxml}
<w:p><w:r><w:br w:type="page"/></w:r></w:p>
```

# Referências {.unnumbered}

1. Enunciado do trabalho prático e guia de apoio — «Triagem de pedidos de manutenção», unidade curricular de Inteligência Artificial, Universidade da Beira Interior.
2. scikit-learn — `Pipeline`. <https://scikit-learn.org/stable/modules/generated/sklearn.pipeline.Pipeline.html>
3. scikit-learn — `ColumnTransformer`. <https://scikit-learn.org/stable/modules/generated/sklearn.compose.ColumnTransformer.html>
4. scikit-learn — `SimpleImputer`. <https://scikit-learn.org/stable/modules/generated/sklearn.impute.SimpleImputer.html>
5. scikit-learn — `OneHotEncoder`. <https://scikit-learn.org/stable/modules/generated/sklearn.preprocessing.OneHotEncoder.html>
6. scikit-learn — `StandardScaler`. <https://scikit-learn.org/stable/modules/generated/sklearn.preprocessing.StandardScaler.html>
7. scikit-learn — `DecisionTreeClassifier`. <https://scikit-learn.org/stable/modules/generated/sklearn.tree.DecisionTreeClassifier.html>
8. scikit-learn — `RandomForestClassifier`. <https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.RandomForestClassifier.html>
9. scikit-learn — `MLPClassifier`. <https://scikit-learn.org/stable/modules/generated/sklearn.neural_network.MLPClassifier.html>
10. scikit-learn — Metrics and scoring: quantifying the quality of predictions (matriz de confusão, accuracy, precision, recall e F1). <https://scikit-learn.org/stable/modules/model_evaluation.html>
