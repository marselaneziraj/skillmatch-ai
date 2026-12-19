"""Single-origin HTTP API. No CV or analysis is persisted."""

from contextlib import asynccontextmanager
from html import escape
from io import BytesIO

from fastapi import FastAPI, HTTPException, Request, UploadFile
from fastapi.responses import Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from pypdf import PdfReader
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

from .catalog import DATA, ROOT
from .engine import Engine


@asynccontextmanager
async def lifespan(app):
    app.state.engine = Engine()
    yield


app = FastAPI(title="SkillMatch AI", lifespan=lifespan)


@app.middleware("http")
async def privacy(request: Request, call_next):
    if (
        request.method == "POST"
        and int(request.headers.get("content-length", "0")) > 5_400_000
    ):
        return Response(
            '{"detail":"Request too large."}', 413, media_type="application/json"
        )
    response = await call_next(request)
    response.headers["Cache-Control"] = "no-store"
    return response


@app.get("/api/catalog")
def catalog():
    return {
        "roles": list(app.state.engine.ids),
        "example": (DATA / "example.txt").read_text(encoding="utf8"),
    }


@app.post("/api/extract")
def extract(file: UploadFile):
    raw = file.file.read(5_000_001)
    if len(raw) > 5_000_000:
        raise HTTPException(413, "Use a PDF under 5 MB.")
    if not raw.startswith(b"%PDF-"):
        raise HTTPException(422, "Choose a PDF file or paste the text.")
    try:
        pdf = PdfReader(BytesIO(raw))
        if pdf.is_encrypted or len(pdf.pages) > 12:
            raise HTTPException(422, "Use an unlocked PDF of up to 12 pages.")
        text = "\n".join(page.extract_text() or "" for page in pdf.pages).strip()
    except HTTPException:
        raise
    except Exception:  # noqa: BLE001 - malformed PDFs trigger varied parser exceptions
        raise HTTPException(
            422, "Cannot read this PDF. Paste the text instead."
        ) from None
    if len(text) < 20:
        raise HTTPException(
            422, "No readable text. Try a text-based PDF or paste the CV."
        )
    if len(text) > 20000:
        raise HTTPException(
            422, "Paste up to 20,000 characters from the most relevant sections."
        )
    return {"text": text}


class Profile(BaseModel):
    text: str = Field(max_length=20000)
    title: str = Field(max_length=200)


@app.post("/api/analyze")
def analyze(profile: Profile):
    if profile.title not in app.state.engine.ids:
        raise HTTPException(422, "Select an occupation from the catalogue.")
    if len(profile.text.strip()) < 20 or not any(c.isalpha() for c in profile.text):
        raise HTTPException(
            422, "Include at least 20 characters describing your experience."
        )
    return app.state.engine.analyze(profile.text, profile.title)


@app.post("/api/report")
def report(profile: Profile):
    r = analyze(profile)
    stream = BytesIO()
    doc = SimpleDocTemplate(
        stream,
        title="SkillMatch AI | Career analysis",
        leftMargin=48,
        rightMargin=48,
        topMargin=40,
        bottomMargin=40,
    )
    styles = getSampleStyleSheet()
    styles["Heading2"].textColor = "#087363"
    story = []

    def add(text, style="BodyText"):
        story.append(Paragraph(escape(text), styles[style]))

    add("SKILLMATCH AI    /    CAREER ANALYSIS", "Heading2")
    target = r["target"]
    add(f"{target['title'].capitalize()}  |  {target['combined']} / 100", "Heading1")
    add(
        f"Essential skills evidenced: {len(r['found'])} of {r['total']}. "
        f"Coverage {target['keyword']} x 40% + TF-IDF {target['tfidf']} x 20% + "
        f"semantic {target['semantic']} (floor 0) x 40%. Scores use unrounded values."
    )
    add(
        "This measures text similarity and keyword coverage. It cannot predict hiring or establish proficiency."
    )
    add("Detected terms", "Heading2")
    add(", ".join(r["tools"]) or "No common tool terms detected.")
    add("Essential skills and supporting phrases", "Heading2")
    for skill, phrase in r["found"].items():
        add(f'{skill}  /  "{phrase}"')
    if not r["found"]:
        add("No direct evidence found.")
    add("Check for missing evidence", "Heading2")
    add("  •  ".join(r["missing"]) or "All essential skills mentioned.")
    add("Practice plan", "Heading2")
    for i, item in enumerate(r["plan"], 1):
        add(f"Week {i}  /  {item['skill']}", "Heading3")
        add(item["task"])
    if not r["plan"]:
        add("Document a project showing your strongest skills.")
    add("Occupations to explore", "Heading2")
    for row in r["matches"]:
        add(f"{row['title']}   /   {row['combined']} points")
    story.append(Spacer(1, 18))
    add("This publication uses the ESCO classification of the European Commission.")
    add("Source: European Commission, ESCO v1.2.0, English. Adapted for SkillMatch AI.")
    add(r["uri"])
    doc.build(story)
    return Response(
        stream.getvalue(),
        media_type="application/pdf",
        headers={"Content-Disposition": 'attachment; filename="skillmatch-report.pdf"'},
    )


app.mount("/", StaticFiles(directory=ROOT / "web" / "dist", html=True), name="web")
