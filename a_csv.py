"""Convertir los resultados de pytest en un informe CSV.

Uso:
    python -m pytest --junitxml=resultados.xml
    python a_csv.py resultados.xml informe_pruebas.csv
"""

import csv
import sys
import xml.etree.ElementTree as ET

entrada = sys.argv[1] if len(sys.argv) > 1 else "resultados.xml"
salida = sys.argv[2] if len(sys.argv) > 2 else "informe_pruebas.csv"

filas = []

for caso in ET.parse(entrada).getroot().iter("testcase"):
    if caso.find("failure") is not None or caso.find("error") is not None:
        estado = "FALLÓ"
    elif caso.find("skipped") is not None:
        estado = "OMITIDA"
    else:
        estado = "PASÓ"

    archivo = caso.get("classname", "").replace(".", "/")

    filas.append([
        archivo,
        caso.get("name"),
        estado,
        round(float(caso.get("time", 0)), 3)
    ])

with open(salida, "w", newline="", encoding="utf-8-sig") as archivo:
    escritor = csv.writer(archivo, delimiter=";")
    escritor.writerow([
        "Archivo de pruebas",
        "Prueba",
        "Resultado",
        "Segundos"
    ])
    escritor.writerows(filas)

total = len(filas)
pasaron = sum(1 for fila in filas if fila[2] == "PASÓ")

print(
    f"{total} pruebas: {pasaron} pasaron, "
    f"{total - pasaron} no pasaron. Informe: {salida}"
)