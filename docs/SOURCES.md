# Data and model provenance

This service uses the [ESCO classification](https://esco.ec.europa.eu/) of the European Commission.

## English classification · v1.2.0

The adapted snapshot contains 3,039 occupation records, 13,939 skill records and 129,004 essential or optional links. Data is attributed to the European Commission under its [ESCO reuse conditions](https://esco.ec.europa.eu/en/about-esco/faq) and [Decision 2011/833/EU](https://eur-lex.europa.eu/eli/dec/2011/833/oj). The software license does not replace those terms. The Commission has not endorsed the app, mappings or scores.

The CSVs came from this [public redistribution of the v1.2.0 English files](https://github.com/DakFu2k6/Knowledge_graph_datcom/tree/main/ESCO%20dataset%20-%20v1.2.0%20-%20classification%20-%20en%20-%20csv). The hashes below identify the bytes used. For a new release, use the [official download portal](https://esco.ec.europa.eu/en/use-esco/download) and choose Classification, English, CSV.

| Input | SHA-256 |
| --- | --- |
| occupations_en.csv | 326e766acd77de30c7f7c51c115ab288e85a2823add02c63fc49321b5d9ac104 |
| skills_en.csv | 5043b546722a252c7dac221c8436a9a9c609ddf664a24773b8175fd1ecfa453d |
| occupationSkillRelations_en.csv | 7f6fe7f1be455e0fa9a858d0fa6ecf4f0e3544a0cf4f546dc7f033a7eb5eda55 |

The importer joins rows by URI, trims whitespace, keeps titles, descriptions, occupation URIs, skill labels and aliases, and groups skill labels by relation type. The compressed catalogue drops other metadata. Project-specific term mappings and recommendations live in the engine. Only essential links contribute to coverage.

To rebuild, place the three CSVs in a local `raw` folder. Stop the server first and run from the repository root with the Python environment active.

```bash
python -m app.catalog raw
python -m app.vectors
```

When changing versions, check the counts, preferred titles in review.csv, tests and aliases. Rebuild both files together. The app verifies that the indexed role documents match the catalogue.

## Sentence Transformers

The bundled [all-MiniLM-L6-v2](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2) tokenizer and quantized ONNX export are distributed under [Apache 2.0](../model/LICENSE.txt). The files are unchanged. The project generates the normalized role vectors and implements masked mean pooling directly using NumPy.

| Model file | SHA-256 |
| --- | --- |
| [model_quint8_avx2.onnx](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2/tree/main/onnx) | b941bf19f1f1283680f449fa6a7336bb5600bdcd5f84d10ddc5cd72218a0fd21 |
| [tokenizer.json](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2/blob/main/tokenizer.json) | be50c3628f2bf5bb5e3a7f17b1f74611b2561a3a27eeab05e5aa30f411572037 |

Frontend redistribution notices are in [web/dist/NOTICE.txt](../web/dist/NOTICE.txt). The example profile and review prompts are synthetic.
