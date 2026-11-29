"""Genera el portal E7 y sus descargas desde artefactos académicos aprobados."""

import base64
import csv
import json
from pathlib import Path
import re
import shutil
import zipfile

import mistune

ROOT = Path(__file__).resolve().parents[2]
CANON = ROOT / "results/e7"
NOTEBOOKS = (
    "01_datos_y_exploracion.ipynb",
    "02_feature_engineering.ipynb",
    "03_modelado_y_evaluacion.ipynb",
)


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def datos_portal():
    seleccion = {item["config"]: item for item in read_json(CANON / "seleccion.json")}
    modelos = []
    with (CANON / "metricas.csv").open(encoding="utf-8", newline="") as source:
        for row in csv.DictReader(source):
            etapa = row["experimento"]
            if etapa not in {"E7", "E0", "Baseline"}:
                continue
            configuracion = seleccion[row["config"]] if etapa == "E7" else None
            tn, fp, fn, tp = (int(row[key]) for key in ("tn", "fp", "fn", "tp"))
            modelos.append({
                "id": row["config"],
                "stage": etapa,
                "family": configuracion["experimento"] if configuracion else None,
                "horizon": int(row["horizonte"]),
                "window": configuracion["ventana"] if configuracion else (
                    int(float(row["ventana"])) if row["ventana"] else None
                ),
                "threshold": float(row["umbral"]) if etapa != "Baseline" else None,
                "features": configuracion["n_features"] if configuracion else None,
                "parameters": configuracion["parametros"] if configuracion else None,
                "selected": configuracion is not None,
                "cvF1": configuracion["f1_medio"] if configuracion else None,
                "cvF2": configuracion["f2_medio"] if configuracion else None,
                "cvRecall": configuracion["recall_medio"] if configuracion else None,
                "cvSpecificity": configuracion["especificidad_media"] if configuracion else None,
                "f1": float(row["f1"]),
                "f2": float(row["f2"]),
                "precision": float(row["precision"]),
                "recall": float(row["recall"]),
                "specificity": float(row["especificidad"]),
                "balancedAccuracy": float(row["balanced_accuracy"]),
                "rocAuc": float(row["roc_auc"]),
                "averagePrecision": float(row["average_precision"]),
                "n": tn + fp + fn + tp,
                "matrix": [[tn, fp], [fn, tp]],
            })
    return {"models": modelos, **read_json(ROOT / "results/eda/portal.json")}


def run():
    source = ROOT / "reports/INFORME.md"
    public = ROOT / "web/public/academico"
    public.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, public / source.name)
    for name in NOTEBOOKS:
        notebook = read_json(ROOT / "notebooks" / name)
        for cell in notebook["cells"]:
            if cell["cell_type"] == "code":
                cell["outputs"] = []
                cell["execution_count"] = None
                cell["metadata"] = {}
        (public / name).write_text(
            json.dumps(notebook, ensure_ascii=False, indent=1) + "\n", encoding="utf-8",
        )

    render = mistune.create_markdown(escape=False, plugins=["table"])
    html = render(source.read_text(encoding="utf-8"))
    figures = sorted(set(re.findall(r'src="figuras/([\w.-]+\.png)"', html)))
    for filename in figures:
        image = ROOT / "reports/figuras" / filename
        (public / "figuras").mkdir(exist_ok=True)
        shutil.copyfile(image, public / "figuras" / filename)
        encoded = base64.b64encode(image.read_bytes()).decode("ascii")
        html = html.replace(f'src="figuras/{filename}"', f'src="data:image/png;base64,{encoded}"')

    page = (
        '<!doctype html><html lang="es"><head><meta charset="utf-8">'
        '<title>Roya de soja y clima</title><style>'
        'body{font:16px/1.6 Arial;max-width:1100px;margin:40px auto;padding:20px}'
        'img{max-width:100%}table{font-size:14px;border-collapse:collapse}'
        'td,th{padding:8px;border:1px solid #ccc}'
        '</style></head><body>' + html + '</body></html>\n'
    ).encode("utf-8")
    (public / "INFORME.html").write_bytes(page)
    with zipfile.ZipFile(public / "informe-academico.zip", "w") as archive:
        archive.writestr(zipfile.ZipInfo("INFORME.html"), page, compress_type=zipfile.ZIP_DEFLATED)

    (ROOT / "web/app/portal-data.json").write_text(
        json.dumps(datos_portal(), ensure_ascii=False, indent=2, allow_nan=False) + "\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    run()
