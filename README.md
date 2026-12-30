# Indicadores das empresas da bolsa (CVM)

[![Pipeline](https://github.com/andredx12/cvm-indicadores/actions/workflows/pipeline.yml/badge.svg)](https://github.com/andredx12/cvm-indicadores/actions/workflows/pipeline.yml)

Neste projeto eu peguei os balanços que as empresas abertas entregam à CVM desde 2023 e montei uma tabela de indicadores por empresa e trimestre: receita, lucro, margens, dívida líquida e liquidez. São 492 empresas e 15 trimestres.

**A pergunta que eu quis responder:** quantas empresas dão lucro na operação, mas perdem tudo no resultado financeiro?

![Motivos do prejuízo](figuras/motivos.png)

## O que eu encontrei

- **No 3º trimestre de 2026, 26,5% das empresas fecharam no prejuízo** (86 de 325).
- **Em 50 dessas 86, a operação deu lucro**, mas o resultado financeiro consumiu tudo.
- **Isso se repete todo trimestre.** Desde 2023, entre 13% e 18% das empresas têm o lucro da operação consumido pelo financeiro.

O resultado financeiro junta juros e variação cambial. Por isso eu não atribuo tudo ao custo da dívida.

![Empresas no prejuízo por trimestre](figuras/prejuizo.png)

## Como funciona

```mermaid
flowchart LR
    A[Zips da CVM<br/>ITR e DFP] --> B[Contas<br/>padronizadas]
    B --> C[Sem bancos<br/>e seguradoras]
    C --> D[Resultado<br/>por trimestre]
    D --> E[Indicadores]
    E --> F[Checagens<br/>contábeis]
    F --> G[DuckDB]
```

O download é em Python e as transformações são em SQL, na pasta [`sql`](sql), numeradas na ordem em que rodam. Agendei o GitHub Actions para atualizar toda semana e publicar o banco na [Release "Dados atualizados"](https://github.com/andredx12/cvm-indicadores/releases/tag/dados).

## Os problemas que eu tive que resolver

**O 4º trimestre não existe na fonte.** As empresas entregam três relatórios trimestrais e um anual. Calculei o 4º trimestre como o ano inteiro menos os 9 primeiros meses.

**Bancos usam outro plano de contas.** Na conta 3.05, uma empresa comum informa o resultado operacional, mas um banco informa outra coisa. Se eu misturasse, os indicadores sairiam errados sem dar nenhum erro. Separei pela descrição da conta de receita e deixei bancos e seguradoras de fora.

**A CVM publica linhas repetidas.** Descobri quando a minha própria checagem parou o pipeline. Quase todas eram cópias idênticas, que eu removi. Em 3 empresas a mesma conta tinha dois valores diferentes. Como não dá para saber qual é o certo, elas ficaram de fora.

**Alguns valores estão em milhares e outros em reais.** Uso a coluna de escala para converter tudo para reais.

**O mesmo grupo aparece mais de uma vez.** JBS S.A., JBS N.V. e J&F publicam balanços separados que se sobrepõem. Somar as receitas contaria em dobro, então uso só medianas e proporções.

**Empresas entram e saem da bolsa.** Para comparar trimestres, uso sempre as mesmas 325 empresas, as que têm receita em todos eles.

## Como eu confiro os dados

| Checagem | Resultado |
|---|---|
| Ativo é igual a passivo mais patrimônio | 100% dos balanços fecham |
| Os três trimestres somam o acumulado de 9 meses | 96% batem |
| Contas com valores em conflito | 3 de 525 empresas, fora da análise |

Os 4% que não somam o acumulado podem vir de empresas que corrigiram um trimestre anterior. Nesses casos, uso o valor informado em cada trimestre.

Também escrevi 12 testes com `pytest`. Eles montam arquivos no mesmo formato da CVM e conferem cada regra, sem precisar de internet.

## Limitações

- Uso só balanços consolidados. Empresas que publicam apenas o individual não aparecem.
- O 4º trimestre concentra ajustes de fim de ano, porque sai por diferença.
- Empresas com ano fiscal diferente do calendário podem ficar sem alguns trimestres.
- Isto é um estudo de dados, não uma recomendação de investimento.

## Como rodar

```bash
git clone https://github.com/andredx12/cvm-indicadores.git
cd cvm-indicadores
pip install -r requirements.txt
pytest
python src/pipeline.py
```

O download tem cerca de 170 MB. Para rodar de novo sem baixar, use `python src/pipeline.py --sem-baixar`. A análise com os gráficos está em [`notebooks/analise.ipynb`](notebooks/analise.ipynb).

## Tecnologias que usei

Python, SQL, DuckDB, pandas, pytest, Matplotlib e GitHub Actions.

## Fonte

[Dados abertos da CVM](https://dados.cvm.gov.br): formulários ITR (trimestral) e DFP (anual) das companhias abertas.

## Autor

Sou o **André Quintino**, estudante de Engenharia de Software na UMC.

[LinkedIn](https://www.linkedin.com/in/andre-quintino-dev) · [GitHub](https://github.com/andredx12) · [Kaggle](https://www.kaggle.com/andeklekkdk)
