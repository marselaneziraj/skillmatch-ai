"""Career exploration with independent retrieval signals and inspectable evidence."""

import os
import re
from collections import defaultdict

import faiss
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

from .catalog import DATA, load
from .vectors import Encoder, documents, signature

# These phrases are project heuristics. Keep direct evidence visible for review.
ALIASES = {
    "query languages": ["SQL", "SPARQL"],
    "use databases": ["PostgreSQL", "MySQL", "SQLite", "MongoDB"],
    "data visualisation software": ["Tableau", "Power BI", "Matplotlib", "Seaborn"],
    "perform data cleansing": ["data cleaning", "cleaned data", "cleaned datasets"],
    "apply statistical analysis techniques": [
        "statistical analysis",
        "regression analysis",
    ],
    "data quality assessment": ["data quality checks", "data validation"],
    "normalise data": ["data normalization", "data normalisation"],
    "data models": ["data modeling", "data modelling"],
    "data warehouse": ["Snowflake", "BigQuery"],
    "computer programming": ["Python", "JavaScript", "C++", "TypeScript", "Java"],
    "artificial neural networks": ["neural networks", "deep learning"],
    "web programming": ["React", "Django", "Node.js", "FastAPI"],
    "use markup languages": ["HTML", "XML"],
    "style sheet languages": ["CSS"],
    "tools for software configuration management": ["Git"],
    "maintain database performance": ["query optimization", "database tuning"],
    "design database scheme": ["schema design"],
    "perform backups": ["database backups"],
    "database management systems": ["PostgreSQL", "MySQL", "SQL Server"],
    "cloud technologies": ["AWS", "Azure", "Google Cloud"],
    "use data processing techniques": ["pandas", "NumPy", "ETL"],
    "data analytics": ["data analysis"],
    "deliver visual presentation of data": ["built dashboards", "created dashboards"],
    "statistical modeling techniques": [
        "statistical modeling",
        "statistical modelling",
    ],
}
TOOLS = [
    "Python",
    "Excel",
    "Power BI",
    "Tableau",
    "SQL",
    "pandas",
    "NumPy",
    "Java",
    "JavaScript",
    "C++",
    "C#",
    "Docker",
    "Kubernetes",
    "Git",
    "React",
    "AWS",
    "PyTorch",
    "TensorFlow",
    "scikit-learn",
    "Spark",
    "FastAPI",
    "FAISS",
    "PostgreSQL",
    "machine learning",
    "MLOps",
    "Figma",
    "TypeScript",
    "Node.js",
]
TOKEN = re.compile(r"[\w]+(?:[.-]\w+)*(?:\+\+|#)?", re.UNICODE)


def words(text):
    return TOKEN.findall(text.casefold())


def catalogue():
    data = load()
    if os.getenv("DATABASE_URL"):
        import psycopg
        from psycopg.types.json import Jsonb

        with psycopg.connect(os.environ["DATABASE_URL"]) as db:
            version = signature([str(data["roles"])])
            db.execute("""CREATE TABLE IF NOT EXISTS skillmatch_catalog (
                snapshot text, uri text, role jsonb NOT NULL,
                PRIMARY KEY (snapshot, uri))""")
            db.execute("LOCK TABLE skillmatch_catalog IN EXCLUSIVE MODE")
            if not db.execute(
                "SELECT 1 FROM skillmatch_catalog WHERE snapshot=%s LIMIT 1", (version,)
            ).fetchone():
                with db.cursor().copy(
                    "COPY skillmatch_catalog (snapshot, uri, role) FROM STDIN"
                ) as stream:
                    for role in data["roles"]:
                        stream.write_row((version, role["uri"], Jsonb(role)))
            rows = db.execute(
                "SELECT role FROM skillmatch_catalog WHERE snapshot=%s", (version,)
            )
            data["roles"] = sorted(
                (row[0] for row in rows), key=lambda x: x["title"].lower()
            )
    return data


class Engine:
    def __init__(self):
        data = catalogue()
        self.roles = data["roles"]
        self.ids = {r["title"]: i for i, r in enumerate(self.roles)}
        self.lookup = defaultdict(set)
        for label, aliases in data["skills"]:
            for phrase in [
                label,
                label.split(" (")[0],
                *(a for a in aliases if len(words(a)) > 1),
                *ALIASES.get(label, []),
            ]:
                key = tuple(words(phrase))
                if 1 <= len(key) <= 12 and (
                    len(key) > 1
                    or len(key[0]) >= 3
                    or key[0] in ("c#", "ai", "c++", "hr")
                ):
                    self.lookup[key].add(label)
        docs = documents(self.roles)
        self.tfidf = TfidfVectorizer(
            stop_words="english", sublinear_tf=True, ngram_range=(1, 2)
        )
        self.matrix = self.tfidf.fit_transform(docs)
        self.encoder = Encoder()
        with np.load(DATA / "vectors.npz") as archive:
            if str(archive["signature"]) != signature(docs):
                raise ValueError("Catalogue changed. Run python -m app.vectors")
            vectors = archive["vectors"]
        self.index = faiss.IndexFlatIP(vectors.shape[1])
        self.index.add(vectors)

    def extract(self, text):
        tokens = words(text)
        evidence = {}
        phrases = set()
        for i in range(len(tokens)):
            for j in range(i + 1, min(i + 12, len(tokens)) + 1):
                key = tuple(tokens[i:j])
                hits = self.lookup.get(key)
                if hits:
                    for label in hits:
                        evidence[label] = " ".join(key)
                if j - i <= 3:
                    phrases.add(key)
        return evidence, [t for t in TOOLS if tuple(words(t)) in phrases]

    def rank(self, text):
        evidence, tools = self.extract(text)
        keyword = np.array(
            [
                sum(s in evidence for s in r["essential"]) / len(r["essential"])
                for r in self.roles
            ]
        )
        lexical = (self.matrix @ self.tfidf.transform([text]).T).toarray().ravel()
        distances, ids = self.index.search(self.encoder.profile(text), len(self.roles))
        semantic = np.zeros(len(self.roles))
        semantic[ids[0]] = distances[0]
        scores = {
            "keyword": keyword,
            "tfidf": lexical,
            "semantic": semantic,
            "combined": 0.4 * keyword + 0.2 * lexical + 0.4 * semantic.clip(0, 1),
        }
        return scores, evidence, tools

    def analyze(self, text, title):
        scores, evidence, tools = self.rank(text)
        target = self.ids[title]
        order = np.argsort(-scores["combined"], kind="stable")

        def summary(i):
            return dict(
                title=self.roles[i]["title"],
                **{k: round(float(v[i]) * 100, 1) for k, v in scores.items()},
            )

        role = self.roles[target]
        found = {s: evidence[s] for s in role["essential"] if s in evidence}
        missing = [s for s in role["essential"] if s not in found]
        nearby = [self.roles[i] for i in order[:10] if i != target]
        missing.sort(key=lambda s: -sum(s in r["essential"] for r in nearby))
        plan = []
        for skill in missing[:4]:
            task = next(
                (action for term, action in PRACTICE.items() if term in skill.lower()),
                f"Find a public example of “{skill}” in the work of a {title}. "
                "Recreate one step, document the result and request feedback.",
            )
            plan.append({"skill": skill, "task": task})
        return {
            "target": summary(target),
            "description": role["description"],
            "uri": role["uri"],
            "matches": [summary(i) for i in order[:6]],
            "tools": tools,
            "found": found,
            "extra": sorted(set(evidence) - set(found)),
            "missing": missing,
            "plan": plan,
            "total": len(role["essential"]),
        }


PRACTICE = {
    "resource description framework": "Run a SPARQL query on Wikidata for ten cities and their populations. Compare the results with a second source.",
    "manage data": "Build a small data dictionary and version two releases of a public dataset. Record changes in a changelog.",
    "digital data processing": "Write a reproducible script that converts a raw CSV to summary metrics and checks row counts.",
    "data science": "Train a baseline model on a public dataset. Compare it with a simple rule on a held-out test set.",
    "data quality": "Write checks for nulls, duplicates and invalid ranges. Publish a before-and-after table.",
    "visual": "Build a one-page dashboard from public data. Ask a reader to identify its main trend.",
    "query": "Join two public tables in SQL, aggregate by month and verify totals with a second query.",
    "statistic": "Estimate a group difference on a public dataset. Report uncertainty and sampling limits.",
    "data model": "Draw an entity diagram, identify keys and validate it against ten example records.",
    "data mining": "Explore a public dataset for recurring patterns. Test one pattern on a held-out split.",
    "ethics": "Review a public dataset for consent, bias and privacy. Write a short risk assessment.",
    "database": "Create a local database with two related tables. Add a constraint and test invalid inserts.",
    "programming": "Implement a small command-line tool and include tests for three edge cases.",
    "cloud": "Diagram a small cloud deployment and estimate monthly costs before provisioning anything.",
}
