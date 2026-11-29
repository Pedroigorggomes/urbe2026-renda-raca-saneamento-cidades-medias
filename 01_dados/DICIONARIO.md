# Dicionário da base setorial de 2022

Uma linha representa um setor censitário. Os identificadores geográficos devem ser lidos como texto. As colunas em branco indicam valor ausente ou inaplicável ao cálculo. O arquivo de entrada mantém a ordem dos registros que resolve empates na atribuição de quintis.

| Coluna | Unidade | Definição |
|---|---|---|
| CD_SETOR | código de 15 dígitos | Identificador do setor censitário do IBGE |
| CD_MUN | código de 7 dígitos | Identificador do município do IBGE |
| NM_MUN, NM_REGIAO | nome | Município e Grande Região |
| v0001 | pessoas | População residente total do setor |
| V00001 | domicílios | Domicílios particulares permanentes ocupados (DPPO) |
| V00002 | domicílios | Domicílios particulares improvisados ocupados |
| V06004 | R$/mês | Valor médio nominal do rendimento mensal das pessoas responsáveis com rendimentos por DPPO |
| V06006 | R$/mês | Valor mediano nominal do rendimento mensal das pessoas responsáveis com rendimentos por DPPO |
| Q_setores | posição de 1 a 5 | Quintil municipal do setor classificado por V06004 positivo. Q1 corresponde aos menores valores |
| Brancos_lo, Brancos_hi, Brancos_obs | % de pessoas | Participação da categoria branca, V01317 |
| Pretos_lo, Pretos_hi, Pretos_obs | % de pessoas | Participação da categoria preta, V01318 |
| Amarelos_lo, Amarelos_hi, Amarelos_obs | % de pessoas | Participação da categoria amarela, V01319 |
| Pardos_lo, Pardos_hi, Pardos_obs | % de pessoas | Participação da categoria parda, V01320 |
| Indigena_lo, Indigena_hi, Indigena_obs | % de pessoas | Participação da categoria indígena, V01321 |
| agua_lo, agua_hi, agua_mid | % de DPPO | Utilização da rede geral de distribuição de água, V00111 |
| esgoto_lo, esgoto_hi, esgoto_mid | % de DPPO | Esgotamento por rede geral ou pluvial, ou por fossa séptica/filtro ligada à rede, V00309 + V00310 |
| lixo_lo, lixo_hi, lixo_mid | % de DPPO | Coleta de lixo no domicílio por serviço de limpeza, V00397 |

Os sufixos `lo` e `hi` identificam os limites inferior e superior compatíveis com a divulgação. Para raça, o denominador é v0001. Uma célula observada (`obs`) segue a contagem divulgada. Na presença de proteção, a categoria pode variar de zero até o saldo populacional depois de subtrair todas as contagens conhecidas. Para serviços, somam-se as modalidades divulgadas do numerador no limite inferior e subtraem-se as alternativas conhecidas dos DPPO no superior. Quando as modalidades pertinentes são integralmente conhecidas, os limites coincidem. O sufixo `mid` identifica o ponto médio dos dois limites.

Em `coleta_2022_categorias_ibge.csv`, os campos V00397–V00402 contêm contagens de DPPO por destino do lixo, conforme a parte 2 da tabela de características dos domicílios. V00397 abrange coleta no domicílio e V00398, depósito em caçamba do serviço de limpeza. As demais modalidades representam queima, enterramento, descarte em terreno baldio/encosta/área pública e outro destino. A sensibilidade de S8 usa V00397 + V00398. O símbolo X identifica uma contagem protegida.

Em `edges.csv`, CD_SETOR_1 e CD_SETOR_2 são os identificadores dos setores adjacentes. Cada linha contém uma ligação não direcionada, interna ao município. O cálculo de Moran restringe a rede às observações válidas de cada variável, exclui as ilhas e padroniza os pesos por linha.
