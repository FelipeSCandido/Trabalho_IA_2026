# Guia de estudo para a defesa

> Material de estudo pessoal. **Não faz parte da entrega** e não deve ir para o ZIP.
> Os números são os da execução atual do notebook (`Restart & Run All`). As células são indicadas pela secção e por uma descrição (o objeto principal ou o comentário da primeira linha), e não pela numeração `In [n]`, que muda sempre que se acrescenta uma célula.

## Índice

1. [Mapa do notebook](#1-mapa-do-notebook)
2. [Secção 1 — Enquadramento PEAS](#2-secção-1--enquadramento-peas)
3. [Secção 2 — Leitura e verificação estrutural](#3-secção-2--leitura-e-verificação-estrutural)
4. [Secção 3 — Fase 1: limpeza e visualização](#4-secção-3--fase-1-limpeza-e-visualização)
5. [Secção 4 — Fase 2: preparação, métricas e referências](#5-secção-4--fase-2-preparação-métricas-e-referências)
6. [Secção 5 — Fase 3: modelos e experiências](#6-secção-5--fase-3-modelos-e-experiências)
7. [Secção 6 — Limiares e escolha da solução](#7-secção-6--limiares-e-escolha-da-solução)
8. [Secção 7 — Análise de erros](#8-secção-7--análise-de-erros)
9. [Secção 8 — Decisão final](#9-secção-8--decisão-final)
10. [Secção 9 — Avaliação final no teste](#10-secção-9--avaliação-final-no-teste)
11. [Conceitos](#11-conceitos)
12. [Cinco alterações justificadas](#12-cinco-alterações-justificadas)

---

## 1. Mapa do notebook

| Secção | Células de código (por ordem) | Variáveis e funções principais |
|---|---|---|
| 2 Leitura | importações; verificação dos ficheiros de dados; leitura e estrutura | `SEED`, `DADOS`, `treino`, `validacao`, `teste` |
| 3.1 Auditoria | tabela de auditoria | `CATEGORICAS`, `NUMERICAS`, `auditoria` |
| 3.2 Verificações | verificações de problemas; valores extremos (Tukey) | `verificacoes`, `extremos` |
| 3.3 Registo | registo de problemas | `registo` |
| 3.4 Figuras 1, 2, 4, 5 | uma célula por figura | `painel_contagem_proporcao` |
| 3.5 Imputação (Fig. 3) | resumo antes/depois; Figura 3 | `mediana`, `antes`, `depois` |
| 4.1 Preparação | célula de `preprocessador` | `ATRIBUTOS`, `X_treino`, `X_val`, `preprocessador(escala, indicador=False)` |
| 4.2 Métricas | célula de `avaliar` (com os `assert` do Anexo A) | `custo_medio`, `taxa_sinalizacao`, `avaliar` |
| 4.3 Referências | regra curta no treino; referências na validação | `regra_curta`, `referencias` |
| 5.1 Configurações | célula de `CONFIGURACOES` | `CONFIGURACOES`, `ORDEM_FAMILIA`, `criar_pipeline` |
| 5.2 Treino a 0,50 | ciclo de treino e tabela `experiencias` | `prob_urgente`, `classificar`, `modelos`, `prob_val`, `experiencias` |
| 5.3 AD1 vs AD2 | comparação AD1 vs AD2; verificação dos cortes da AD2 | `comparacao`, `importancias_ad2`, `arvore_ad2`, `cortes` |
| 6.1 `classes_` | célula `verificacao_classes` | `verificacao_classes` |
| 6.2 Limiares | tabela dos cinco limiares; resumo do custo; probabilidades iguais ao limiar; verificação dos limiares (`assert`) | `LIMIARES`, `resultados_limiares`, `resumo_custo`, `iguais_limiar`, `linhas_amplitude` |
| 6.3 Seleção | célula de `chave_desempate` | `chave_desempate`, `escolhido`, `ID_ESCOLHIDO`, `LIMIAR_ESCOLHIDO` |
| 7 Erros | matriz de confusão; casos de erro; taxas de urgência no treino (auxiliar) | `matriz`, `casos_erro`, `taxas_cat` |
| 8 Decisão | célula `DECISAO_FINAL` | `DECISAO_FINAL` |
| 9 Teste | células começadas por `# a)`, `# c)`, `# d)` e `# f)` | `cfg_por_id`, `modelo_final`, `prob_teste`, `previsoes_teste`, `rotulos_teste`, `metricas_teste`, `validacao_vs_teste` |

---

## 2. Secção 1 — Enquadramento PEAS

**O que foi feito.** Tabela que descreve a tarefa como um agente: ambiente, informação recebida, ação e critério de desempenho (célula markdown no início do notebook).

**Porquê.** O enunciado pede que a introdução relacione a tarefa com o conceito de agente.

**Pontos-chave.**
- Ambiente: o campus e os pedidos de manutenção.
- Sensores (informação recebida): os 10 atributos do registo.
- Atuadores (ação): a recomendação urgente/não urgente, que serve de apoio à triagem humana e não a substitui.
- Desempenho: o custo médio (4 × FN + FP) / N, complementado pelas outras métricas.

**Perguntas prováveis.**
- *O agente decide sozinho?* Não. Produz uma recomendação; a decisão é humana.
- *Que tipo de agente é?* Um agente que aprende uma função a partir de exemplos rotulados (aprendizagem supervisionada).
- *Porque é que `urgente` não é uma entrada?* Resulta de uma apreciação posterior ao registo e não existe quando um pedido novo chega.

---

## 3. Secção 2 — Leitura e verificação estrutural

**O que foi feito.** Leitura dos três CSV e verificação de linhas, colunas, unicidade de `id_pedido` e ausência de identificadores comuns entre conjuntos (célula da leitura e estrutura). Antes da leitura, uma célula verifica se os quatro CSV existem em `dados/` e, se faltar algum, dá um erro que indica o ficheiro e o caminho procurado. No fim, a validação e o teste são apagados da memória (`del validacao, teste`).

**Números-chave.** 1 800 / 600 / 600 linhas. Identificadores únicos em todos os conjuntos, com 0 em comum entre eles. O ficheiro `teste.csv` do repositório tem 11 colunas e não tem `urgente`.

**Perguntas prováveis.**
- *Porque se lê o teste?* Só para as verificações estruturais, que o enunciado permite. Não se olha para as relações com o alvo.
- *Porque verificar ids em comum?* Um pedido repetido entre treino e validação daria uma avaliação otimista (fuga de informação).

---

## 4. Secção 3 — Fase 1: limpeza e visualização

### 3.1–3.3 Auditoria, verificações e registo (células da auditoria, das verificações, dos extremos e do registo)

**O que foi feito.** Tabela de auditoria (tipo, unidade, domínio, omissões), verificações de duplicados, categorias, domínios e valores extremos (Tukey), e registo de problemas, evidência, decisão, linhas afetadas e efeito.

**Números-chave.**
- Omissões: `horas_desde_deteccao` 115 (6,39%), `idade_anos` 112 (6,22%), `alternativa_disponivel` 73 (4,06%), `utilizadores_afetados` 71 (3,94%), `reincidencias_30d` 68 (3,78%). No total são 439 células em falta, em 401 linhas (22,3%).
- 0 ids repetidos, 0 duplicados, 0 categorias inesperadas, 0 valores fora do domínio.
- Tukey: `utilizadores_afetados` > 54,5 em 120 pedidos (3 no máximo, 240); `horas` > 26,1 em 59; `idade` > 13,15 em 62.
- Omissão de `horas_desde_deteccao`: 7,4% nos não urgentes e 3,4% nos urgentes.

**Porquê.** Auditar antes de mudar. Não se apagam linhas com omissões (perder-se-iam 22% dos pedidos) nem valores extremos dentro do domínio, porque podem ser pedidos reais.

**Perguntas prováveis.**
- *Porque não apagar as linhas com omissões?* Perdiam-se 401 pedidos, e o enunciado proíbe remover pedidos da validação e do teste: o sistema tem de prever para todos.
- *Um valor acima do limite de Tukey é um erro?* Não necessariamente. Está dentro do domínio do enunciado (1–240), por isso mantém-se.
- *Porque não usar `urgente` para imputar?* Seria usar o alvo para construir as entradas, ou seja, fuga de informação. Além disso, o alvo não existe para um pedido novo.

### 3.4–3.5 Figuras (uma célula por figura na 3.4; resumo da imputação e Figura 3 na 3.5)

| Figura | Pergunta | Números-chave |
|---|---|---|
| 1 | Que atributos têm mais omissões? | 3,8% a 6,4%; quatro numéricos e um categórico (`alternativa_disponivel`) |
| 2 | Distribuição por equipamento e contexto (contagens e proporções) | computador 561 (31,2%); elétrico 169 (9,4%); aula 634 (35,2%) |
| 3 | Efeito da imputação pela mediana em `horas_desde_deteccao` | mediana 7,10 h; desvio-padrão 7,41 → 7,19; média 9,05 → 8,92 |
| 4 | Horas por equipamento | medianas entre 6,4 h e 7,8 h; caixas muito sobrepostas |
| 5 | % de urgentes por equipamento | global 24,6%; elétrico 29,0%; climatização 20,4% |

**Perguntas prováveis.**
- *Porque é que a imputação reduz o desvio-padrão?* Acrescenta 115 valores iguais ao centro da distribuição, o que reduz a dispersão.
- *Porque barras a começar em zero?* Para que o comprimento seja proporcional ao valor.
- *Qual o denominador na Fig. 5?* O número de pedidos de cada equipamento (n indicado em cada barra), não o total.

### 3.6 Síntese

Três observações (dados limpos mas com omissões; urgência desigual entre equipamentos; efeito pequeno da imputação) e duas questões. A questão 1 (o indicador de omissão ajuda?) é respondida na 5.3.

---

## 5. Secção 4 — Fase 2: preparação, métricas e referências

### 4.1 Preparação (célula de `preprocessador`)

**O que foi feito.** A função `preprocessador(escala, indicador=False)` devolve um `ColumnTransformer` com dois ramos:
- **numéricos:** `SimpleImputer(strategy="median", add_indicator=indicador)` e, se `escala=True`, `StandardScaler`;
- **categóricos:** `SimpleImputer(strategy="constant", fill_value="em_falta")` e `OneHotEncoder(handle_unknown="ignore")`.

**Números-chave.** 22 colunas depois da preparação: 4 numéricas + 18 do one-hot (equipamento 5, contexto 4, interrupção 2, alternativa 3 com `em_falta`, sinal 2, período 2). Com o indicador (AD2) passam a 26.

**Perguntas prováveis.**
- *Porque `em_falta` e não a moda?* Vazio não significa `nao` nem `sim`, e a moda (`sim`, 934 de 1 727) não domina claramente `nao` (793).
- *O que faz `handle_unknown="ignore"`?* Uma categoria não vista no treino é codificada com todas as colunas a 0, em vez de dar erro.
- *As células `prep_arvores.fit(...)` desta secção são as usadas nos modelos?* Não. Servem só para mostrar o resultado. Na secção 5, cada modelo cria um `Pipeline` novo com `criar_pipeline` e ajusta-o de raiz.

### 4.2 Métricas (célula de `avaliar`)

**O que foi feito.** Funções `custo_medio` (4 × FN + FP) / N e `taxa_sinalizacao` (previstos como 1 / N), escritas à mão, e `avaliar`, que junta matriz, accuracy, precision, recall, F1 (`zero_division=0`), taxa de sinalização e custo. Os `assert` verificam o exemplo do Anexo A (5 FN e 15 FP em 100 pedidos dão custo 0,35).

**Perguntas prováveis.**
- *Para que serve `zero_division=0`?* Quando não há previsões positivas, a precision é 0/0. Fica 0 por convenção e a coluna `aviso` assinala-o.

### 4.3 Referências simples (células de `regra_curta` e de `referencias`)

**Regra curta:** urgente se `interrupcao_total = sim` **ou** `sinal_seguranca = sim`. Foi definida pelas taxas do treino (36,7% vs 15,2%; 46,2% vs 22,5%) antes de ver a validação. Estes dois atributos não têm omissões.

| Referência (validação) | FN | FP | recall | sinalização | custo |
|---|---|---|---|---|---|
| Maioritária (0) | 147 | 0 | 0,000 | 0,000 | 0,980 |
| Todos urgentes | 0 | 453 | 1,000 | 1,000 | 0,755 |
| Regra curta | 45 | 169 | 0,694 | 0,452 | 0,582 |

**Perguntas prováveis.**
- *Porque é que a maioritária tem accuracy de 0,755 mas é inútil?* Nunca sinaliza nenhum pedido: todos os 147 urgentes são FN.
- *Porque não otimizar a regra na validação?* Passaria a ser uma escolha orientada pela validação; deixaria de ser uma referência fixa.

---

## 6. Secção 5 — Fase 3: modelos e experiências

### 5.1 Configurações (célula de `CONFIGURACOES`)

| ID | Hiperparâmetros | Preparação | Ordem |
|---|---|---|---|
| AD1 | `max_depth=4, min_samples_leaf=20` | mediana + one-hot | 1 |
| AD2 | igual à AD1 | + indicador de omissão | 2 |
| AD3 | `max_depth=8, min_samples_leaf=20` | mediana + one-hot | 3 |
| RF1 | `n_estimators=100, max_depth=6, min_samples_leaf=10` | mediana + one-hot | 1 |
| RF2 | `n_estimators=300, max_depth=None, min_samples_leaf=5` | mediana + one-hot | 2 |
| MLP1 | `hidden_layer_sizes=(8,), alpha=1e-3, max_iter=1000` | + `StandardScaler` | 1 |
| MLP2 | `hidden_layer_sizes=(16, 8), alpha=1e-3, max_iter=1000` | + `StandardScaler` | 2 |

Todas usam os 10 atributos e `random_state=42`. São 7 configurações, dentro do intervalo de 6 a 9. A ordem foi registada **antes** de treinar e só serve para desempatar.

**Perguntas prováveis.**
- *O que é uma configuração?* Uma combinação de atributos, preparação e hiperparâmetros. Mudar o limiar não cria uma configuração nova.
- *Porque não `class_weight`?* O custo assimétrico é tratado pelo limiar. Usar as duas coisas misturaria dois mecanismos com o mesmo efeito.
- *O que faz `criar_pipeline`?* Cria um `Pipeline` novo, ainda não ajustado (preparação + classificador), para que nenhum modelo reutilize transformadores ajustados por outro.

### 5.2 Treino e comparação a 0,50 (ciclo de treino e tabela `experiencias`)

| ID | F1 tr. | F1 val. | ΔF1 | recall val. | custo val. | sinal. val. |
|---|---|---|---|---|---|---|
| AD1 | 0,243 | 0,215 | 0,029 | 0,129 | 0,872 | 0,050 |
| AD2 | 0,243 | 0,215 | 0,029 | 0,129 | 0,872 | 0,050 |
| AD3 | 0,469 | 0,296 | 0,172 | 0,218 | 0,828 | 0,115 |
| RF1 | 0,325 | 0,257 | 0,068 | 0,156 | 0,842 | 0,053 |
| RF2 | 0,543 | 0,327 | 0,217 | 0,218 | 0,795 | 0,082 |
| MLP1 | 0,452 | 0,368 | 0,084 | 0,265 | 0,763 | 0,108 |
| MLP2 | 0,652 | 0,398 | 0,253 | 0,340 | 0,737 | 0,173 |

MLP1: `n_iter_` = 274; MLP2: `n_iter_` = 896 (de 1 000). Não houve nenhum `ConvergenceWarning`.

**Perguntas prováveis.**
- *Onde há sinais de sobreajustamento?* Nas configurações mais flexíveis: AD3, RF2 e MLP2 (ΔF1 de 0,17 a 0,25).
- *Porque é que a 0,50 nenhum modelo bate a regra curta (0,582)?* A 0,50 os modelos sinalizam poucos pedidos e acumulam FN, que custam 4.
- *Como se capturam os avisos?* Com `warnings.catch_warnings(record=True)` à volta do `fit`; os avisos vão para a coluna `avisos`.

### 5.3 Experiência controlada AD1 vs AD2 (comparação AD1 vs AD2 e verificação dos cortes da AD2)

**Alterámos** só o indicador de omissão. **Observámos** que as previsões e probabilidades são idênticas e que a importância dos 4 indicadores é 0. As entradas mais importantes são `interrupcao_total_sim` (0,345), `alternativa_disponivel_sim` (0,249) e `utilizadores_afetados` (0,226). **Concluímos** que o indicador não é adotado; o resultado vale apenas para esta árvore de profundidade 4.

**Perguntas prováveis.**
- *Porque é que a experiência é "controlada"?* Só muda um fator; tudo o resto (algoritmo, hiperparâmetros, semente, limiar, dados) é igual. A diferença só pode vir desse fator.
- *Se o resultado foi nulo, a experiência foi inútil?* Não. Responde à questão 1 da síntese para este modelo, e o enunciado diz que uma experiência sem melhoria pode ser relevante.
- *Porque é que a importância é exatamente 0?* Os indicadores não aparecem em nenhum corte. A célula de verificação dos cortes da AD2 (a seguir à comparação) verifica-o diretamente: nos 12 nós internos da AD2 (`tree_.feature >= 0`), nenhum índice corresponde a uma coluna `missingindicator`. Os cortes usam `utilizadores_afetados` (5), `sinal_seguranca` (3), `horas_desde_deteccao`, `idade_anos`, `interrupcao_total` e `alternativa_disponivel` (1 cada). A AD2 tem 13 folhas.

---

## 7. Secção 6 — Limiares e escolha da solução

### 6.1 `classes_` (célula `verificacao_classes`)

Para todos os modelos, `classes_ = [0, 1]` e a classe 1 está na posição 1, o que é confirmado com `assert`. A função `prob_urgente` não assume esta posição: procura-a com `list(modelo.classes_).index(1)`.

### 6.2 Cinco limiares (tabela dos cinco limiares, resumo do custo, probabilidades iguais ao limiar e verificação dos limiares)

Custo médio na validação:

| ID | 0,20 | 0,35 | 0,50 | 0,65 | 0,80 |
|---|---|---|---|---|---|
| AD1 | 0,577 | 0,627 | 0,872 | 0,870 | 0,870 |
| AD2 | 0,577 | 0,627 | 0,872 | 0,870 | 0,870 |
| AD3 | 0,635 | 0,670 | 0,828 | 0,817 | 0,870 |
| RF1 | 0,567 | 0,675 | 0,842 | 0,962 | 0,980 |
| RF2 | 0,595 | 0,672 | 0,795 | 0,917 | 0,980 |
| MLP1 | **0,505** | 0,685 | 0,763 | 0,868 | 0,937 |
| MLP2 | 0,710 | 0,727 | 0,737 | 0,775 | 0,853 |

Há probabilidades exatamente iguais a um limiar: AD1/AD2 têm 12 a 0,80; AD3 tem 5 a 0,35, 3 a 0,50 e 12 a 0,80 (célula `iguais_limiar`). Pela regra `>=`, ficam urgentes. A célula seguinte verifica, com `assert`, que em todas as configurações a taxa de sinalização e o recall não descem quando o limiar baixa e que o custo mínimo está a 0,20. Imprime também a amplitude de custo, de 0,143 (MLP2) a 0,432 (MLP1).

**Perguntas prováveis.**
- *Porque não se volta a treinar para cada limiar?* O limiar só muda a regra de decisão aplicada às mesmas probabilidades; o modelo é o mesmo.
- *Porque comparar `>=` à mão em vez de usar `predict()`?* O `predict()` usa implicitamente 0,50 e uma regra de desempate própria. A comparação explícita segue o enunciado.
- *Porque é que a RF a 0,80 tem precision 0?* Não prevê nenhum urgente (0/0), e a precision fica 0 por convenção (`zero_division=0`).
- *Porque é que AD1 a 0,65 e a 0,80 dão o mesmo resultado?* Nenhum pedido da validação cai numa folha com probabilidade ≥ 0,65 e < 0,80, por isso os mesmos pedidos ficam acima dos dois limiares.

### 6.3 Seleção (célula de `chave_desempate`)

Critério: menor custo; depois maior F1; família (árvore < RF < MLP); ordem; |limiar − 0,50|; menor limiar. Usa valores sem arredondamento; só a distância ao 0,50 é arredondada a 2 casas (porque `0.8 - 0.5 = 0.30000000000000004`).

**Resultado:** **MLP1 com limiar 0,20**, custo 0,5050, F1 0,5390, sem empate (1 em 35 pares). A regra curta tem custo 0,5817 (diferença de −0,0767). Em unidades de custo: 303 (MLP1) contra 340 (RF1 a 0,20) e 349 (regra curta).

**Perguntas prováveis.**
- *A família preferida é a árvore; porque escolheram um MLP?* A ordem das famílias só desempata custos iguais, e aqui não houve empate.
- *Porque é que 0,20 ganha em todas as famílias?* É o limiar teórico 1/(1+4) (ver conceitos).
- *A diferença é significativa?* Assenta numa só validação; 37 unidades de custo é uma margem pequena.

---

## 8. Secção 7 — Análise de erros

**O que foi feito.** Matriz de confusão do MLP1 a 0,20, com o modelo treinado só no treino (célula `matriz`). Seleção dos 3 FN com menor probabilidade e dos 3 FP com maior probabilidade, com o critério escrito antes (célula `casos`). Tabela auxiliar com a taxa de urgência no treino por categoria (célula auxiliar `taxas_cat`).

**Matriz [0, 1]:** TN 310, FP 143, FN 40, TP 107.

| Tipo | id | interrupção | alternativa | sinal | prob. |
|---|---|---|---|---|---|
| FN | PM102327 | nao | sim | nao | 0,037 |
| FN | PM102812 | nao | sim | nao | 0,043 |
| FN | PM102356 | nao | sim | nao | 0,044 |
| FP | PM100545 | sim | nao | sim | 0,924 |
| FP | PM102222 | sim | nao | sim | 0,894 |
| FP | PM102764 | sim | nao | nao | 0,756 |

**Perguntas prováveis.**
- *Porque usar o modelo treinado só no treino?* Depois do ajuste em treino + validação, estes pedidos já foram vistos pelo modelo e deixam de ser uma avaliação independente.
- *O atributo X causou o erro?* Não se pode concluir a partir de um caso. Observa-se que o modelo segue o padrão do treino; a hipótese é que a apreciação técnica usa informação que não está no registo.
- *Qual a consequência de cada erro?* FN: urgência sem intervenção no próprio dia (custo 4). FP: deslocação desnecessária (custo 1).
- *Estes 6 casos representam todos os erros?* Não. São os mais afastados do limiar, por construção do critério.

---

## 9. Secção 8 — Decisão final

MLP1; `hidden_layer_sizes=(8,), alpha=0.001, max_iter=1000`; os 10 atributos; numéricos com mediana + `StandardScaler`, categóricos com `em_falta` + one-hot; semente 42; limiar 0,20. Na validação: custo 0,5050 e F1 0,5390 (célula `DECISAO_FINAL`).

**A seguir (secção 9).** Cria-se uma nova instância desta configuração, ajustada de raiz em treino + validação (mediana, categorias e escala reaprendidas nessa união). Aplica-se ao teste com o limiar 0,20 fixo e só depois se compara com os rótulos.

**Perguntas prováveis.**
- *Porque registar a decisão antes do teste?* Para que o resultado de teste seja uma avaliação independente e não influencie a escolha.
- *Se o teste der pior, mudam o limiar?* Não. Comenta-se a diferença; mudar a decisão invalidaria a avaliação final.

---

## 10. Secção 9 — Avaliação final no teste

**O que foi feito.**
- Célula `# a) Atributos do teste` / `# b) Nova instância`: lê de novo `teste.csv` e usa só `X_teste = teste[ATRIBUTOS]`. Cria uma instância nova do MLP1 com `criar_pipeline` e ajusta-a em `pd.concat([treino, validacao])`, ou seja, 2 400 pedidos. Captura os avisos, regista `n_iter_` e confirma `classes_` com `assert`.
- Célula `# c) Probabilidades da classe 1`: calcula as probabilidades e as classes previstas no teste (limiar 0,20, regra `>=`) **antes** de ler os rótulos.
- Célula `# d) Só agora se leem os rótulos`: só então lê `dados/rotulos_teste.csv` e junta-o às previsões por `id_pedido` (`merge` com `validate="one_to_one"` e `assert` de 600 linhas). Calcula as métricas com `avaliar()` e a matriz de confusão [0, 1].
- Célula `# f) Validação`: tabela lado a lado, validação vs teste.

**Números-chave.**
- Reajuste: `n_iter_` = 268 (de 1 000), sem `ConvergenceWarning` nem outros avisos; 22 colunas depois da preparação.
- Matriz do teste: TN 285, FP 168, FN 34, TP 113.

| | Validação (só treino) | Teste (treino + validação) | Diferença |
|---|---|---|---|
| TN / FP / FN / TP | 310 / 143 / 40 / 107 | 285 / 168 / 34 / 113 | −25 / +25 / −6 / +6 |
| accuracy | 0,6950 | 0,6633 | −0,0317 |
| precision | 0,4280 | 0,4021 | −0,0259 |
| recall | 0,7279 | 0,7687 | +0,0408 |
| F1 | 0,5390 | 0,5280 | −0,0110 |
| taxa de sinalização | 0,4167 | 0,4683 | +0,0517 |
| custo médio | 0,5050 | 0,5067 | +0,0017 |

**Interpretação.** No custo médio, que é o critério de seleção, o teste é ligeiramente pior: 304 contra 303 unidades de custo (4 × FN + FP), uma unidade em 600 pedidos. O F1, a precision e a accuracy também pioram. O recall melhora: falham 34 dos 147 urgentes, contra 40. Em contrapartida, sinalizam-se mais pedidos: 281 (46,8%) contra 250 (41,7%). Para a triagem, isto significa verificar cerca de 47% dos pedidos, dos quais cerca de 40% são urgentes, e deixar por sinalizar cerca de 23% dos urgentes.

**Perguntas prováveis.**
- *Porque reajustar em treino + validação?* Depois de fixada a decisão, a validação já não é precisa para escolher nada. Mais dados (2 400 em vez de 1 800) dão estimativas mais estáveis da mediana, da escala e dos pesos. É também o que o enunciado pede.
- *Porque reaprender a imputação e a escala nessa união?* O modelo final deve ser coerente com os dados em que é treinado. Como o teste não entra no ajuste, não há fuga de informação.
- *Porque calcular as previsões antes de ler os rótulos?* Para garantir que nada do teste influencia as previsões. O `merge` por `id_pedido` com `validate="one_to_one"` garante que cada previsão é comparada com o rótulo do mesmo pedido.
- *Porque não escolher outro limiar agora?* Escolher o limiar com o teste usaria o teste para orientar uma decisão. A avaliação deixaria de ser independente, e o enunciado proíbe-o.
- *Porque não calcular a regra curta ou a RF1 no teste?* O enunciado proíbe comparar modelos ou limiares no teste. Consequência: não se sabe se a vantagem do MLP1 sobre a regra curta se mantém no teste.
- *O teste é melhor ou pior, e porquê?* Ligeiramente pior no custo (0,5067 contra 0,5050), no F1, na precision e na accuracy; melhor no recall. Há duas causas possíveis que não se conseguem separar: o teste é outra amostra de 600 pedidos, e o modelo é outro (treinado com 2 400 pedidos, com outros pesos; 268 iterações contra 274), pelo que o limiar 0,20 sinaliza uma proporção diferente.
- *O número de iterações mudou. É um problema?* Não. Os dados são outros, por isso o otimizador converge noutro ponto. Não houve `ConvergenceWarning`.
- *Porque é que a análise de erros não é feita no teste?* O enunciado pede-a na validação, com o modelo treinado só no treino, antes do novo ajuste.

---

## 11. Conceitos

**Fuga de informação.** Informação que deveria ficar fora da aprendizagem influencia a solução. No trabalho, é evitada assim:
- a mediana, as categorias e a escala são aprendidas só no treino, dentro do `Pipeline`;
- a regra curta foi definida no treino;
- a semente foi fixada antes de qualquer resultado;
- o teste não foi usado para nenhuma escolha.

Exemplo de fuga: calcular a mediana com os três ficheiros juntos.

**fit vs transform na Pipeline.** `pipeline.fit(X_treino, y_treino)` chama `fit_transform` em cada passo de preparação (aprende a mediana, as categorias, a média e o desvio) e depois `fit` no classificador. `pipeline.predict_proba(X_val)` só chama `transform` (aplica o que foi aprendido) e depois `predict_proba`. Assim, nada da validação entra no ajuste.

**ColumnTransformer.** Aplica preparações diferentes a grupos de colunas (numéricas e categóricas) e junta o resultado numa única matriz.

**Imputação pela mediana.** Substitui o valor em falta pela mediana do treino. É robusta a valores extremos (ao contrário da média), mas reduz a variabilidade e esconde que o valor faltava (o indicador de omissão recupera essa informação).

**One-hot e `handle_unknown`.** Cada categoria passa a uma coluna 0/1, sem impor uma ordem às categorias. Com `handle_unknown="ignore"`, uma categoria desconhecida dá uma linha só com zeros.

**Porque só o MLP leva escala.** A árvore divide cada atributo por um limiar (`x ≤ c`); multiplicar ou deslocar o atributo muda o `c`, mas não as divisões possíveis. O MLP calcula somas ponderadas e é treinado por gradiente: atributos com amplitudes muito diferentes (até 240 vs até 5) desequilibram os pesos e a penalização `alpha`. O `StandardScaler` faz z = (x − média do treino) / desvio-padrão do treino.

**Probabilidade numa árvore.** É a proporção de exemplos de treino de cada classe na folha onde o pedido cai. Com `min_samples_leaf=20`, cada folha tem pelo menos 20 pedidos (por exemplo, 16/20 = 0,80). Por isso há poucas probabilidades distintas e algumas coincidem com os limiares.

**Random Forest.** Muitas árvores, cada uma treinada numa amostra bootstrap do treino (com reposição; é o *bagging*) e, em cada nó, só com um subconjunto aleatório de atributos (`max_features="sqrt"` por omissão). A probabilidade é a **média** das probabilidades das árvores. Isto reduz a variância de uma árvore isolada.

**MLP.** Rede com camadas ocultas (MLP1: 8 neurónios; MLP2: 16 e 8) com ativação ReLU e uma saída logística, treinada com o otimizador Adam (valores por omissão). `alpha` é a penalização L2 dos pesos, que reduz o sobreajustamento. `n_iter_` é o número de épocas efetivamente feitas. O treino para quando a perda não melhora mais do que `tol` durante 10 épocas seguidas. Se chegar a `max_iter` sem isso acontecer, surge um `ConvergenceWarning`.

**`predict_proba` e `classes_`.** `predict_proba` devolve uma coluna por classe, pela ordem de `classes_`. Confirma-se a posição da classe 1 para não usar a coluna errada.

**Limiar vs custo e o 1/(1+4).** Se p é a probabilidade de urgente:
- prever 0 tem custo esperado 4 × p (se for urgente, é um FN);
- prever 1 tem custo esperado 1 × (1 − p) (se não for urgente, é um FP).

Compensa prever 1 quando 4p ≥ 1 − p, ou seja, quando p ≥ 1/5 = 0,20. Em geral, o limiar é custo_FP / (custo_FP + custo_FN). Isto só vale se as probabilidades estiverem bem calibradas.

**Sobreajustamento.** O modelo aprende particularidades do treino que não se repetem noutros dados. Sinal: um desempenho no treino muito melhor do que na validação (ΔF1 grande). Os modelos mais flexíveis (maior profundidade, mais camadas) são os mais expostos.

**Experiência controlada.** Muda-se um único fator e mantém-se tudo o resto. Regista-se o que se alterou, o que se esperava e porquê, o que se observou e o que se concluiu.

**Desempates.** Por ordem: maior F1 → família (árvore < RF < MLP) → configuração mais simples (ordem fixada antes) → limiar mais perto de 0,50 → menor limiar. Usam-se os valores sem arredondamento.

**PEAS.** *Performance* (critério de desempenho), *Environment* (ambiente), *Actuators* (ações) e *Sensors* (perceções). No notebook correspondem a: critério de desempenho, ambiente, ação e informação recebida.

---

## 12. Cinco alterações justificadas

> Regra geral: depois de qualquer alteração, fazer **Restart & Run All**. Se uma alteração mudar a configuração escolhida, as secções 6.3, 7, 8 e 9 mudam automaticamente, porque dependem de `ID_ESCOLHIDO` e `LIMIAR_ESCOLHIDO`. Na defesa, uma alteração serve para mostrar que se percebe o código; não muda a decisão do trabalho, que foi fixada antes do teste. Uma configuração nova conta para o limite de 9, e a tabela markdown da 5.1 tem de ser atualizada à mão. Estas alterações **não** foram feitas no notebook; foi apenas verificado, numa cópia, que o código corre sem erros.

### A1. Mudar a profundidade de uma árvore (secção 5.1, célula de `CONFIGURACOES`)

Na linha da AD3, trocar:
```python
     "hiper": {"max_depth": 8, "min_samples_leaf": 20}, "escala": False, "indicador": False, "ordem": 3},
```
por:
```python
     "hiper": {"max_depth": 6, "min_samples_leaf": 20}, "escala": False, "indicador": False, "ordem": 3},
```
**Efeito esperado.** Com menos níveis há menos folhas, por isso o F1 de treino deve descer e o ΔF1 (hoje 0,172) deve diminuir, com menos sobreajustamento. Na validação o efeito é incerto. A ordem mantém-se (6 > 4). A escolha final só muda se a nova AD3 tiver custo menor que 0,505 em algum limiar.

### A2. Mudar o limiar do modelo escolhido (nova célula na secção 6.2, a seguir à célula `resumo_custo`)

```python
prev_035 = classificar(prob_val["MLP1"], 0.35)
pd.DataFrame([avaliar(y_val.to_numpy(), prev_035, "MLP1, limiar 0,35")]).set_index("modelo")
```
**Efeito esperado.** O resultado já está na tabela da 6.2: TN 390, FP 63, FN 87, TP 60, recall 0,408, sinalização 0,205, custo 0,685.

Subir o limiar de 0,20 para 0,35 tira 80 FP mas acrescenta 47 FN. Em unidades de custo, passa de 303 para 4 × 87 + 63 = 411. Isto mostra que, com FN = 4 × FP, subir o limiar é mau negócio. Não se deve acrescentar limiares fora da grelha do enunciado (por exemplo, 0,10) à seleção.

### A3. Usar `class_weight` numa árvore (secção 5.1, célula de `CONFIGURACOES`, nova configuração)

Acrescentar a seguir à linha da AD3:
```python
    {"id": "AD4", "familia": "Árvore de decisão", "classe": DecisionTreeClassifier,
     "hiper": {"max_depth": 4, "min_samples_leaf": 20, "class_weight": "balanced"}, "escala": False, "indicador": False, "ordem": 4},
```
**Efeito esperado.** Com `balanced`, o peso de cada classe é n / (2 × n_classe): cerca de 2,04 para a classe 1 (442 urgentes) e 0,66 para a classe 0 (1 358). As proporções nas folhas passam a favorecer a classe 1, e as probabilidades sobem.

A 0,50 o recall e a taxa de sinalização devem subir, e o melhor limiar deve deslocar-se para cima. Se a estrutura da árvore fosse a mesma, o limiar 0,20 corresponderia a cerca de 0,43, porque as odds são multiplicadas por 1 358/442 ≈ 3,07. Na prática a estrutura também muda, porque a impureza passa a ser ponderada.

É uma 8.ª configuração (o limite é 9). Duplica o efeito do limiar, que é a razão por que não foi usada. O `MLPClassifier` não aceita `class_weight`.

### A4. Retirar um atributo (secção 4.1, célula de `preprocessador`)

Trocar:
```python
ATRIBUTOS_CAT = ["equipamento", "contexto", "interrupcao_total", "alternativa_disponivel", "sinal_seguranca", "periodo"]
```
por:
```python
ATRIBUTOS_CAT = ["equipamento", "contexto", "interrupcao_total", "alternativa_disponivel", "sinal_seguranca"]
```
**Efeito esperado.** Afeta **todas** as configurações, porque `ATRIBUTOS` é partilhado. Passam a ser 20 colunas em vez de 22.

No treino, `periodo` tem taxas de urgência parecidas (24,1% letivo e 25,8% não letivo), pelo que se espera pouco efeito. Na AD2, `periodo` não tem importância > 0; a AD1 deve ficar igual ou quase igual. A RF e o MLP mudam um pouco, porque são treinados de novo com outra matriz.

A coluna "atributos" das tabelas passa a dizer 9, porque usa `len(ATRIBUTOS)`.

### A5. Mudar a imputação categórica para a moda (secção 4.1, célula de `preprocessador`)

Trocar:
```python
        ("imputar", SimpleImputer(strategy="constant", fill_value="em_falta")),
```
por:
```python
        ("imputar", SimpleImputer(strategy="most_frequent")),
```
**Efeito esperado.** Os 73 vazios de `alternativa_disponivel` passam a `sim` (a moda do treino, 934). A coluna `alternativa_disponivel_em_falta` desaparece e ficam 21 colunas. A linha impressa na 4.1 passa a mostrar `['nao' 'sim']`.

No treino, os pedidos com `em_falta` têm 23,3% de urgência e os `sim` têm 17,6%. A fusão perde essa distinção, mas como afeta só 4,1% dos pedidos espera-se um efeito pequeno.

Não há fuga de informação: a moda é aprendida no treino. O texto da 4.1, que justifica `em_falta`, teria de ser atualizado. A tabela auxiliar da secção 7 continua a mostrar `em_falta`, porque faz o seu próprio `fillna`.
