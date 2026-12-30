# Indicadores das empresas da bolsa (CVM)

[![Pipeline](https://github.com/andredx12/cvm-indicadores/actions/workflows/pipeline.yml/badge.svg)](https://github.com/andredx12/cvm-indicadores/actions/workflows/pipeline.yml)

Neste projeto eu peguei os balanços que as empresas abertas entregam à CVM desde 2023 e montei uma tabela de indicadores por empresa e trimestre: receita, lucro, margens, dívida líquida e liquidez. São 492 empresas e 15 trimestres.

**A pergunta que eu quis responder:** quantas empresas dão lucro na operação, mas perdem tudo no resultado financeiro?

![Motivos do prejuízo](figuras/motivos.png)

## O que eu encontrei

- **Encontrei 26,5% das empresas no prejuízo no 3º trimestre de 2026** (86 de 325).
- **Vi que em 50 dessas 86 a operação deu lucro**, mas o resultado financeiro consumiu tudo.
- **Notei que isso se repete todo trimestre.** Desde 2023, entre 13% e 18% das empresas têm o lucro da operação consumido pelo financeiro.

O resultado financeiro junta juros e variação cambial. Por isso eu não atribuo tudo ao custo da dívida.

![Empresas no prejuízo por trimestre](figuras/prejuizo.png)

## Como eu montei

```mermaid
flowchart LR
    A[Zips da CVM<br/>ITR e DFP] --> B[Contas<br/>padronizadas]
    B --> C[Sem bancos<br/>e seguradoras]
    C --> D[Resultado<br/>por trimestre]
    D --> E[Indicadores]
    E --> F[Checagens<br/>contábeis]
    F --> G[DuckDB]
```

Fiz o download em Python e as transformações em SQL, na pasta [`sql`](sql), numeradas na ordem em que eu rodo. Agendei o GitHub Actions para atualizar toda semana e publicar o banco na [Release "Dados atualizados"](https://github.com/andredx12/cvm-indicadores/releases/tag/dados).

## Os problemas que eu tive que resolver

**Calculei o 4º trimestre, que não existe na fonte.** As empresas entregam três relatórios trimestrais e um anual. Então fiz o ano inteiro menos os 9 primeiros meses.

**Separei os bancos, que usam outro plano de contas.** Na conta 3.05, uma empresa comum informa o resultado operacional, mas um banco informa outra coisa. Se eu misturasse, os indicadores sairiam errados sem dar nenhum erro. Separei pela descrição da conta de receita e deixei bancos e seguradoras de fora.

**Tratei as linhas repetidas que a CVM publica.** Descobri quando a minha própria checagem parou o pipeline. Quase todas eram cópias idênticas, que eu removi. Em 3 empresas a mesma conta tinha dois valores diferentes. Como não tenho como saber qual é o certo, deixei elas de fora.

**Converti os valores, porque alguns estão em milhares e outros em reais.** Usei a coluna de escala para converter tudo para reais.

**Evitei contar o mesmo grupo duas vezes.** JBS S.A., JBS N.V. e J&F publicam balanços separados que se sobrepõem. Se eu somasse as receitas, contaria em dobro, então uso só medianas e proporções.

**Fixei as empresas, porque algumas entram e saem da bolsa.** Para comparar trimestres, uso sempre as mesmas 325 empresas, as que têm receita em todos eles.

## Como eu confiro os dados

| O que eu confiro | Resultado |
|---|---|
| Se o ativo é igual a passivo mais patrimônio | 100% dos balanços fecham |
| Se os três trimestres somam o acumulado de 9 meses | 96% batem |
| Se há contas com valores em conflito | 3 de 525 empresas, que deixei fora da análise |

Os 4% que não somam o acumulado podem vir de empresas que corrigiram um trimestre anterior. Nesses casos, uso o valor informado em cada trimestre.

Também escrevi 12 testes com `pytest`. Neles eu monto arquivos no mesmo formato da CVM e confiro cada regra, sem precisar de internet.

## Limitações do meu projeto

- Uso só balanços consolidados. Empresas que publicam apenas o individual não aparecem.
- Calculo o 4º trimestre por diferença, então ele concentra os ajustes de fim de ano.
- Empresas com ano fiscal diferente do calendário podem ficar sem alguns trimestres.
- Fiz este projeto para estudar dados, não para recomendar investimento.

## Como rodar o meu projeto

```bash
git clone https://github.com/andredx12/cvm-indicadores.git
cd cvm-indicadores
pip install -r requirements.txt
pytest
python src/pipeline.py
```

O download tem cerca de 170 MB. Para rodar de novo sem baixar, use `python src/pipeline.py --sem-baixar`. Deixei a análise com os gráficos em [`notebooks/analise.ipynb`](notebooks/analise.ipynb). Nela eu uso o banco pronto, sem baixar nada da CVM.

**No Kaggle:** deixei o [notebook público](https://www.kaggle.com/code/andeklekkdk/indicadores-cvm-das-empresas-da-bolsa), já com os gráficos prontos para ver.

## Tecnologias que usei

Python, SQL, DuckDB, pandas, pytest, Matplotlib e GitHub Actions.

## De onde tirei os dados

Usei os [dados abertos da CVM](https://dados.cvm.gov.br): formulários ITR (trimestral) e DFP (anual) das companhias abertas.

## Sobre mim

Sou o **André Quintino**, estudante de Engenharia de Software na UMC.

[LinkedIn](https://www.linkedin.com/in/andre-quintino-dev) · [GitHub](https://github.com/andredx12) · [Kaggle](https://www.kaggle.com/andeklekkdk)
