# Grão — classificação de arroz

**Leonardo Gomes de Almeida Silva**  
PUC-Rio · Qualidade de Software, Segurança e Sistemas Inteligentes

[![Abrir no Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/LeoGomes0919/mvp-engenharia-sistemas-inteligentes/blob/main/Grao.ipynb)
[![Testes do modelo](https://github.com/LeoGomes0919/mvp-engenharia-sistemas-inteligentes/actions/workflows/testes.yml/badge.svg)](https://github.com/LeoGomes0919/mvp-engenharia-sistemas-inteligentes/actions/workflows/testes.yml)

Aplicação acadêmica que distingue Cammeo de Osmancik usando sete medidas de imagens segmentadas. O usuário pode digitar as medidas ou carregar duas amostras de referência. A imagem do grão é ilustrativa. Não há envio de fotos, persistência das entradas ou treinamento durante uma requisição.

[Notebook com resultados](Grao.ipynb) · [Demonstração legendada de 41 segundos](https://github.com/LeoGomes0919/mvp-engenharia-sistemas-inteligentes/raw/refs/heads/main/Demo.mp4)

[![Aplicação classificando uma amostra de arroz como Osmancik](previa.png)](Demo.mp4)

## Executar localmente

Com Python 3.12 e terminal do macOS ou Linux, execute os comandos abaixo. Se já baixou o projeto, abra a pasta e pule os dois primeiros comandos. No Windows, ative o ambiente com `.venv\Scripts\Activate.ps1` no PowerShell.

```bash
git clone https://github.com/LeoGomes0919/mvp-engenharia-sistemas-inteligentes.git
cd mvp-engenharia-sistemas-inteligentes
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest -q
python app.py
```

Abra [http://127.0.0.1:5050](http://127.0.0.1:5050). Selecione **Amostra A** e clique em **Classificar grão** para obter Cammeo. Repita com B para obter Osmancik. O servidor de desenvolvimento é local. Encerre com Ctrl+C.

## Funcionamento

O Flask em `app.py` carrega `artefatos/modelo.joblib` uma vez. O HTML, CSS e JavaScript em `static/` são servidos pela mesma aplicação. O endpoint POST recebe JSON, valida os campos, monta o DataFrame na ordem de treino e executa o pipeline. Exemplo de consulta com o servidor em execução

```bash
curl http://127.0.0.1:5050/api/classificar -H 'Content-Type: application/json' \
  -d '{"Area":15231,"Convex_Area":15617,"Major_Axis_Length":229.75,"Minor_Axis_Length":85.094,"Perimeter":525.579,"Eccentricity":0.92888,"Extent":0.5729}'
```

Resposta esperada `{"variedade":"Cammeo"}`. Dados inválidos retornam HTTP 400 e cargas acima de 4 KiB podem retornar 413. Áreas são inteiras em pixels quadrados. Eixos e perímetro são medidos em pixels. Ocupação e excentricidade são proporções. Os exemplos são linhas da base com arredondamento. Use imagens na mesma escala da base. Valores fora da distribuição de treino podem produzir previsões pouco confiáveis.

## Resultados reproduzidos com scikit-learn 1.8.0

O notebook lê a URL pública da UCI, separa 3.048 exemplos para treinamento e 762 para teste, com estratificação e semente 42. A seleção usa validação cruzada estratificada de cinco dobras com GridSearchCV e transformações dentro de cada pipeline.

| Modelo | F1 macro médio na validação | Acurácia média |
|---|---:|---:|
| SVM linear | 0,9327 | 93,41% |
| KNN | 0,9286 | 93,01% |
| Árvore | 0,9247 | 92,65% |
| Naive Bayes | 0,9212 | 92,29% |

O vencedor foi StandardScaler seguido de SVC linear com C = 3. Apenas o vencedor foi avaliado no teste independente.

| Métrica de teste | Mínimo | Resultado |
|---|---:|---:|
| Acurácia | 90% | 91,86% |
| F1 macro | 0,90 | 0,9164 |
| Recall Cammeo | 85% | 88,34% |
| Recall Osmancik | 85% | 94,50% |

## Colab e troca do modelo

1. Abra o [notebook diretamente no Google Colab](https://colab.research.google.com/github/LeoGomes0919/mvp-engenharia-sistemas-inteligentes/blob/main/Grao.ipynb). Execute todas as células em um ambiente com CPU e internet. Não é necessário instalar a aplicação.
2. Na pasta artefatos gerada pelo notebook, localize o modelo exportado. Compare a versão impressa do scikit-learn com a do serviço antes de reutilizá-lo. Para reproduzir exatamente o ambiente de treinamento local, instale as dependências fixadas e execute o notebook em um kernel Python 3.12 com Jupyter.
3. Para avaliar um candidato, mantenha intacto o arquivo de teste original. Substitua apenas o modelo por um arquivo confiável, treinado sem essas linhas e com as mesmas colunas. Rode `python -m pytest -q` antes de reiniciar a aplicação. Nunca carregue um joblib de origem desconhecida.
4. O PyTest confere a integridade do CSV, as métricas, a integração da API e os casos de erro. O workflow em .github/workflows/testes.yml executa a suíte em push e pull request. Configure o check validar como obrigatório na proteção da branch antes de integrar a um deploy. O projeto não inclui deploy automático.

## Segurança e privacidade

O formulário coleta apenas medidas numéricas. O servidor valida tipos, limites e relações geométricas antes da inferência. Se a aplicação passar a aceitar fotos, será necessário remover metadados de localização e separar identificadores de produtores das medições. A pseudonimização permite rastrear lotes e exige proteção da chave de associação. O relatório no notebook detalha essas limitações.

## Fonte e licença dos dados

[Rice (Cammeo and Osmancik), UCI Machine Learning Repository, 2019](https://doi.org/10.24432/C5MW4Z). Referência de Çinar e Köklü, [Classification of Rice Varieties Using Artificial Intelligence Methods](https://doi.org/10.18201/ijisae.2019355381). Dados sob [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). O arquivo teste.csv é um subconjunto estratificado convertido do ARFF para CSV. O notebook discute privacidade, pseudonimização, riscos de desserialização e limites de generalização.
