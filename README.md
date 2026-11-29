# Renda, raça e infraestrutura de saneamento em cidades médias brasileiras

Acervo de reprodução do artigo *Renda, raça e infraestrutura de saneamento em cidades médias brasileiras: evidências de injustiça ambiental* (revista urbe, manuscrito URBE-2026-0168, versão revisada).

Autores: Pedro Igor Galvão Gomes e Lucimara Albieri.
Licença: dados, tabelas e figuras em CC BY 4.0; scripts em MIT (ver `LICENSE`).

## O que mudou em relação ao depósito da dissertação

O depósito da dissertação ([10.5281/zenodo.17518966](https://doi.org/10.5281/zenodo.17518966)) usa a renda domiciliar per capita do Censo 2010, compatibilizada com a malha de 2022 por interpolação areal. Este acervo usa só dados do Censo 2022. A renda passa a ser o rendimento nominal mensal médio das pessoas responsáveis com rendimento por domicílio (V06004), divulgado pelo IBGE por setor censitário em 8 de maio de 2026, e a mediana (V06006) entra como sensibilidade. A interpolação deixa de ser necessária.

## Universo

São 92 cidades médias, com população urbana entre 100 mil e 500 mil habitantes em 2022, e seus 31.110 setores urbanos de situação 1, 2 e 3, dos quais 30.429 têm rendimento válido.

A população urbana de uma cidade é a soma dos residentes dos seus setores urbanos, e não a população municipal total. Quando as manchas urbanas de cidades vizinhas se tocam e a soma das populações urbanas passa de 500 mil habitantes, todas são excluídas. Quando a soma fica abaixo de 500 mil, permanecem as cidades com mais de 100 mil habitantes urbanos.

## Estrutura

| Pasta | Conteúdo |
|---|---|
| `01_dados` | Base setorial derivada (`base_integrada_2022.csv.gz`) e seu dicionário (`DICIONARIO.md`), pares de setores vizinhos (`edges.csv`), categorias de coleta de lixo, ponto de localização das 92 cidades e recortes geográficos das figuras (`*.gpkg`) |
| `02_scripts` | Scripts numerados na ordem de execução |
| `03_resultados/calculos` | Saídas do script 01: quintis, correlações, Moran e registro de execução |
| `03_resultados/tabelas_suplementares` | Tabelas S1 a S8 do artigo |
| `04_figuras` | Figuras geradas pelos scripts 04 a 08 e Figura S1 |
| `05_auditoria` | Amostras de conferência e registros de verificação |

## Scripts

| Etapa | Script | Faz |
|---|---|---|
| 00 | `00_preparar_recortes_geograficos.py` | Extrai das malhas completas os recortes pequenos usados nas figuras. Foi executado uma vez pelo autor; suas saídas já estão em `01_dados`. |
| 01 | `01_reproduzir_analises.py` | Quintis municipais, composição racial e saneamento por quintil e região, correlações de Pearson e Spearman com Benjamini–Yekutieli e I de Moran (999 permutações, semente 20261007) |
| 02 | `02_conferir_tabelas.py` | Compara as tabelas S1 a S8 com o resultado do script 01 |
| 03 | `03_conferir_rendimento_ibge.py` | Confere V06004 e V06006 com o arquivo oficial do IBGE (baixa o arquivo ou recebe `--zip`) |
| 04 | `04_graficos_quintis_e_regioes.py` | Figuras 4, 5, 6 e 8 do artigo |
| 05 | `05_figura1_exemplos_conurbacao.py` | Figura 1: três exemplos do critério de conurbação |
| 06 | `06_figura2_localizacao.py` | Figura 2 e lista numerada do Quadro 1 |
| 07 | `07_figura3_esquema_quintis.py` | Figura 3: esquema dos quintis e da agregação |
| 08 | `08_figura9_setores_palmas_mossoro.py` | Figura 9: expressão setorial em Palmas e Mossoró |

Cada script tem um cabeçalho com objetivo, entradas, saídas, transformações, critérios, suposições e limitações.

## Como reproduzir

Instale Python 3.11 ou mais recente e os pacotes de `requirements.txt`. Depois, na pasta raiz do acervo:

```
python 02_scripts/01_reproduzir_analises.py
python 02_scripts/02_conferir_tabelas.py
python 02_scripts/04_graficos_quintis_e_regioes.py
python 02_scripts/05_figura1_exemplos_conurbacao.py
python 02_scripts/06_figura2_localizacao.py
python 02_scripts/07_figura3_esquema_quintis.py
python 02_scripts/08_figura9_setores_palmas_mossoro.py
```

O script 01 leva alguns minutos por causa das permutações; use `--permutations 0` para um teste rápido. O script 02 encerra com erro se alguma tabela diferir do recalculado além de 10⁻¹⁰. Na execução de 29/11/2026, a diferença máxima foi 8,4 × 10⁻¹⁵, na Tabela S5.

## Indicadores

| Indicador | Cálculo | Unidade |
|---|---|---|
| Rendimento do setor | V06004 (sensibilidade: V06006) | R$ mensais de 2022 |
| Participação racial | V01317 a V01321 × 100 / V0001 | % de pessoas |
| Água por rede | V00111 × 100 / V00001 | % de DPPO |
| Esgotamento | (V00309 + V00310) × 100 / V00001 | % de DPPO |
| Coleta no domicílio | V00397 × 100 / V00001 | % de DPPO |
| Quintil municipal | Setores de cada cidade ordenados por V06004 e divididos em cinco grupos com o mesmo número de setores | 1 a 5 |
| Discrepância racial | Participação no quintil menos a participação no conjunto | pontos percentuais |

Nos agregados por quintil e por região, somam-se as contagens antes de calcular as proporções. Quando o IBGE omite contagens pequenas por sigilo, a base traz os limites inferior (`_lo`) e superior (`_hi`) compatíveis com os totais, e os resultados usam o ponto médio (`_mid`). O dicionário completo está em `01_dados/DICIONARIO.md`.

## Fontes

- IBGE. Censo Demográfico 2022: agregados por setores censitários (características demográficas e domiciliares; rendimento do responsável, edição de 08/05/2026; arquivo básico).
- IBGE. Malha de setores censitários com atributos (13/11/2024) e Malha Municipal 2022.
