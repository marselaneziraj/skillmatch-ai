# SkillMatch AI

**Explore 3,039 occupations, see which skills your CV supports and choose what to practice next.**

[Quick start](#quick-start) · [Scoring](#how-the-score-works) · [Evaluation](#evaluation) · [Data and model](docs/SOURCES.md) · [License](LICENSE)

SkillMatch AI compares an English CV with the European Commission’s ESCO classification. It pairs each detected essential skill with a phrase from the CV, ranks six occupations and turns missing evidence into a short practice plan.

| 3,039 occupations | 13,939 skills | 129,004 links | 3 matching methods |
| :---: | :---: | :---: | :---: |
| English ESCO v1.2.0 | Preferred and alternative labels | Essential and optional | Keywords, TF-IDF and MiniLM |

## Quick start

The ZIP includes a compiled React interface, a compact ESCO catalogue, the Sentence Transformers model and precomputed vectors. Installation needs internet access for dependencies. Analysis runs locally without an API key, a GPU or a notebook.

### Windows

1. Extract the ZIP into a writable folder. Install [Python 3.12 for Windows](https://www.python.org/downloads/windows/) (64-bit) with the Python launcher.
2. Double-click **start-windows.bat**. Keep the terminal open.
3. After the server starts, open **[127.0.0.1:8000](http://127.0.0.1:8000)**. Press Ctrl+C in the terminal to stop.

The launcher uses a private virtual environment and the file catalogue. To run the same steps manually in PowerShell from the extracted folder, use the following commands.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --port 8000
```

### Docker with PostgreSQL

With Docker Desktop or Docker Engine and Compose running, open a terminal at the repository root.

```bash
docker compose up --build
```

Visit [the application](http://127.0.0.1:8000) or [interactive API docs](http://127.0.0.1:8000/docs). Stop with `docker compose down`. PostgreSQL stores the versioned occupation catalogue in a named volume. The included credentials are for local development.

### Linux or macOS

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --port 8000
```

Use a modern x86-64 CPU with AVX2 for the bundled quantized model. Other architectures may require a different ONNX export and rebuilt vectors. Set `DATABASE_URL` to a PostgreSQL connection string before startup to enable the database outside Compose.

## Try it in one minute

1. Open the sample analysis. Expand **Review essential skill evidence** to see why Power BI maps to data visualisation software.
2. Select **Career matches**. Compare the three scores, then choose another occupation to recalculate the gaps.
3. Open **Learning plan**. Each week gives you one practical task for a missing skill.
4. Upload a PDF or clear the sample and paste your experience. Review the extracted text, choose a target, select **Analyze CV**, then **Download PDF**.

The sample is calculated on launch. On the reference run, **data analyst** ranked first, with evidence for **14 of 36** essential skills.

![Sample data analyst scores on a 100-point scale](docs/example.svg)

## How the score works

| Signal | Weight | Calculation |
| --- | ---: | --- |
| Keyword coverage | 40% | Fraction of the target’s essential skills found using ESCO terms and curated phrase mappings |
| TF-IDF | 20% | Cosine similarity of normalized word unigram and bigram vectors |
| Semantic similarity | 40% | Cosine similarity of normalized 384-dimensional MiniLM vectors, floored at zero for the blend |

The combined score uses unrounded inputs and is displayed out of 100. The weights are design choices. **A score of 46.6 does not mean a 46.6% chance of being hired.**

The role document combines the title, the first 450 description characters and up to 18 essential labels. Keyword coverage uses the full essential list. The encoder averages 110-word CV chunks with a 256-token limit per chunk. FAISS searches the complete role index using exact inner products. The roadmap prioritizes up to four missing essentials shared across the highest ranked roles. It uses task templates and a general exercise for unmapped skills.

## Evaluation

Run `python -m app.evaluate` from the active environment. The included [development set](data/review.csv) contains **12 synthetic profiles with provisional labels**. These are measured smoke-test results on that small set. Human review is pending.

| Method | First choice correct | Expected role in top 5 | Mean reciprocal rank |
| --- | ---: | ---: | ---: |
| Keyword coverage | 1/12 | 6/12 | 0.250 |
| TF-IDF | 3/12 | 7/12 | 0.420 |
| Semantic embeddings | 4/12 | 10/12 | 0.597 |
| Weighted combination | 4/12 | 11/12 | 0.620 |

The combined score moved one additional expected role into the top five compared with embeddings alone. Both placed the expected role first four times. The sample is too small to establish which method works best on real CVs. The evaluator assigns tied scores the last tied rank. The interface uses alphabetical order for equal scores.

### Run a manually reviewed evaluation

1. Copy `data/review.csv` to `private/review.csv` after creating the ignored `private` directory. Add diverse, consented, de-identified profiles held out from development.
2. Ask reviewers to select the most suitable ESCO title independently of model output. Resolve disagreements, exclude ambiguous examples and document exclusions.
3. Record the exact catalogue title in `expected` and a reviewer code in `reviewer`. Leave unverified rows blank in the reviewer column.
4. Run `python -m app.evaluate --file private/review.csv --reviewed`. The evaluator skips unreviewed rows and stops if none qualify.

Report sample size, occupation mix, agreement and exclusions alongside Hit@1, Hit@5 and mean reciprocal rank (the average of one divided by the expected role’s rank). The benchmark assesses occupation retrieval only. Skill extraction and roadmap quality need separate reviews.

## Architecture

```mermaid
flowchart TD
    A[React CV editor] --> B[FastAPI]
    B --> C[PDF extraction and text review]
    C --> D[Keyword coverage]
    C --> E[TF-IDF]
    C --> F[MiniLM and FAISS]
    G[ESCO catalogue] --> D
    G --> E
    G --> F
    D --> H[Weighted ranking]
    E --> H
    F --> H
    H --> I[Skill evidence and practice plan]
    I --> J[Dashboard and PDF report]
```

| Path | Responsibility |
| --- | --- |
| [app/main.py](app/main.py) | HTTP validation, PDF extraction and report creation |
| [app/engine.py](app/engine.py) | Term mappings, catalogue storage, scoring and practice tasks |
| [app/vectors.py](app/vectors.py) | Local Sentence Transformers inference through ONNX Runtime and index preparation |
| [app/catalog.py](app/catalog.py) | English ESCO CSV import |
| [web/main.jsx](web/main.jsx) | React interface and API client |
| [app/evaluate.py](app/evaluate.py) | Reproducible rank evaluation |

### Development

Use Python 3.12 in the active environment and Node.js 22 to rebuild the web bundle after editing the frontend. Commit the updated `web/dist` so the Python-only launcher stays current.

```bash
python -m pip install -r requirements-dev.txt
npm ci --prefix web
npm run build --prefix web
python -m unittest discover -s tests -v
python -m app.evaluate
```

The [CI workflow](.github/workflows/ci.yml) builds React, runs tests with PostgreSQL, prints development metrics and builds the Docker image. See [data provenance](docs/SOURCES.md) for checksums and catalogue rebuild instructions.

| Endpoint | Input | Returns |
| --- | --- | --- |
| GET /api/catalog | None | Occupation titles and example text |
| POST /api/extract | Multipart field `file` | Editable CV text |
| POST /api/analyze | JSON with `title` and `text` | Scores, gaps, matches and plan |
| POST /api/report | Same JSON | PDF attachment |

## Limits and privacy

- English text PDFs only, up to 5 MB, 12 pages and 20,000 characters. For scans or complex columns, paste and check the text manually.
- The app sends text to the FastAPI server. It does not save profiles in PostgreSQL or send CVs to a hosted model. Uploads may use temporary disk storage during processing. Clear the editor after use and handle downloaded reports privately.
- Term matching can miss paraphrases or count a negated skill. Scores do not assess experience level, credentials, job availability or proficiency. Use the results for personal exploration.
- Designed for local use. Before accepting public uploads, add authentication, TLS, resource limits, isolated PDF processing and rate limiting. Keep personal data out of Git.
- If the default port is occupied, use `--port 8001` in the manual launch command and open the matching URL.

## Attribution

This service uses the [ESCO classification](https://esco.ec.europa.eu/) of the European Commission. The bundled English v1.2.0 classification is adapted. Project code is released under the [MIT License](LICENSE). The [model](model/LICENSE.txt), ESCO data and [frontend dependencies](web/dist/NOTICE.txt) retain their own terms.
