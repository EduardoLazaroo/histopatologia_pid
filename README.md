# Pipeline Integrado de Análise de Imagens Histopatológicas

![Pipeline Integrado de Análise de Imagens Histopatológicas](docs/thumbnail.webp)

Pipeline clássico e interpretável de Processamento Digital de Imagens para distinguir adenocarcinoma de cólon de tecido benigno em lâminas H&E do conjunto LC25000.

[![Python](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![OpenCV](https://img.shields.io/badge/OpenCV-4.x-5C3EE8?logo=opencv&logoColor=white)](https://opencv.org/)
[![scikit-learn](https://img.shields.io/badge/scikit--learn-1.x-F7931E?logo=scikit-learn&logoColor=white)](https://scikit-learn.org/)
[![Licença](https://img.shields.io/badge/licen%C3%A7a-MIT-green)](LICENSE)

> Contexto: trabalho final (Desafio 6) da disciplina de Processamento de Imagens Digitais do PPGCC, desenvolvido em 2026 durante o mestrado em Visão Computacional (UNESP).

## Sobre

Em vez de uma rede neural ponta a ponta, o projeto encadeia etapas explícitas de PDI, cada uma isolada em um experimento que gera suas próprias figuras e métricas. Isso deixa claro o que cada transformação contribui para a classificação final: representação de cor, segmentação, refinamento morfológico, descritores, seleção de atributos e classificador.

O recorte usado foi de 500 imagens (250 `colon_aca` e 250 `colon_n`, 5% de cada classe do LC25000), com resolução de 768 × 768 px. O pipeline completo levou cerca de 32 minutos nessa execução (`results/resumo.txt`). As matrizes de características ficam salvas em `results/features/`, o que permite refazer a classificação em segundos sem o dataset.

## Funcionalidades

- **Experimento 1 – HSV:** decomposição em matiz, saturação e brilho; o canal S é escolhido para as etapas seguintes.
- **Experimento 2 – Segmentação:** Multi-Otsu (3 classes) comparado à máxima entropia de Kapur.
- **Experimento 3 – Morfologia:** abertura e fechamento com elemento estruturante em disco para remover ruído e preencher buracos.
- **Experimento 4 – Características:** 30 descritores (Haralick/GLCM, estatísticas de cor RGB, dimensão fractal por box-counting e morfometria das regiões).
- **Experimento 5 – Normalização e RELIEF:** z-score e seleção das 6 características mais discriminantes.
- **Experimento 6 – Classificação:** SVM (RBF), Random Forest e k-NN com holdout estratificado 70/30 e validação cruzada estratificada de 5 folds; PCA, t-SNE, ROC e fronteira de decisão.
- **Discussão final:** relatório textual integrando os resultados (`results/discussao_final.txt`).

## Demonstração

| Segmentação Multi-Otsu | Pipeline morfológico |
|---|---|
| ![Segmentação](evidencias/exp2_segmentacao_colon_aca_img1.png) | ![Morfologia](evidencias/exp3_pipeline_morfologico_colon_aca.png) |

| Scores RELIEF | Curvas ROC |
|---|---|
| ![RELIEF](evidencias/exp5_relief_scores.png) | ![ROC](evidencias/exp6_curvas_roc.png) |

As 52 figuras geradas pelos seis experimentos estão em `results/figures/`; uma seleção fica em `evidencias/`.

## Tecnologias

| Camada | Tecnologia |
|---|---|
| Linguagem | Python 3.13 |
| Processamento de imagens | OpenCV, scikit-image, Pillow |
| Computação científica | NumPy, SciPy, pandas |
| Aprendizado de máquina | scikit-learn |
| Visualização | Matplotlib, Seaborn |

## Estrutura do projeto

```text
histopatologia_pid/
├── main.py                       # Orquestra os experimentos (--exp, --class1, --class2)
├── config.py                     # Caminhos e parâmetros de todos os experimentos
├── utils.py                      # Carga do dataset, métricas e funções de plotagem
├── experimento1_hsv.py … experimento6_classificacao.py
├── discussao_final.py            # Gera results/discussao_final.txt
├── validar_resultados.py         # Refaz a classificação a partir de results/features/
├── results/
│   ├── features/                 # Matrizes .npy (features, labels, scores RELIEF)
│   ├── figures/                  # Figuras por experimento
│   ├── discussao_final.txt
│   └── resumo.txt
├── evidencias/                   # Figuras selecionadas e log de validação
├── TUTORIAL.md                   # Explicação detalhada de cada etapa
└── PID_final_Relatorio_Publicacao.docx
```

## Como executar

### Pré-requisitos

- Python 3.10 ou superior (testado com 3.13)
- Para o pipeline completo: o dataset [LC25000](https://github.com/tampapath/lung_colon_image_set), com as pastas `colon_aca` e `colon_n` copiadas para `dataset/LC25000/`

### Instalação

```bash
git clone https://github.com/EduardoLazaroo/histopatologia_pid.git
cd histopatologia_pid
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### Validação rápida (sem o dataset)

```bash
python validar_resultados.py
```

Treina e avalia os três classificadores sobre as características já extraídas e imprime acurácia de teste, AUC e validação cruzada.

### Pipeline completo

```bash
python main.py                 # todos os experimentos (~30 min para 500 imagens)
python main.py --exp 1 2 3     # apenas alguns experimentos
python main.py --class1 colon_aca --class2 colon_n
```

As figuras e matrizes são regravadas em `results/`. Os parâmetros (canal HSV, método de segmentação, distâncias GLCM, número de features do RELIEF, classificador etc.) ficam em `config.py`.

## Resultados

Métricas obtidas com `python validar_resultados.py` sobre as features salvas (6 características selecionadas, holdout 350/150, semente 42). Os valores de teste e AUC coincidem com os gravados em `results/discussao_final.txt` e na figura de curvas ROC.

| Classificador | Acurácia (teste) | AUC (teste) | Acurácia CV 5-fold |
|---|:---:|:---:|:---:|
| **SVM (RBF, C=1, gamma=scale)** | **90,67%** | **0,960** | **90,60% ± 3,32** |
| Random Forest (100 árvores) | 86,67% | 0,950 | 89,60% ± 1,85 |
| k-NN (k=5) | 88,67% | 0,953 | 90,20% ± 1,60 |

Impacto da seleção RELIEF (SVM RBF, CV 5-fold): 91,00% ± 2,00 com as 30 características contra 90,60% ± 3,32 com apenas 6, ou seja, desempenho praticamente mantido com um quinto dos atributos.

Características selecionadas pelo RELIEF, em ordem: `color_R_mean`, `color_G_std`, `color_B_std`, `color_G_mean`, `color_R_std` e `fractal_local_dim_0`. A predominância de atributos de cor é coerente com a hipercromasia dos núcleos no adenocarcinoma; a dimensão fractal local entra como medida de irregularidade estrutural.

Limitações discutidas no relatório: variação de coloração entre laboratórios, Multi-Otsu assumindo distribuição multimodal e elemento estruturante de tamanho fixo.

## Autor

**Eduardo Lázaro** — [GitHub](https://github.com/EduardoLazaroo) · [LinkedIn](https://www.linkedin.com/in/eduardo-lazaroo/)

## Licença

Distribuído sob a licença MIT. Veja [LICENSE](LICENSE).
