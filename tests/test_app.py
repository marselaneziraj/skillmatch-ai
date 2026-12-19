import unittest
from io import BytesIO

from fastapi.testclient import TestClient
from pypdf import PdfReader
from reportlab.pdfgen.canvas import Canvas

from app.main import app


class ServiceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(app).__enter__()
        cls.addClassCleanup(cls.client.__exit__, None, None, None)
        cls.catalog = cls.client.get("/api/catalog").json()
        cls.body = {"text": cls.catalog["example"], "title": "data analyst"}

    def test_catalog(self):
        self.assertEqual(len(self.catalog["roles"]), 3039)
        self.assertEqual(self.client.get("/").status_code, 200)

    def test_scoring(self):
        r = self.client.post("/api/analyze", json=self.body).json()
        t = r["target"]
        self.assertEqual(r["matches"][0]["title"], "data analyst")
        self.assertEqual(len(r["found"]) + len(r["missing"]), r["total"])
        self.assertAlmostEqual(
            t["combined"],
            0.4 * t["keyword"] + 0.2 * t["tfidf"] + 0.4 * t["semantic"],
            delta=0.11,
        )
        self.assertTrue({x["skill"] for x in r["plan"]} <= set(r["missing"]))

    def test_alias_boundaries(self):
        evidence, tools = app.state.engine.extract("data MySQL JavaScript C++ Power BI")
        self.assertNotIn("statistics", evidence)
        self.assertNotIn("SQL", tools)
        self.assertNotIn("Java", tools)
        self.assertIn("C++", tools)
        self.assertEqual(evidence["data visualisation software"], "power bi")

    def test_bad_inputs(self):
        for change in [{"text": "   "}, {"title": "unknown"}, {"text": "a" * 20001}]:
            self.assertEqual(
                self.client.post("/api/analyze", json=self.body | change).status_code,
                422,
            )
        self.assertEqual(
            self.client.post(
                "/api/extract", files={"file": ("bad.pdf", b"abc")}
            ).status_code,
            422,
        )

    def test_extract(self):
        stream = BytesIO()
        canvas = Canvas(stream)
        canvas.drawString(30, 500, "Python programming and business analytics")
        canvas.save()
        result = self.client.post(
            "/api/extract", files={"file": ("test.pdf", stream.getvalue())}
        )
        self.assertIn("Python", result.json()["text"])

    def test_report(self):
        response = self.client.post("/api/report", json=self.body)
        self.assertEqual(response.headers["content-type"], "application/pdf")
        self.assertIn(
            "Data analyst", PdfReader(BytesIO(response.content)).pages[0].extract_text()
        )
