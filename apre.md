---
title: "Qual é o nosso lugar no universo?"
subtitle: "Uma jornada de dados pelo Ensino Superior Brasileiro (2009-2024)"
author: "Seu Nome / Engenharia de Materiais"
format:
  revealjs:
    theme: simple
    transition: slide
    slide-number: true
    width: 1600
    height: 900
    logo: logo_ufpel.png  # Se tiver
execute:
  echo: false
  warning: false
---

## Setup {visibility="hidden"}

```{python}
# Bloco de configuração invisível
# Aqui você carrega as bibliotecas e define as funções de plotagem que criamos
# Ou importa de um arquivo externo para limpar o slide.

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np

# Configuração global de estilo
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = [14, 8]

# ARQUIVOS (Ajuste os caminhos se necessário)
ARQ_CURSOS = 'serie_historica_inep_2009_2024.zip'
ARQ_IES = 'serie_historica_ies_2009_2024.csv'

# --- AQUI VOCÊ COLOCA AS FUNÇÕES QUE CRIAMOS ---
# (Por brevidade, imagine que todas as funções 'plotar_...' estão definidas aqui
# ou importadas de um módulo 'minhas_analises.py')
# from minhas_analises import * 

```

# Parte 1: O Universo em Expansão
> "Para entender nossa insignificância ou relevância, precisamos primeiro medir o todo."

## A Evolução Geral e a Anomalia de 2020
O Ensino Superior vinha crescendo, sofreu um choque em 2020, mas segue em expansão total.

```{python}
# Chame a função do Gráfico 1 (V5 - Interpolado)
# plotar_evolucao_final_interpolada(ARQ_CURSOS, ARQ_IES)
# plt.show()
```
