"""Contratos de la entrega E7. La suite rápida trabaja con artefactos congelados."""

from importlib.metadata import version
from pathlib import Path
import platform
import sys
import tempfile
import unittest
from unittest.mock import patch

import pandas as pd
from packaging.requirements import Requirement

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from reproducir_e7 import ejecutar
from seleccionar_e7 import seleccionar_e7
from verificar_e7 import CANON, leer_json, verificar_huellas, verificar_referencia


class ReproducibilityTests(unittest.TestCase):
    def test_locked_packages_match_verified_environment(self):
        self.assertEqual(platform.python_version(), "3.12.13")
        for line in (ROOT / "requirements.txt").read_text().splitlines():
            if not line or line.startswith("#"):
                continue
            requirement = Requirement(line)
            if requirement.marker is None or requirement.marker.evaluate():
                self.assertIn(version(requirement.name), requirement.specifier, line)

    def test_frozen_e7_inputs_and_predictions(self):
        verificar_huellas()
        verificar_referencia()

    def test_partitions_and_population_without_segmented_csvs(self):
        datos = pd.read_csv(ROOT / "data/processed/muestras.csv")
        particiones = leer_json(ROOT / "data/processed/particiones.json")
        self.assertEqual(len(datos), 1580)
        self.assertFalse(datos.duplicated(["muestra_id", "ventana_dias"]).any())
        for h, esperados in [(0, (428, 359, 66)), (7, (362, 313, 46))]:
            df = datos.loc[datos.horizonte_dias.eq(h)]
            siete = df.loc[df.ventana_dias.eq(7)].set_index("muestra_id").sort_index()
            catorce = df.loc[df.ventana_dias.eq(14)].set_index("muestra_id").sort_index()
            campos = ["y", "fecha_referencia", "fecha_objetivo", "ubicacion_id"]
            pd.testing.assert_frame_equal(siete[campos], catorce[campos])
            bloques = particiones[str(h)]
            historico = bloques["historico"]
            des = set(historico["train_ids"])
            self.assertEqual((len(siete), len(des), len(historico["validation_ids"])), esperados)
            for bloque, ids in bloques.items():
                train, validacion, purga = (set(ids[c]) for c in (
                    "train_ids", "validation_ids", "purged_ids"
                ))
                self.assertTrue(train.isdisjoint(validacion | purga))
                self.assertTrue(purga.isdisjoint(validacion))
                conjunto = train | validacion | purga
                self.assertTrue(conjunto <= des if bloque != "historico" else conjunto == set(siete.index))
                ultima = pd.to_datetime(siete.loc[list(train), "fecha_objetivo"]).max()
                primera = pd.to_datetime(siete.loc[list(validacion), "fecha_referencia"]).min()
                self.assertGreater((primera - ultima).days, 14)
                fin = pd.to_datetime(catorce.loc[list(train), "ventana_fin"]).max()
                inicio = pd.to_datetime(catorce.loc[list(validacion), "ventana_inicio"]).min()
                self.assertLess(fin, inicio)

    def test_selection_isolated_from_historical_labels(self):
        candidatos = pd.DataFrame(leer_json(CANON / "seleccion.json"))
        cv = pd.DataFrame([
            dict(experimento=row.experimento, config=row.config,
                 horizonte=row.horizonte, ventana=row.ventana,
                 fold=fold, y_real=y, probabilidad=p)
            for row in candidatos.itertuples()
            for fold in (1, 2, 3)
            for y, p in [(0, 0.2), (1, 0.8)]
        ])
        historico = cv.loc[cv.fold.eq(1)].assign(fold="historico")
        juntos = pd.concat([cv, historico], ignore_index=True)
        alterados = juntos.copy()
        alterados.loc[alterados.fold.eq("historico"), "y_real"] ^= 1
        original = seleccionar_e7(juntos.loc[juntos.fold.isin([1, 2, 3])], candidatos)[-1]
        corregida = seleccionar_e7(alterados.loc[alterados.fold.isin([1, 2, 3])], candidatos)[-1]
        pd.testing.assert_frame_equal(original, corregida)
        with self.assertRaisesRegex(ValueError, "únicamente los folds"):
            seleccionar_e7(alterados, candidatos)

    def test_refuses_existing_or_outside_destination(self):
        raiz = ROOT / ".cache/reproduccion"
        raiz.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=raiz) as existente, patch("reproducir_e7.NotebookClient") as client:
            with self.assertRaises(FileExistsError):
                ejecutar(Path(existente))
            with self.assertRaises(ValueError):
                ejecutar(ROOT / "results/e7")
            client.assert_not_called()
