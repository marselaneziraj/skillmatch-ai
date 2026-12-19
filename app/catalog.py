"""Build the runtime catalogue from English ESCO classification CSVs."""

import csv
import gzip
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"


def rows(folder, name):
    with (folder / (name + "_en.csv")).open(encoding="utf-8-sig", newline="") as f:
        yield from csv.DictReader(f)


def build(folder):
    skills = {
        s["conceptUri"]: [s["preferredLabel"].strip(), s["altLabels"].splitlines()]
        for s in rows(folder, "skills")
    }
    roles = {
        o["conceptUri"]: {
            "title": o["preferredLabel"].strip(),
            "uri": o["conceptUri"],
            "description": o["description"].strip(),
            "essential": [],
            "optional": [],
        }
        for o in rows(folder, "occupations")
    }
    for link in rows(folder, "occupationSkillRelations"):
        roles[link["occupationUri"]][link["relationType"]].append(
            skills[link["skillUri"]][0]
        )
    result = {
        "roles": sorted(roles.values(), key=lambda r: r["title"].lower()),
        "skills": list(skills.values()),
    }
    with gzip.GzipFile(DATA / "esco.json.gz", "wb", mtime=0) as f:
        f.write(json.dumps(result, ensure_ascii=False).encode())


def load():
    return json.loads(gzip.decompress((DATA / "esco.json.gz").read_bytes()))


if __name__ == "__main__":
    build(Path(sys.argv[1]))
