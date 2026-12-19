<div align="center">

# SkillMatch AI

### Intelligent Career Recommendation & Skills Gap Analysis

An explainable AI-powered platform for CV analysis, semantic occupation matching and personalized career development.

![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-20232A?style=for-the-badge&logo=react&logoColor=61DAFB)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-316192?style=for-the-badge&logo=postgresql&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white)

![Scikit-Learn](https://img.shields.io/badge/Scikit--Learn-F7931E?style=flat-square&logo=scikitlearn&logoColor=white)
![Hugging Face](https://img.shields.io/badge/Hugging%20Face-FFD21E?style=flat-square&logo=huggingface&logoColor=black)
![FAISS](https://img.shields.io/badge/FAISS-Vector%20Search-0467DF?style=flat-square)
![ONNX](https://img.shields.io/badge/ONNX-Runtime-005CED?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-16A34A?style=flat-square)
![ESCO](https://img.shields.io/badge/Dataset-ESCO%20v1.2.0-003399?style=flat-square)

[Overview](#overview) •
[Features](#key-features) •
[Architecture](#system-architecture) •
[Methodology](#matching-methodology) •
[Results](#experimental-results) •
[Installation](#getting-started) •
[License](#license)

</div>

---

## Overview

SkillMatch AI is a full-stack artificial intelligence application that analyzes CVs, identifies existing competencies and recommends occupations based on structured European labour market data.

The platform combines Natural Language Processing (NLP), semantic embeddings, information retrieval and explainable scoring to help users understand how their professional profiles align with different career paths.

Using the European Commission's ESCO classification, SkillMatch AI provides structured insights into occupational requirements, transferable skills and potential learning opportunities.

The project also investigates the effectiveness of three different matching approaches and their combination within a hybrid recommendation system.

<div align="center">

| Occupations | Skills & Competencies | Occupation–Skill Relations | Matching Methods |
|:---:|:---:|:---:|:---:|
| **3,039** | **13,939** | **129,004** | **3** |

</div>

---

## Project Objectives

- Develop an intelligent CV analysis and career recommendation system.
- Extract and normalize technical and professional skills from unstructured text.
- Investigate semantic similarity between candidate profiles and occupations.
- Compare traditional information retrieval methods with transformer-based embeddings.
- Provide transparent and interpretable matching scores.
- Generate personalized learning recommendations based on identified skill gaps.
- Enable local AI inference without external API dependencies.

---

## Key Features

| Feature | Description |
|---|---|
| **CV Parsing** | Extracts and processes text from PDF documents. |
| **Skills Identification** | Identifies technical skills, competencies and relevant terminology. |
| **Semantic Matching** | Uses transformer-based embeddings to capture contextual similarity. |
| **Career Recommendations** | Ranks occupations according to their relevance to the candidate's profile. |
| **Skills Gap Analysis** | Identifies occupational requirements without corresponding CV evidence. |
| **Explainable AI** | Provides individual matching scores and supporting skill evidence. |
| **Personalized Learning Plan** | Generates prioritized practice activities for missing competencies. |
| **PDF Reporting** | Produces downloadable career analysis reports. |
| **Interactive Dashboard** | Enables users to explore occupations and compare matching results. |
| **Local Inference** | Runs the embedding model locally without paid AI APIs. |

---

## Application Preview

### Example Career Analysis

The following visualization represents an actual application run using the included synthetic candidate profile.

![SkillMatch AI Analysis](docs/example.svg)

| Metric | Result |
|---|---:|
| Target occupation | Data Analyst |
| Essential skills identified | 14 |
| Total essential skills | 36 |
| Essential skills coverage | 38.9% |
| TF-IDF similarity | 19.9 |
| Semantic similarity | 67.7 |
| **Combined matching score** | **46.6 / 100** |

The Data Analyst occupation ranked first among the 3,039 occupations evaluated for the sample profile.

> **Interpretation:** The matching score represents textual similarity and documented skill coverage. It does not represent the probability of employment or a candidate's overall professional ability.

---

## System Architecture

SkillMatch AI follows a modular architecture that separates the presentation layer, backend services, machine learning components and occupational data.

```mermaid
flowchart TD

    A[User] --> B[React Dashboard]

    B --> C[FastAPI Backend]

    C --> D[PDF Extraction]
    D --> E[Text Processing]
    E --> F[Skills Identification]

    G[(ESCO Dataset)] --> H[Occupation Catalogue]
    I[(PostgreSQL)] --> H

    F --> J[Keyword Matching]
    E --> K[TF-IDF Similarity]
    E --> L[Semantic Embeddings]

    H --> J
    H --> K
    H --> M[FAISS Vector Index]

    L --> M

    J --> N[Hybrid Scoring Engine]
    K --> N
    M --> N

    N --> O[Career Recommendations]
    N --> P[Skills Gap Analysis]

    P --> Q[Personalized Learning Plan]

    O --> R[Analysis Dashboard]
    Q --> R

    R --> S[PDF Report]
```

### Architecture Components

| Layer | Technologies | Responsibility |
|---|---|---|
| Frontend | React, JavaScript, CSS | Interactive user interface |
| Backend | Python, FastAPI | Application logic and REST API |
| NLP | Sentence Transformers, Tokenizers | Semantic text representation |
| Machine Learning | Scikit-learn, NumPy | Feature extraction and similarity calculations |
| Vector Search | FAISS | Nearest-neighbour retrieval |
| Model Inference | ONNX Runtime | Local CPU-based inference |
| Database | PostgreSQL | Versioned occupational data storage |
| Document Processing | PyPDF, ReportLab | PDF extraction and report generation |
| Infrastructure | Docker, Docker Compose | Containerized deployment |
| Automation | GitHub Actions | Continuous integration and testing |

---

## Dataset

### European Skills, Competences, Qualifications and Occupations (ESCO)

SkillMatch AI uses the official European occupational classification developed by the European Commission.

ESCO provides a structured taxonomy connecting occupations with their corresponding skills, knowledge and competencies.

**Official dataset:** [European Commission — ESCO](https://esco.ec.europa.eu/en/use-esco/download)

| Property | Value |
|---|---|
| Dataset | ESCO |
| Version | 1.2.0 |
| Language | English |
| Occupations | 3,039 |
| Skills and competencies | 13,939 |
| Occupational relationships | 129,004 |
| Original format | CSV |
| Application format | Compressed JSON |
| Data provider | European Commission |

### Dataset Components

| File | Purpose |
|---|---|
| `occupations_en.csv` | Occupational titles, descriptions and identifiers |
| `skills_en.csv` | Skill definitions, preferred labels and alternative terminology |
| `occupationSkillRelations_en.csv` | Relationships between occupations and skills |

### Data Processing Pipeline

```mermaid
flowchart LR

    A[ESCO CSV Files] --> B[Data Cleaning]
    B --> C[URI-Based Integration]
    C --> D[Occupation-Skill Mapping]
    D --> E[Structured Catalogue]

    E --> F[Text Representation]
    F --> G[Embedding Generation]
    G --> H[FAISS Index]
```

The preprocessing pipeline performs the following operations.

1. Imports the English ESCO classification.
2. Normalizes occupational and skill terminology.
3. Integrates datasets using unique concept identifiers.
4. Separates essential and optional occupational requirements.
5. Generates structured occupation documents.
6. Computes semantic vector representations.
7. Builds the searchable occupation index.

The repository includes the processed catalogue and precomputed embeddings, allowing the application to run without manually downloading the original dataset.

For data provenance, checksums and reproducibility instructions, see [Data Sources](docs/SOURCES.md).

---

## Matching Methodology

The recommendation engine combines three complementary approaches to occupational matching.

### 1. Keyword-Based Matching

Keyword matching identifies explicit evidence of occupational skills within a candidate's CV.

The extraction process uses ESCO preferred labels, alternative terminology and curated technical skill mappings.

Examples include the following relationships.

| Detected CV Term | Associated Competency |
|---|---|
| Python | Computer programming |
| SQL | Query languages |
| PostgreSQL | Use databases |
| Power BI | Data visualisation software |
| Pandas | Use data processing techniques |
| Git | Tools for software configuration management |
| AWS | Cloud technologies |
| Deep Learning | Artificial neural networks |

Essential skill coverage is calculated as follows.

$$
S_{\text{keyword}} =
\frac{|C \cap R|}{|R|}
$$

Where:

- $C$ represents the set of skills identified in the CV.
- $R$ represents the essential skills required by an occupation.
- $C \cap R$ represents the matched essential skills.

**Strengths**

- Transparent and interpretable.
- Computationally efficient.
- Provides direct evidence for matched skills.

**Limitations**

- Sensitive to terminology and phrasing.
- Limited understanding of implicit competencies.
- Cannot independently establish proficiency.

---

### 2. TF-IDF Similarity

Term Frequency–Inverse Document Frequency (TF-IDF) captures the importance of words and phrases within documents relative to the occupational corpus.

The implementation uses unigram and bigram features, sublinear term frequency scaling and cosine similarity.

The general TF-IDF representation is defined as:

$$
\operatorname{TFIDF}(t,d) =
\operatorname{TF}(t,d)
\cdot
\operatorname{IDF}(t)
$$

The similarity between the CV and an occupation is calculated using cosine similarity.

$$
S_{\text{tfidf}} =
\frac{\mathbf{v}_{cv} \cdot \mathbf{v}_{occupation}}
{\|\mathbf{v}_{cv}\| \|\mathbf{v}_{occupation}\|}
$$

This approach gives greater importance to distinctive terminology shared between professional profiles and occupational descriptions.

---

### 3. Semantic Embedding Matching

Semantic matching uses a pretrained transformer model to capture contextual relationships between candidate profiles and occupational descriptions.

The model converts text into dense numerical representations that can be compared in a shared vector space.

| Model Property | Configuration |
|---|---|
| Model | `all-MiniLM-L6-v2` |
| Model family | Sentence Transformers |
| Embedding dimensions | 384 |
| Maximum sequence length | 256 tokens |
| Inference framework | ONNX Runtime |
| Vector search engine | FAISS |
| Similarity metric | Cosine similarity |
| Index type | IndexFlatIP |
| Execution | Local CPU inference |

**Model:** [sentence-transformers/all-MiniLM-L6-v2](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2)

The semantic processing pipeline includes:

- CV segmentation into smaller text chunks.
- Tokenization and transformer inference.
- Attention-mask-aware mean pooling.
- Vector normalization.
- Semantic comparison against precomputed occupation embeddings.
- Exact similarity search using FAISS.

Semantic matching allows the system to recognize related professional concepts even when the candidate and occupation use different vocabulary.

---

### 4. Hybrid Scoring Engine

The final recommendation system integrates the three matching approaches through a weighted scoring function.

| Matching Component | Weight |
|---|---:|
| Essential skills coverage | 40% |
| TF-IDF similarity | 20% |
| Semantic similarity | 40% |

The final score is calculated as:

$$
S_{\text{final}} =
100 \times
\left(
0.40S_{\text{keyword}} +
0.20S_{\text{tfidf}} +
0.40\max(0,S_{\text{semantic}})
\right)
$$

The weighting strategy balances explicitly documented skills, lexical relevance and contextual similarity.

The selected weights are configurable design choices and have not yet been optimized on an independently reviewed validation dataset.

The system exposes each component separately, allowing users to understand how their final score was calculated.

---

## Explainable AI

One of the central design objectives of SkillMatch AI is transparency.

Every analysis provides information about:

- Detected technical skills.
- Matched occupational requirements.
- Supporting phrases extracted from the CV.
- Essential competencies without matching evidence.
- Individual similarity scores.
- Final weighted matching scores.
- Recommended learning priorities.

### Example Skill Evidence

| Occupational Requirement | CV Evidence | Status |
|---|---|---|
| Query languages | SQL | Detected |
| Data visualisation software | Power BI | Detected |
| Data modelling | Data modeling | Detected |
| Statistical analysis techniques | Statistical analysis | Detected |
| Data normalisation | No matching phrase | Review required |

A missing match indicates that the system could not identify sufficient textual evidence for a particular competency. The user may already possess the skill and describe it differently.

---

## Personalized Learning Roadmap

SkillMatch AI generates a structured practice plan based on the selected occupation and the candidate's identified skill gaps.

Missing skills are prioritized according to their relevance across closely matched occupations, supporting the development of transferable competencies.

The system generates up to four weekly practice activities using predefined task templates.

### Illustrative Learning Plan

| Week | Learning Objective | Practical Activity |
|---|---|---|
| Week 1 | Data Quality | Develop validation checks for missing values and duplicate records. |
| Week 2 | Database Management | Design a relational database and implement integrity constraints. |
| Week 3 | Data Visualization | Build an interactive dashboard using a public dataset. |
| Week 4 | Statistical Analysis | Estimate group differences and communicate statistical uncertainty. |

Learning activities depend on the candidate's profile and selected occupation.

---

## Experimental Results

### Evaluation Objective

The evaluation investigates how effectively different matching approaches retrieve the expected occupation for a given professional profile.

The current development benchmark contains 12 synthetic candidate profiles with provisional occupation labels.

### Evaluation Metrics

| Metric | Description |
|---|---|
| Hit@1 | Frequency with which the expected occupation ranks first |
| Hit@5 | Frequency with which the expected occupation appears among the five highest-ranked results |
| Mean Reciprocal Rank | Average reciprocal position of the expected occupation |

Mean Reciprocal Rank (MRR) is calculated as:

$$
MRR =
\frac{1}{N}
\sum_{i=1}^{N}
\frac{1}{rank_i}
$$

Where $N$ represents the number of evaluated candidate profiles.

### Model Performance Comparison

| Matching Method | Hit@1 | Hit@5 | MRR |
|---|---:|---:|---:|
| Keyword Matching | 8.3% | 50.0% | 0.250 |
| TF-IDF Similarity | 25.0% | 58.3% | 0.420 |
| Semantic Embeddings | **33.3%** | 83.3% | 0.597 |
| **Hybrid Matching** | **33.3%** | **91.7%** | **0.620** |

### Key Findings

- Semantic embeddings achieved higher retrieval performance than keyword and TF-IDF matching on the development set.
- Hybrid matching retrieved the expected occupation within the top five results for 11 of 12 profiles.
- Semantic embeddings and hybrid matching achieved the same Hit@1 result.
- The hybrid approach achieved the highest Mean Reciprocal Rank in this experiment.

### Evaluation Limitations

The current evaluation is exploratory and uses a small synthetic development dataset.

The results demonstrate application functionality and provide an initial comparison between retrieval methods. Further evaluation using independently reviewed, anonymized candidate profiles is required to assess real-world generalization.

The benchmark evaluates occupational retrieval. Skill extraction accuracy and learning recommendation quality require separate validation.

### Reproduce the Evaluation

```bash
python -m app.evaluate
```

The evaluation dataset is available in [data/review.csv](data/review.csv).

### Human-Reviewed Evaluation

The evaluation framework also supports independently reviewed occupation labels.

1. Create a local `private` directory.
2. Copy `data/review.csv` to `private/review.csv`.
3. Add consented, anonymized candidate profiles.
4. Have reviewers independently determine the most appropriate ESCO occupation.
5. Record the reference occupation and reviewer identifier.
6. Execute the reviewed evaluation.

```bash
python -m app.evaluate --file private/review.csv --reviewed
```

Unreviewed records are excluded from this evaluation mode.

---

## Getting Started

### Prerequisites

| Requirement | Version | Purpose |
|---|---|---|
| Python | 3.12 | Backend and machine learning |
| Git | Recent version | Repository management |
| Node.js | 22 | Frontend development only |
| Docker | Optional | Containerized execution |
| PostgreSQL | Optional | Persistent occupation catalogue |

The bundled application supports local CPU inference.

A compatible x86-64 processor with AVX2 support is recommended for the included quantized model.

### Clone the Repository

```bash
git clone https://github.com/marselaneziraj/skillmatch-ai.git
cd skillmatch-ai
```

### Option 1 — Windows Quick Start

Install Python 3.12 with the Python launcher and execute:

```powershell
.\start-windows.bat
```

The launcher automatically creates a virtual environment, installs the required dependencies and starts the application.

Once the server is running, open:

**http://127.0.0.1:8000**

---

### Option 2 — Manual Installation

#### Windows

```powershell
py -3.12 -m venv .venv
```

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --port 8000
```

#### Linux / macOS

```bash
python3.12 -m venv .venv
source .venv/bin/activate
```

```bash
python -m pip install -r requirements.txt
```

```bash
python -m uvicorn app.main:app --port 8000
```

Alternative CPU architectures may require a compatible ONNX model export and regenerated occupation embeddings.

---

### Option 3 — Docker Deployment

To launch the application together with PostgreSQL, run:

```bash
docker compose up --build
```

To stop the containers:

```bash
docker compose down
```

### Application Access

| Service | URL |
|---|---|
| Application Dashboard | [http://localhost:8000](http://localhost:8000) |
| Swagger API Documentation | [http://localhost:8000/docs](http://localhost:8000/docs) |
| ReDoc Documentation | [http://localhost:8000/redoc](http://localhost:8000/redoc) |

> The processed dataset, pretrained embedding model, compiled React application and occupation vectors are included in the repository. No external AI API key, GPU or notebook execution is required.

---

## Usage

1. Launch the application.
2. Explore the automatically generated sample analysis.
3. Upload a text-based PDF CV or paste professional experience.
4. Review the extracted information.
5. Select a target occupation.
6. Click **Analyze CV**.
7. Explore matching scores and identified skill gaps.
8. Compare alternative career recommendations.
9. Review the personalized learning plan.
10. Download the PDF analysis report.

### Supported Input

| Property | Specification |
|---|---|
| Document Format | PDF or plain text |
| Supported Language | English |
| Maximum File Size | 5 MB |
| Maximum PDF Length | 12 pages |
| Maximum Text Length | 20,000 characters |
| Report Format | PDF |

---

## REST API

SkillMatch AI exposes a REST API through FastAPI, with automatically generated OpenAPI documentation.

### Available Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/catalog` | Retrieve available occupations and sample profile |
| `POST` | `/api/extract` | Extract text from an uploaded PDF |
| `POST` | `/api/analyze` | Perform CV analysis and occupation matching |
| `POST` | `/api/report` | Generate a downloadable PDF report |

### Example Analysis Request

```http
POST /api/analyze
Content-Type: application/json
```

```json
{
  "title": "data analyst",
  "text": "Experienced in Python, SQL, PostgreSQL, statistical analysis, data cleaning and building interactive Power BI dashboards."
}
```

### Python API Example

```python
import json
from urllib.request import Request, urlopen

url = "http://127.0.0.1:8000/api/analyze"

profile = {
    "title": "data analyst",
    "text": (
        "Experience with Python, SQL, PostgreSQL, "
        "statistical analysis and Power BI dashboards."
    )
}

request = Request(
    url,
    data=json.dumps(profile).encode("utf-8"),
    headers={"Content-Type": "application/json"},
    method="POST"
)

with urlopen(request) as response:
    result = json.load(response)

print("Target occupation:", result["target"]["title"])
print("Matching score:", result["target"]["combined"])
print("Detected skills:", result["tools"])
print("Missing competencies:", result["missing"])

for occupation in result["matches"]:
    print(
        occupation["title"],
        occupation["combined"]
    )
```

---

## Project Structure

```text
skillmatch-ai/
│
├── .github/
│   └── workflows/
│       └── ci.yml
│
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── engine.py
│   ├── catalog.py
│   ├── vectors.py
│   └── evaluate.py
│
├── data/
│   ├── esco.json.gz
│   ├── vectors.npz
│   ├── example.txt
│   └── review.csv
│
├── model/
│   ├── model_quint8_avx2.onnx
│   ├── tokenizer.json
│   └── LICENSE.txt
│
├── web/
│   ├── dist/
│   ├── main.jsx
│   ├── style.css
│   ├── index.html
│   ├── copy.cjs
│   ├── package.json
│   └── package-lock.json
│
├── docs/
│   ├── SOURCES.md
│   └── example.svg
│
├── tests/
│   └── test_app.py
│
├── .gitignore
├── .dockerignore
├── Dockerfile
├── compose.yaml
├── requirements.txt
├── requirements-dev.txt
├── start-windows.bat
├── LICENSE
└── README.md
```

### Core Modules

| Module | Responsibility |
|---|---|
| `main.py` | API endpoints, request validation and PDF generation |
| `engine.py` | Skills extraction, hybrid scoring and career recommendations |
| `catalog.py` | ESCO data integration and preprocessing |
| `vectors.py` | Transformer inference and embedding generation |
| `evaluate.py` | Model evaluation and retrieval performance metrics |
| `main.jsx` | React dashboard and frontend API integration |
| `test_app.py` | Automated application and API tests |

---

## Development

### Install Development Dependencies

With the Python virtual environment activated, run:

```bash
python -m pip install -r requirements-dev.txt
```

### Rebuild the Frontend

```bash
npm ci --prefix web
npm run build --prefix web
```

The compiled frontend is served directly by FastAPI.

### Regenerate Occupation Embeddings

```bash
python -m app.vectors
```

### Rebuild the ESCO Catalogue

Place the original English ESCO CSV files inside a local `raw` directory.

```bash
python -m app.catalog raw
python -m app.vectors
```

Additional preprocessing instructions are available in [SOURCES.md](docs/SOURCES.md).

### PostgreSQL Configuration

The application supports an optional PostgreSQL connection through the `DATABASE_URL` environment variable.

When this variable is omitted, the application uses the bundled local occupation catalogue.

PostgreSQL stores occupational data independently from uploaded candidate profiles.

---

## Testing & Continuous Integration

The repository includes automated tests covering application functionality and input validation.

### Test Coverage

- ESCO catalogue loading.
- CV analysis and scoring consistency.
- Skill alias detection and keyword boundaries.
- Invalid input handling.
- PDF text extraction.
- PDF report generation.

### Run Automated Tests

```bash
python -m unittest discover -s tests -v
```

### Continuous Integration

The GitHub Actions workflow is configured to perform the following operations.

- Install Python and Node.js dependencies.
- Build the React application.
- Initialize a PostgreSQL test environment.
- Execute automated tests.
- Run the model evaluation pipeline.
- Build the Docker image.

Workflow configuration is available in [.github/workflows/ci.yml](.github/workflows/ci.yml).

---

## Privacy & Responsible AI

CVs frequently contain sensitive personal and professional information. SkillMatch AI is designed to support local processing and transparent career exploration.

### Privacy Considerations

- Local machine learning inference.
- No external AI API requirement.
- No permanent storage of candidate profiles in PostgreSQL.
- No intentional retention of CV analysis history.
- Temporary file handling during document processing.
- Configurable local deployment.

Uploaded documents are processed by the application server. Users should operate the application in a trusted environment and protect downloaded reports.

### Responsible Use

SkillMatch AI is designed as a career exploration and decision-support application.

Its recommendations should be interpreted alongside professional experience, qualifications, individual circumstances and human judgment.

The application should not be used as the sole basis for recruitment, candidate rejection or employment decisions.

---

## Current Limitations

- English-language occupational matching.
- Limited support for scanned documents because OCR is not implemented.
- Keyword-based extraction may miss implicit competencies.
- Skill mentions do not establish professional proficiency.
- Fixed hybrid scoring weights.
- Limited independently reviewed evaluation data.
- Learning recommendations are generated from predefined activity templates.
- Occupation recommendations do not incorporate live job vacancy or salary information.

Additional authentication, infrastructure security and upload protection would be required before public production deployment.

---

## Future Development

The following improvements are planned opportunities for further development and research.

### Artificial Intelligence

- [ ] Multilingual CV analysis.
- [ ] Albanian-language skills extraction.
- [ ] Named Entity Recognition for professional experience.
- [ ] Fine-tuned sentence transformer models.
- [ ] Automatic optimization of hybrid scoring weights.
- [ ] Cross-encoder occupation reranking.
- [ ] Context-aware skill proficiency estimation.

### Data Engineering

- [ ] Automated ESCO dataset updates.
- [ ] Integration with external labour market datasets.
- [ ] Live job vacancy matching.
- [ ] Occupational demand and salary analysis.
- [ ] Skill relationship knowledge graphs.

### Application Development

- [ ] DOCX document support.
- [ ] OCR for scanned CVs.
- [ ] User-controlled profile history.
- [ ] Interactive career progression visualization.
- [ ] Personalized course recommendations.
- [ ] Cloud deployment with secure authentication.

### Research & Evaluation

- [ ] Independently annotated evaluation dataset.
- [ ] Human evaluation of occupation recommendations.
- [ ] Precision@K and Recall@K with multiple relevance labels.
- [ ] Statistical comparison of matching approaches.
- [ ] Bias and fairness assessment.

---

## Research Potential

SkillMatch AI provides a practical foundation for research in Natural Language Processing, information retrieval and AI-assisted career development.

Potential research directions include:

- Comparative evaluation of lexical and semantic occupation matching.
- Hybrid recommendation systems for career guidance.
- Explainable artificial intelligence in recruitment technology.
- Multilingual skills extraction in low-resource languages.
- Automated competency gap identification using occupational taxonomies.

### Potential Research Title

> **A Comparative Evaluation of Lexical and Semantic Matching Approaches for Explainable Career Recommendation and Skills Gap Analysis**

---

## Technologies

| Domain | Technologies |
|---|---|
| Programming | Python, JavaScript |
| Artificial Intelligence | Sentence Transformers, MiniLM |
| Machine Learning | Scikit-learn |
| Natural Language Processing | Tokenizers, TF-IDF, Semantic Embeddings |
| Information Retrieval | FAISS, Cosine Similarity |
| Numerical Computing | NumPy |
| Backend Development | FastAPI, Uvicorn |
| Frontend Development | React, CSS, esbuild |
| Database Management | PostgreSQL |
| Model Optimization | ONNX Runtime |
| Document Processing | PyPDF, ReportLab |
| Containerization | Docker, Docker Compose |
| Testing & Automation | Unittest, GitHub Actions |
| Version Control | Git, GitHub |

---

## References

### Datasets

- [European Commission — ESCO Classification](https://esco.ec.europa.eu/)
- [ESCO Dataset Downloads](https://esco.ec.europa.eu/en/use-esco/download)

### Models and Frameworks

- [Sentence Transformers](https://www.sbert.net/)
- [All-MiniLM-L6-v2](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2)
- [FAISS](https://github.com/facebookresearch/faiss)
- [ONNX Runtime](https://onnxruntime.ai/)
- [Scikit-learn](https://scikit-learn.org/)
- [FastAPI](https://fastapi.tiangolo.com/)
- [React](https://react.dev/)

### Research Literature

Reimers, N., & Gurevych, I. (2019).  
**Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks.**  
[Research Paper](https://arxiv.org/abs/1908.10084)

Johnson, J., Douze, M., & Jégou, H. (2017).  
**Billion-scale similarity search with GPUs.**  
[Research Paper](https://arxiv.org/abs/1702.08734)

---

## License

The application source code is distributed under the [MIT License](LICENSE).

### Third-Party Resources

This service uses the [ESCO classification](https://esco.ec.europa.eu/) of the European Commission.

The included ESCO v1.2.0 English classification has been adapted for data processing and occupational matching.

The pretrained MiniLM model is distributed under the [Apache License 2.0](model/LICENSE.txt).

Additional third-party licensing information is available in:

- [Data and Model Attribution](docs/SOURCES.md)
- [Frontend Dependency Notices](web/dist/NOTICE.txt)

---

## Author

**Marsela Neziraj**

[![GitHub](https://img.shields.io/badge/GitHub-marselaneziraj-181717?style=for-the-badge&logo=github)](https://github.com/marselaneziraj)

---

<div align="center">

**SkillMatch AI**

*Explainable career recommendations through natural language processing and semantic search.*

</div>