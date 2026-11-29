"""Verifica el contenido público de la entrega E7."""

import json
from pathlib import Path
import re
import sys
import unittest
import zipfile

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT / "web/public/academico"
sys.path.insert(0, str(ROOT / "web/tools"))
from actualizar_descargas_informe import NOTEBOOKS, datos_portal


class PortalTests(unittest.TestCase):
    def test_report_zip_and_figure_links(self):
        markdown = ROOT / "reports/INFORME.md"
        self.assertEqual(markdown.read_bytes(), (PUBLIC / "INFORME.md").read_bytes())
        with zipfile.ZipFile(PUBLIC / "informe-academico.zip") as archive:
            self.assertEqual(archive.namelist(), ["INFORME.html"])
            page = archive.read("INFORME.html")
            self.assertEqual(page, (PUBLIC / "INFORME.html").read_bytes())
        figures = re.findall(r"\(figuras/([^/)]+)\)", markdown.read_text(encoding="utf-8"))
        for figure in figures:
            self.assertEqual(
                (ROOT / "reports/figuras" / figure).read_bytes(),
                (PUBLIC / "figuras" / figure).read_bytes(),
            )
        images = BeautifulSoup(page, "html.parser", from_encoding="utf-8").find_all("img")
        self.assertEqual(len(images), len(figures))
        self.assertTrue(all(item["src"].startswith("data:image/png;base64,") for item in images))

    def test_payload_matches_e7_and_keeps_null_months(self):
        data = json.loads((ROOT / "web/app/portal-data.json").read_text(encoding="utf-8"))
        self.assertEqual(data, datos_portal())
        modelos = {m["horizon"]: m for m in data["models"] if m["selected"]}
        self.assertEqual(set(modelos), {0, 7})
        self.assertEqual((modelos[0]["id"], modelos[0]["family"], modelos[0]["threshold"],
                          modelos[0]["features"], modelos[0]["matrix"]),
                         ("LR_7d_h0", "E4-A", 0.29, 21, [[19, 10], [12, 25]]))
        self.assertEqual((modelos[7]["id"], modelos[7]["family"], modelos[7]["threshold"],
                          modelos[7]["features"], modelos[7]["matrix"]),
                         ("RF_7d_h7", "E3-A", 0.56, 7, [[20, 2], [13, 11]]))
        self.assertEqual(data["classes"], [
            {"horizon": 0, "negative": 188, "positive": 171},
            {"horizon": 7, "negative": 157, "positive": 156},
        ])
        missing = [m["month"] for m in data["coverage"] if m["negative"] is None]
        self.assertEqual(missing, [f"2025-{m:02d}" for m in range(2, 8)])

    def test_public_notebooks_share_sources_without_row_outputs(self):
        for name in NOTEBOOKS:
            esperado = json.loads((ROOT / "notebooks" / name).read_text(encoding="utf-8"))
            actual = json.loads((PUBLIC / name).read_text(encoding="utf-8"))
            self.assertEqual([c["source"] for c in actual["cells"]],
                             [c["source"] for c in esperado["cells"]])
            for cell in actual["cells"]:
                if cell["cell_type"] == "code":
                    self.assertEqual(cell["outputs"], [])
                    self.assertIsNone(cell["execution_count"])
                    self.assertEqual(cell["metadata"], {})
        self.assertEqual({p.name for p in PUBLIC.glob("*.ipynb")}, set(NOTEBOOKS))
        for item in (ROOT / "web/public").rglob("*"):
            self.assertNotIn(item.suffix, {".joblib", ".csv"})
            self.assertFalse({"models", "predictions", "raw"}.intersection(item.parts))

    def test_notebook_download_links(self):
        ui = (ROOT / "web/app/page.tsx").read_text(encoding="utf-8")
        for name in NOTEBOOKS:
            self.assertIn(f"'{name}'", ui)
            self.assertTrue((PUBLIC / name).is_file())
