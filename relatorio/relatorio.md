---
title: "Triagem de pedidos de manutenção"
subtitle: "Relatório do trabalho prático"
author:
  - Felipe Candido nº54698
  - Kevin Bermudez nº53364
  - Pedro Rego nº55221
date: "8 de dezembro de 2026"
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

Trata-se de um agente que aprende a partir de exemplos rotulados. A variável `urgente` resulta de uma apreciação técnica posterior ao registo e, por isso, nunca é uma entrada do modelo. O mesmo acontece com `id_pedido`, que só serve para rastrear pedidos na análise de erros.

# Dados, auditoria e limpeza

Os dados estão divididos em três ficheiros: treino (1 800 pedidos), validação (600) e teste (600). Cada pedido tem um identificador, dez atributos e o alvo `urgente`. No teste, os rótulos estão num ficheiro separado (`rotulos_teste.csv`), que só é lido na avaliação final. As verificações estruturais confirmaram identificadores únicos em cada ficheiro e nenhum identificador em comum entre conjuntos. Toda a exploração desta fase usou apenas o treino.

**Auditoria.** Não se encontraram identificadores repetidos, linhas duplicadas, categorias fora do domínio, valores fora dos intervalos do enunciado, nem contagens com valores não inteiros. O tipo decimal de `utilizadores_afetados` e `reincidencias_30d` resulta apenas das células vazias. O problema principal são as omissões: há 439 células em falta, em 401 pedidos (22,3% do treino).

![Figura 1 – Percentagem de valores em falta por atributo no treino (n = 1 800). Figura 1 do notebook.](../figuras/fig1_omissoes.png){width=68%}

A Figura 1 mostra que as omissões se concentram em cinco atributos, entre 3,8% e 6,4% dos pedidos. São quatro numéricos (`horas_desde_deteccao` 6,4%, `idade_anos` 6,2%, `utilizadores_afetados` 3,9% e `reincidencias_30d` 3,8%) e um categórico (`alternativa_disponivel` 4,1%, 73 pedidos). Os restantes atributos estão completos. A figura tem uma limitação: mostra cada atributo isoladamente e não indica se as omissões ocorrem nos mesmos pedidos nem se dependem da classe.

**Decisões.**

- **Pedidos com omissões:** não foram removidos. Perder-se-iam 22% do treino, e o enunciado exige uma previsão para todos os pedidos da validação e do teste.
- **Preenchimento com zero:** não foi usado, porque uma célula vazia não significa zero nem `nao`. A imputação ficou integrada na preparação dos dados (secção 3), aprendida só no treino.
- **Omissão possivelmente informativa:** em `horas_desde_deteccao`, faltam 7,4% dos valores nos não urgentes e 3,4% nos urgentes. Não se alterou nada; a observação foi registada como hipótese a testar na modelação (secção 4).
- **Valores extremos (critério de Tukey):** foram mantidos. Há 120 pedidos acima de 54,5 em `utilizadores_afetados`, 59 acima de 26,1 h em `horas_desde_deteccao` e 62 acima de 13,15 anos em `idade_anos`. Estão todos dentro dos domínios do enunciado e não há evidência de erro, e eliminar casos raros só para regularizar os gráficos retiraria informação aos modelos. Os 3 pedidos com `utilizadores_afetados` = 240, o máximo do domínio, podem indicar truncagem na recolha; fica registado como limitação.

**Experiência de imputação.** Numa cópia de `horas_desde_deteccao`, as 115 omissões foram preenchidas com a mediana dos valores observados no treino (7,10 h). O desvio-padrão desce de 7,41 para 7,19 h, a média passa de 9,05 para 8,92 h e o terceiro quartil de 12,6 para 12,0 h. A forma assimétrica, com cauda até 51,6 h, mantém-se. A imputação pela mediana reduz artificialmente a variabilidade; com 6,4% de omissões o efeito é pequeno, mas justifica que a imputação seja tratada como parte do modelo e não como uma correção dos dados.

![Figura 2 – Proporção de pedidos urgentes por equipamento no treino, com o número de pedidos de cada categoria e a média global. Figura 5 do notebook.](../figuras/fig5_urgentes_por_equipamento.png){width=68%}

A Figura 2 mostra que a proporção global de urgentes no treino é 24,6% (442 em 1 800). O elétrico (29,0%, n = 169) e a rede (27,2%, n = 415) ficam acima da média, e a climatização tem a proporção mais baixa (20,4%, n = 328). Cada barra tem o seu próprio denominador. Com um erro-padrão aproximado de 3,5 pontos no elétrico e de 2,2 pontos na climatização, a diferença de cerca de 9 pontos é um padrão a acompanhar, mas não uma conclusão.

**Síntese da fase 1.** Registaram-se três observações: os dados estão estruturalmente limpos e o problema principal é a omissão; a urgência varia entre equipamentos, mas com incerteza considerável; e a imputação pela mediana tem um efeito pequeno na distribuição. Ficaram duas questões para a modelação: se um indicador de omissão ajuda os modelos, e como tratar a cauda longa de `utilizadores_afetados`.

# Protocolo e preparação dos dados

**Divisão dos dados.** A divisão fornecida foi mantida.

- **Treino:** serviu para a exploração e para aprender todas as transformações e os modelos.
- **Validação:** serviu para comparar configurações e limiares, aplicando as transformações aprendidas no treino.
- **Teste:** ficou reservado para uma única avaliação, depois de a decisão final estar registada. Nunca orientou nenhuma escolha.

A semente aleatória foi fixada em 42 antes de qualquer experiência e não foi escolhida pelos resultados.

**Fuga de informação.** Há fuga de informação quando dados que deveriam ficar fora da aprendizagem influenciam a solução; por exemplo, calcular a mediana com os três ficheiros juntos. Para a evitar, a preparação e o classificador estão encadeados num `Pipeline`, e um `ColumnTransformer` aplica operações diferentes às colunas numéricas e às categóricas.

- Cada configuração usa um `Pipeline` novo, ajustado (`fit`) só com o treino. Na validação apenas se aplicam (`transform`) a mediana, as categorias e a escala aprendidas no treino.
- No fim, a configuração escolhida é ajustada de raiz em treino + validação.
- As previsões do teste são calculadas antes de ler os rótulos.

**Atributos numéricos.** As omissões são preenchidas com a mediana do treino, que é robusta à cauda longa observada na secção 2. Só o MLP leva também `StandardScaler` (média 0 e desvio-padrão 1, com parâmetros do treino). O MLP calcula somas ponderadas e é treinado por gradiente, por isso atributos com amplitudes muito diferentes (`utilizadores_afetados` até 240, `reincidencias_30d` até 5) desequilibram o treino e a penalização `alpha`. As árvores e a Random Forest dividem cada atributo por limiares e não dependem da escala.

**Atributos categóricos.** Só `alternativa_disponivel` tem omissões. Essas omissões passam a uma categoria explícita `em_falta`, porque uma célula vazia não significa `nao` nem `sim`. Além disso, a moda (`sim`, 934 dos 1 727 valores observados) não é muito mais frequente do que `nao` (793). A codificação é one-hot, porque as categorias não têm ordem natural, com `handle_unknown="ignore"`: uma categoria nunca vista no treino é codificada como zeros, em vez de dar erro. Depois da preparação ficam 22 colunas.

**Métricas.** A classe positiva é `urgente = 1`. Calculam-se a matriz de confusão (ordem de classes [0, 1]), a accuracy, a precision, o recall e o F1, com `zero_division=0` e os casos em que essa convenção se aplica assinalados. Calculam-se também a taxa de sinalização (pedidos previstos como urgentes / total), que mede a carga de trabalho gerada, e o custo médio (4 × FN + FP) / N. A taxa de sinalização e o custo médio foram implementados no notebook e verificados com o exemplo do Anexo A do enunciado.

# Referências e comparação de modelos

**Referências simples.** Antes dos modelos aprendidos avaliaram-se três estratégias na validação (Tabela 1). A regra curta foi definida só com o treino, antes de consultar a validação: prever urgente se `interrupcao_total = sim` ou `sinal_seguranca = sim`. No treino, a taxa de urgência é 36,7% com interrupção total (15,2% sem) e 46,2% com sinal de segurança (22,5% sem). Nenhum destes atributos tem omissões.

Table: Tabela 1 – Referências simples na validação (600 pedidos).

| Referência | TN | FP | FN | TP | Accuracy | Recall | F1 | Sinalização | Custo médio |
|----------------------|-----|-----|-----|-----|---------|-------|-------|------------|-----------|
| Classe maioritária (0) | 453 | 0 | 147 | 0 | 0,755 | 0,000 | 0,000 | 0,000 | 0,980 |
| Todos urgentes | 0 | 453 | 0 | 147 | 0,245 | 1,000 | 0,394 | 1,000 | 0,755 |
| Regra curta | 284 | 169 | 45 | 102 | 0,643 | 0,694 | 0,488 | 0,452 | 0,582 |

A Tabela 1 mostra que a accuracy, sozinha, não serve para comparar modelos. A referência maioritária tem accuracy de 0,755 mas não sinaliza nenhum pedido e tem o custo mais alto (0,980). A referência «todos urgentes» tem recall 1, mas sinaliza 100% dos pedidos. A regra curta (custo 0,582) é a referência que os modelos aprendidos têm de superar.

**Configurações.** Comparámos sete configurações (Tabela 2), todas com os 10 atributos e `random_state = 42`: três árvores de decisão, duas Random Forest e dois MLP com escala, `alpha=0,001` e `max_iter=1000`. A AD2 é igual à AD1, mas com um indicador de omissão nos numéricos. Antes de qualquer treino registou-se uma ordem de preferência dentro de cada família, usada apenas para desempatar. O critério é a simplicidade: na árvore, menor profundidade e, com a mesma profundidade, menos entradas (AD1 < AD2 < AD3); na Random Forest, menos árvores e menor profundidade (RF1 < RF2); no MLP, menos camadas e unidades (MLP1 < MLP2).

Não se usou ponderação de classes. O custo assimétrico é tratado pelo limiar (secção 5), e juntar os dois mecanismos dificultaria perceber de onde vem cada diferença.

Table: Tabela 2 – Configurações e comparação com limiar 0,50 (treino vs validação). p = max_depth; f = min_samples_leaf; n = n_estimators; nos MLP, as camadas ocultas entre parênteses. ΔF1 = F1 (treino) − F1 (validação).

| ID | Hiperparâmetros | Ordem | F1 treino | F1 val. | ΔF1 | Recall val. | Sinaliz. val. | Custo treino | Custo val. |
|------|------------------------|-------|-------|-------|-------|-------|-------|-------|-------|
| AD1 | p = 4; f = 20 | 1 | 0,243 | 0,215 | 0,029 | 0,129 | 0,050 | 0,851 | 0,872 |
| AD2 | p = 4; f = 20; + indicador | 2 | 0,243 | 0,215 | 0,029 | 0,129 | 0,050 | 0,851 | 0,872 |
| AD3 | p = 8; f = 20 | 3 | 0,469 | 0,296 | 0,172 | 0,218 | 0,115 | 0,673 | 0,828 |
| RF1 | n = 100; p = 6; f = 10 | 1 | 0,325 | 0,257 | 0,068 | 0,156 | 0,053 | 0,793 | 0,842 |
| RF2 | n = 300; p sem limite; f = 5 | 2 | 0,543 | 0,327 | 0,217 | 0,218 | 0,082 | 0,611 | 0,795 |
| MLP1 | (8) | 1 | 0,452 | 0,368 | 0,084 | 0,265 | 0,108 | 0,689 | 0,763 |
| MLP2 | (16, 8) | 2 | 0,652 | 0,398 | 0,253 | 0,340 | 0,173 | 0,474 | 0,737 |

A Tabela 2 mostra três coisas:

- **Sinalização baixa:** a 0,50, a AD1, a AD2 e a RF1 sinalizam apenas cerca de 5% dos pedidos e têm recall entre 0,129 e 0,156; ficam aquém do que a triagem exige.
- **Sobreajustamento:** a AD3, a RF2 e o MLP2 têm ΔF1 entre 0,172 e 0,253. É um sinal de sobreajustamento nas configurações mais flexíveis de cada família.
- **Comparação com a regra curta:** a 0,50, nenhuma configuração tem custo inferior ao da regra curta (o menor é 0,737, do MLP2). Este limiar trata os dois erros da mesma forma, quando um FN custa quatro vezes mais.

Nenhum MLP emitiu aviso de convergência: o MLP1 parou ao fim de 274 iterações e o MLP2 ao fim de 896, perto do limite de 1 000.

**Experiência controlada (AD1 vs AD2).** Esta experiência responde à primeira questão da síntese da fase 1.

- **Alterámos** apenas a preparação dos numéricos: a AD2 acrescenta um indicador de omissão (coluna 0/1) por cada atributo numérico com omissões. O algoritmo, os hiperparâmetros, a semente, o limiar e os restantes passos são iguais aos da AD1.
- **Esperávamos** um efeito pequeno. Se a diferença de omissão de `horas_desde_deteccao` entre classes (7,4% vs 3,4%) fosse sinal, a AD2 deveria ter menor custo. Mas a omissão afeta só cerca de 6% dos pedidos, e numa árvore de profundidade 4 o indicador deveria pesar pouco.
- **Observámos** que as duas árvores têm a mesma matriz de confusão na validação (TN 442, FP 11, FN 128, TP 19), o mesmo F1 (0,215) e o mesmo custo (0,872); nenhum dos 600 pedidos muda de previsão. A importância dos quatro indicadores é 0. Uma verificação direta da estrutura da AD2 (`tree_.feature` dos nós internos) mostra que nenhum dos 12 nós internos usa um indicador. Os cortes usam `utilizadores_afetados` (5), `sinal_seguranca` (3), `horas_desde_deteccao`, `idade_anos`, `interrupcao_total` e `alternativa_disponivel` (1 cada).
- **Concluímos** que o efeito foi nulo e que o indicador não foi adotado: acrescenta quatro colunas (26 em vez de 22) sem alterar as previsões. A conclusão vale apenas para uma árvore de profundidade 4 e uma única validação. Não prova que a omissão seja irrelevante noutros modelos.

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

- Uma verificação com `assert` confirma que, ao baixar o limiar, a taxa de sinalização e o recall nunca descem, em todas as configurações.
- Todas as configurações têm o custo mínimo a 0,20.
- A RF1 e a RF2 não sinalizam nenhum pedido a 0,80. A precision fica 0/0 e aparece como 0 por convenção; o custo é 0,980, igual ao da referência maioritária.
- Nas árvores há poucas probabilidades distintas (a AD2 tem 13 folhas). Por isso a AD1 e a AD2 têm o mesmo resultado a 0,65 e a 0,80.
- O custo do MLP2 varia menos com o limiar (de 0,710 a 0,853) do que o das restantes configurações (amplitudes de 0,235 a 0,432). A tabela não mostra a causa.

**Seleção.** Escolheu-se o par configuração × limiar com menor custo médio, com os valores sem arredondamento. Em caso de empate, a ordem fixada era: maior F1; família (árvore, depois Random Forest, depois MLP); ordem da configuração; limiar mais próximo de 0,50; menor limiar. O par escolhido é o **MLP1 com limiar 0,20**, com custo médio de 0,505 e F1 de 0,539. Só 1 dos 35 pares tem esse custo, por isso não foi preciso desempatar. A ordem das famílias só desempata custos iguais e não contraria a escolha de um MLP.

Em unidades de custo (4 × FN + FP), o MLP1 a 0,20 soma 4 × 40 + 143 = 303. A RF1 a 0,20 soma 340 e a regra curta 349.

**Porquê 0,20.** O mínimo a 0,20 em todas as configurações é coerente com o limiar teórico para estes custos. Se p é a probabilidade de urgência:

- prever «não urgente» tem custo esperado 4p;
- prever «urgente» tem custo esperado 1 × (1 − p).

Compensa sinalizar quando 4p ≥ 1 − p, isto é, quando p ≥ 1/(1 + 4) = 0,20. O argumento pressupõe probabilidades bem calibradas, o que não foi verificado. Como 0,20 é o extremo inferior da grelha do enunciado, o ótimo pode estar abaixo.

# Análise de erros

A análise usa o MLP1 treinado só no treino e o limiar 0,20 (Tabela 4). Depois do novo ajuste em treino + validação, estes pedidos deixariam de ser uma avaliação independente.

Table: Tabela 4 – Matriz de confusão na validação (MLP1, limiar 0,20, n = 600).

|                                                | Previsto 0 | Previsto 1 |
|------------------------------|-----------:|-----------:|
| Real 0 (não urgente) | 310 | 143 |
| Real 1 (urgente) | 40 | 107 |

O modelo deteta 107 dos 147 urgentes (recall 0,728) e sinaliza 250 pedidos (41,7%), dos quais 143 são FP.

Antes de ver os casos definimos o critério de escolha: os 3 FN com menor probabilidade e os 3 FP com maior probabilidade, ou seja, os erros mais afastados do limiar (Tabela 5).

Table: Tabela 5 – Três FN e três FP da validação (MLP1, limiar 0,20). Interr. = interrupcao_total; altern. = alternativa_disponivel; sinal = sinal_seguranca.

| Tipo | id_pedido | Equipamento | Contexto | Interr. | Altern. | Sinal | Utilizadores | Prob. |
|-------|-----------|-------------|-------------|-------|-------|-------|-------------|-------|
| FN | PM102327 | computador | aula | nao | sim | nao | 22 | 0,037 |
| FN | PM102812 | eletrico | aula | nao | sim | nao | 5 | 0,043 |
| FN | PM102356 | rede | laboratorio | nao | sim | nao | 4 | 0,044 |
| FP | PM100545 | computador | laboratorio | sim | nao | sim | 6 | 0,924 |
| FP | PM102222 | climatizacao | aula | sim | nao | sim | 38 | 0,894 |
| FP | PM102764 | computador | aula | sim | nao | nao | 56 | 0,756 |

**O que os dados mostram.** Os três FP têm `interrupcao_total = sim` e `alternativa_disponivel = nao`, e dois deles têm `sinal_seguranca = sim`. No treino, estas categorias têm taxas de urgência acima da média de 24,6%: 36,7%, 32,9% e 46,2%. Os três FN têm o padrão oposto (`nao`, `sim`, `nao`), com taxas de 15,2%, 17,6% e 22,5% no treino. Nos seis casos, o modelo segue o padrão que aprendeu no treino. Pelo critério de escolha, estes não representam os 183 erros, muitos dos quais podem estar perto do limiar.

**Hipótese (não conclusão).** A apreciação técnica que define `urgente` é posterior ao registo e pode depender de informação que não está nos dez atributos. O enunciado também indica que os dados têm incerteza. Seis casos não permitem concluir que um atributo causou o erro.

**Consequências.** Um FN é um pedido urgente sem intervenção no próprio dia (custo 4). Um FP é uma deslocação desnecessária da equipa (custo 1).

# Resultados no teste

Com a decisão registada, criou-se uma nova instância do MLP1 e ajustou-se de raiz em treino + validação (2 400 pedidos). A imputação, a codificação e a escala foram reaprendidas nessa união; os atributos, os hiperparâmetros, a semente e o limiar de 0,20 mantiveram-se. O ajuste terminou ao fim de 268 iterações, sem avisos. As previsões do teste foram calculadas antes de ler os rótulos. Depois, os rótulos foram juntos às previsões por `id_pedido`, com uma verificação de que as 600 linhas correspondiam.

Table: Tabela 6 – Validação (modelo treinado só no treino) vs teste (modelo reajustado em treino + validação); MLP1, limiar 0,20.

| Métrica | Validação | Teste | Diferença |
|------------------------|--------------------:|--------------------:|------------------:|
| TN / FP / FN / TP | 310 / 143 / 40 / 107 | 285 / 168 / 34 / 113 | −25 / +25 / −6 / +6 |
| Accuracy | 0,695 | 0,663 | −0,032 |
| Precision | 0,428 | 0,402 | −0,026 |
| Recall | 0,728 | 0,769 | +0,041 |
| F1 | 0,539 | 0,528 | −0,011 |
| Taxa de sinalização | 0,417 | 0,468 | +0,052 |
| Custo médio | 0,5050 | 0,5067 | +0,0017 |

A Tabela 6 mostra que, no custo médio, que é o critério de seleção, o teste é ligeiramente pior: 304 contra 303 unidades de custo. O F1, a precision e a accuracy também pioram. O recall melhora: falham 34 dos 147 urgentes, contra 40. Em contrapartida, sinalizam-se mais pedidos: 281 (46,8%) contra 250.

Para a triagem, a equipa verificaria cerca de 47% dos pedidos. Destes, 40% seriam urgentes, e cerca de 23% dos urgentes ficariam por sinalizar.

As diferenças combinam duas causas que não se conseguem separar: o teste é outra amostra de 600 pedidos, e o modelo foi treinado com mais dados e tem outros pesos. Nada foi alterado depois de ver o teste.

# Limitações

- Toda a seleção assenta numa única validação de 600 pedidos, e a margem do MLP1 sobre a RF1 a 0,20 é pequena (303 contra 340 unidades de custo).
- A calibração das probabilidades não foi verificada, embora o argumento do limiar de 0,20 dependa dela. O limiar escolhido está no extremo inferior da grelha.
- A comparação entre validação e teste mistura duas diferenças: a amostra e o novo ajuste.
- Como o enunciado proíbe avaliar outras estratégias no teste, não se sabe se o MLP1 supera a regra curta nesse conjunto.
- A experiência controlada só testou o indicador de omissão numa árvore de profundidade 4.
- Usou-se uma única semente, por isso não se mediu a variação dos resultados com a aleatoriedade do treino.
- Os dados são simulados e podem não refletir a distribuição de pedidos de um campus real.

# Contribuições individuais

**Felipe Candido (nº54698):** [A PREENCHER PELO PRÓPRIO: duas contribuições concretas e uma parte que reviu ou verificou]

**Kevin Bermudez (nº53364):** [A PREENCHER PELO PRÓPRIO: duas contribuições concretas e uma parte que reviu ou verificou]

**Pedro Rego (nº55221):** [A PREENCHER PELO PRÓPRIO: duas contribuições concretas e uma parte que reviu ou verificou]

# Declaração de utilização de IA

Usámos o Claude (chat, claude.ai) e o Claude Code, ambos da Anthropic; a declaração completa está em `declaracao_IA.txt`.

- **Fases 1 e 2 (limpeza, visualização, preparação e referências):** o Claude Code propôs alterações a parte do código da auditoria e da experiência de imputação e a primeira versão das interpretações; auxiliou o código da Pipeline e das métricas e propôs a regra curta. O grupo reviu as células, verificou contagens e percentagens contra o notebook, escreveu os textos, verificou as métricas com o Anexo A e executou o notebook do início ao fim.
- **Fase 3 (modelos, limiares e decisão):** o Claude (chat) desenhou as sete configurações, a ordem de preferência e o critério de desempate e executou uma primeira versão. O Claude Code reimplementou-a de forma independente no notebook, corrigiu incoerências de texto e redigiu rascunhos das interpretações. A coincidência dos resultados das duas implementações foi verificada pelo Claude (chat); houve verificações com `assert` e execuções completas num kernel limpo.
- **Fase 4 (avaliação no teste):** o Claude Code escreveu o código da secção 9 e o rascunho da comparação; os rótulos foram disponibilizados pela equipa docente. Verificação: os rótulos só foram verificados estruturalmente antes de serem usados, duas execuções deram métricas de teste idênticas e nada foi alterado depois de ver o teste.
- **Fase 5 (reprodutibilidade):** o Claude Code escreveu o README.txt e o requirements.txt; o notebook foi executado num ambiente novo, numa pasta separada, com resultados idênticos.
- **Relatório:** foi redigido pelo Claude Code a partir do notebook, e cada número foi conferido com as saídas do notebook. A revisão pelo grupo ainda está por fazer, incluindo a das interpretações que no notebook estão marcadas como rascunho e das partes deste relatório que delas derivam.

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

[CONFIRMAR PELO GRUPO: outras fontes consultadas]
