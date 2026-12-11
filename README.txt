Triagem de pedidos de manutenção — instruções de execução
==========================================================

Grupo: Felipe Candido nº54698 | Kevin Bermudez nº53364 | Pedro Rego nº55221


1. Versões utilizadas
---------------------

Python 3.12.10

Bibliotecas (também em requirements.txt):
  pandas 3.1.2
  numpy 2.5.5
  matplotlib 3.11.2
  scikit-learn 1.9.1
  ipykernel 7.4.0  (para executar o notebook num kernel Jupyter)
  scipy 1.18.1, joblib 1.6.0 e threadpoolctl 3.8.0  (dependências do
  scikit-learn)

Estas oito versões estão fixadas no requirements.txt, incluindo as três
dependências do scikit-learn, para que uma nova instalação use as mesmas
versões com que os resultados foram obtidos. As restantes dependências são
instaladas automaticamente pelo pip.


2. Organização dos ficheiros
----------------------------

  projeto_triagem.ipynb     notebook com todo o trabalho (secções 1 a 9)
  Relatorio_Triagem_Grupo.pdf  relatório do trabalho
  README.txt                este ficheiro
  requirements.txt          bibliotecas e versões
  declaracao_IA.txt         declaração de utilização de IA
  dados/
    treino.csv
    validacao.csv
    teste.csv
    rotulos_teste.csv       rótulos do teste (ver nota abaixo)
  figuras/                  criada pelo notebook ao executar; contém as 5 figuras (PNG)

A pasta dados/ tem de estar ao lado do notebook. Os caminhos no notebook são
relativos. Se faltar algum dos quatro ficheiros CSV, a primeira verificação
da secção 2 dá um erro que indica o ficheiro em falta e o caminho procurado.

Nota sobre rotulos_teste.csv: os rótulos do conjunto de teste foram
disponibilizados à parte pela equipa docente. O ficheiro só é lido na
secção 9 (avaliação final no teste), depois de a decisão final estar
registada na secção 8 e de as previsões do teste estarem calculadas. Antes
disso, o notebook apenas verifica que o ficheiro existe.


3. Passos para executar
-----------------------

a) Criar um ambiente virtual com o Python 3.12.10, na pasta do projeto:
     python -m venv .venv

b) Ativar o ambiente:
     Windows:        .venv\Scripts\activate
     Linux/macOS:    source .venv/bin/activate

c) Instalar as bibliotecas:
     pip install -r requirements.txt

d) Abrir projeto_triagem.ipynb num editor com suporte para notebooks Jupyter
   (por exemplo, VS Code com a extensão Jupyter, ou Jupyter Notebook/JupyterLab
   instalados à parte).

e) Escolher como kernel o Python do ambiente criado (.venv).

f) Executar tudo de início a fim: Restart & Run All (reiniciar o kernel e
   executar todas as células).

A semente aleatória está fixada no notebook (SEED = 42), pelo que os
resultados são reprodutíveis com as versões indicadas.


4. Tempo de execução
--------------------

Medido num computador com Windows 11 e Python 3.12.10, num kernel limpo:
  - execução completa do notebook: cerca de 12 segundos;
  - criação do ambiente e instalação das bibliotecas (incluindo a
    atualização do pip e pip install -r requirements.txt): cerca de
    2,5 minutos, valor que depende da ligação à internet.
