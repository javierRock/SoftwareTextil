"""Falla la etapa CI cuando JMeter registró muestras fallidas o incompletas."""

import csv
import sys
from collections import Counter
from pathlib import Path

ESPERADAS = Counter({"Login": 20, "Prendas": 20, "Stock": 20})
LIMITE_MS = 2000


def main(ruta: Path) -> None:
    with ruta.open(encoding="utf-8", newline="") as archivo:
        muestras = list(csv.DictReader(archivo))
    conteos = Counter(muestra["label"] for muestra in muestras)
    if conteos != ESPERADAS:
        raise SystemExit(f"Muestras esperadas: {ESPERADAS}; registradas: {conteos}")
    fallidas = [
        f"{muestra['label']}: HTTP {muestra['responseCode']}, {muestra['elapsed']} ms"
        for muestra in muestras
        if muestra["success"] != "true"
        or muestra["responseCode"] != "200"
        or int(muestra["elapsed"]) >= LIMITE_MS
    ]
    if fallidas:
        raise SystemExit("\n".join(fallidas))
    print(f"{len(muestras)} muestras aprobadas (HTTP 200 y < {LIMITE_MS} ms).")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
