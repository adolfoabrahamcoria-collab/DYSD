"""HAB-11: control de calidad de los borradores ficticios de SYSD.

Validación estructural independiente; NO certifica diagnósticos ni autoriza publicación.
"""
import json
from pathlib import Path

DEPARTMENTS = {f"DEP-{i:02d}" for i in range(10)}
REQUIRED = {"folio", "issue", "departamento", "estado", "calidad_aprobada", "origen", "datos"}


def revisar_caso(carpeta):
    carpeta = Path(carpeta)
    errores = []
    datos = {}
    folios, issues = set(), set()
    for dep in sorted(DEPARTMENTS):
        archivo = carpeta / (dep + ".json")
        try:
            item = json.loads(archivo.read_text(encoding="utf-8"))
            if not isinstance(item, dict):
                raise ValueError("No es un objeto")
            datos[dep] = item
        except (OSError, ValueError, UnicodeError) as exc:
            errores.append(f"{dep}: archivo ausente o JSON inválido ({type(exc).__name__})")
            continue
        if not REQUIRED.issubset(item):
            errores.append(f"{dep}: faltan campos obligatorios")
        if item.get("departamento") != dep:
            errores.append(f"{dep}: identificador incorrecto")
        if item.get("calidad_aprobada") is not False:
            errores.append(f"{dep}: no se permite aprobar automáticamente")
        folio, issue = item.get("folio"), item.get("issue")
        if not isinstance(folio, str) or not folio.strip():
            errores.append(f"{dep}: folio inválido")
        else:
            folios.add(folio)
        if type(issue) is not int or issue <= 0:
            errores.append(f"{dep}: issue inválido")
        else:
            issues.add(issue)
        contenido = item.get("datos")
        if not isinstance(contenido, dict) or not contenido:
            errores.append(f"{dep}: datos vacíos o inválidos")
            continue
        if dep == "DEP-04" and contenido.get("publicar_imprimir") is not False:
            errores.append("Diseño: publicación o impresión no bloqueada")
        if dep == "DEP-09" and contenido.get("enviado") is not False:
            errores.append("Atención: envío no bloqueado")
    if len(folios) > 1 or len(issues) > 1:
        errores.append("Inconsistencia de folio o issue entre departamentos")
    return {
        "habilidad": "HAB-11",
        "estado": "REQUIERE_CORRECCION" if errores else "APTO_PARA_REVISION_HUMANA",
        "aprobado_para_publicar": False,
        "departamentos_revisados": len(datos),
        "errores": errores,
        "alcance": "Control estructural de simulaciones; no verifica diagnóstico físico ni redacción semántica",
    }


def revisar_buzon(ruta):
    raiz = Path(ruta)
    resultados = {}
    for carpeta in sorted(raiz.glob("issue_*")):
        if carpeta.is_dir():
            resultados[carpeta.name] = revisar_caso(carpeta)
    salida = {
        "habilidad": "HAB-11",
        "casos_revisados": len(resultados),
        "resultados": resultados,
        "calidad_aprobada": False,
        "aprobado_para_publicar": False,
    }
    (raiz / "hab11_control_calidad.json").write_text(
        json.dumps(salida, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return salida


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("ruta")
    args = p.parse_args()
    resultado = revisar_buzon(args.ruta)
    print(json.dumps({"casos_revisados": resultado["casos_revisados"]}, ensure_ascii=False))
    if any(x["errores"] for x in resultado["resultados"].values()):
        raise SystemExit(1)
