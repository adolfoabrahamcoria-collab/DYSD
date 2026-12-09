"""Ingreso del issue público #10 con validación estricta; sin IA de pago.

Solo consume contenido publicado por el propietario y solo habilita el caso
ficticio fijo que Dirección autorizó. NUNCA interpreta instrucciones del issue.
"""
import hashlib
import json
import os
import urllib.request
from pathlib import Path

from ingreso_issue_10 import ejecutar, validar_entrada, canonico, sha256

ROOT = Path(__file__).resolve().parent
API = "https://api.github.com/repos/adolfoabrahamcoria-collab/DYSD/issues/10"
ISSUE_URL = "https://github.com/adolfoabrahamcoria-collab/DYSD/issues/10"
OWNER = "adolfoabrahamcoria-collab"
FOLIO = "SYSD-AUTO-20261209"


def validar_issue_publico(issue):
    if not isinstance(issue, dict):
        raise ValueError("Respuesta de issue inválida")
    if issue.get("number") != 10 or issue.get("state") != "open":
        raise ValueError("Issue #10 no está abierto")
    if issue.get("pull_request") or (issue.get("user") or {}).get("login") != OWNER:
        raise ValueError("Origen del issue no autorizado")
    if issue.get("html_url") != ISSUE_URL:
        raise ValueError("URL de issue inesperada")
    title = issue.get("title")
    if title != "SYSD-AUTO-20261209: encargo autónomo de aceptación":
        raise ValueError("Título de issue no corresponde al mandato")
    body = issue.get("body")
    if not isinstance(body, str) or len(body) > 12000:
        raise ValueError("Cuerpo ausente o demasiado grande")
    b = body.casefold()
    if any(phrase not in b for phrase in ("samsung", "sin carga", "modelo desconocido", "ficticio")):
        raise ValueError("Issue ya no describe el caso ficticio aprobado")
    return {
        "numero": 10,
        "url": ISSUE_URL,
        "sha256_cuerpo": hashlib.sha256(body.encode("utf-8")).hexdigest(),
        "fecha_origen": issue.get("created_at") or "NO_VERIFICADO",
        # Únicamente campos que la descripción del issue confirma: no ejecutar otras instrucciones.
        "campos_caso": {"marca": "Samsung", "modelo": "DESCONOCIDO",
                        "sintoma": "No carga", "tipo_caso": "ficticio"},
    }


def descargar_issue(urlopen=urllib.request.urlopen):
    req = urllib.request.Request(
        API,
        headers={"Accept": "application/vnd.github+json",
                 "User-Agent": "sysd-validation-issue10/1.0"},
        method="GET",
    )
    with urlopen(req, timeout=20) as resp:
        issue = json.loads(resp.read(200000).decode("utf-8"))
    return validar_issue_publico(issue)



RECIBO_PREFIJO = "SYSD-RECIBO-ISSUE10-v1\n"


def consultar_recibo(origen, entrada, urlopen=urllib.request.urlopen):
    """Busca constancia GitHub estable sin credenciales ni escritura.

    Acepta únicamente el comentario escrito por la cuenta propietaria y con
    hashes idénticos del issue y la entrada. Nunca ejecuta comentarios.
    """
    esperado = sha256(canonico(entrada))
    for pagina in range(1, 11):
        api = ("https://api.github.com/repos/adolfoabrahamcoria-collab/"
               f"DYSD/issues/10/comments?per_page=100&page={pagina}")
        req = urllib.request.Request(
            api,
            headers={"Accept": "application/vnd.github+json",
                     "User-Agent": "sysd-issue10-receipt/1.0"},
            method="GET",
        )
        with urlopen(req, timeout=20) as resp:
            lista = json.loads(resp.read(500000).decode("utf-8"))
        if not isinstance(lista, list):
            raise ValueError("Comentarios de GitHub inválidos")
        for item in lista:
            if not isinstance(item, dict) or (item.get("user") or {}).get("login") != OWNER:
                continue
            cuerpo = item.get("body") or ""
            if not cuerpo.startswith(RECIBO_PREFIJO):
                continue
            try:
                x = json.loads(cuerpo[len(RECIBO_PREFIJO):])
            except (ValueError, TypeError):
                continue
            if (isinstance(x, dict) and x.get("folio") == FOLIO
                and x.get("numero_issue") == 10
                and x.get("sha256_cuerpo") == origen["sha256_cuerpo"]
                and x.get("sha256_entrada") == esperado
                and x.get("estado") == "GENERADO_Y_ARCHIVADO"
                and isinstance(x.get("run_id"), int) and x["run_id"] > 0
                and isinstance(x.get("artefacto_id"), int) and x["artefacto_id"] > 0):
                return {"run_id": x["run_id"], "artefacto_id": x["artefacto_id"],
                        "sha256_entrada": esperado, "sha256_cuerpo": origen["sha256_cuerpo"],
                        "comentario_id": item.get("id")}
        if len(lista) < 100:
            return None
    raise ValueError("Demasiados comentarios; revisar paginación antes de generar")


def guardar_caso_coordinado(resultado, destino=None):
    """Escribe el informe en destino explícito, o junto al script en el cron.

    En tests/múltiples carpetas se evita que otra ejecución sobreescriba
    ROOT/caso_coordinado.json. Sin destino se conserva la ruta del workflow.
    """
    carpeta = Path(destino) if destino is not None else ROOT
    carpeta.mkdir(parents=True, exist_ok=True)
    salida = carpeta / "caso_coordinado.json"
    salida.write_text(json.dumps(resultado, ensure_ascii=False, indent=2) + "\n",
                      encoding="utf-8")
    return salida


def procesar(destino=None, fetcher=descargar_issue, consulta_recibo=consultar_recibo):
    # Fail closed ante red inaccesible, issue editado u origen no comprobado.
    origen = fetcher()
    # Construir la entrada SOLO a partir del issue validado; el JSON de ejemplo
    # se conserva únicamente para pruebas locales, no es fuente operativa.
    campos = origen["campos_caso"]
    entrada = {"folio": FOLIO, "issue": origen["numero"], "origen": origen["url"],
               "tipo_caso": campos["tipo_caso"], "aprobado_para_simulacion": True,
               "marca": campos["marca"], "modelo": campos["modelo"],
               "sintoma": campos["sintoma"], "pruebas_realizadas": []}
    validada = validar_entrada(entrada)
    recibo = consulta_recibo(origen, validada)
    if recibo is not None:
        resultado = {
            "folio": FOLIO, "issue": origen,
            "motor": "GitHub issue y constancia persistente, sin IA externa",
            "ejecucion": "CONSTANCIA_GITHUB_VERIFICADA",
            "estado": "SIN_CAMBIOS", "calidad_aprobada": False,
            "total": 0, "departamentos": [],
            "sha256_entrada": recibo["sha256_entrada"],
            "referencia_previa": recibo,
            "run_id": os.environ.get("GITHUB_RUN_ID", "PRUEBA_LOCAL"),
            "revision_humana": "PENDIENTE",
            "nota": "No regeneró fichas; constancia existente del mismo folio y contenido.",
        }
        guardar_caso_coordinado(resultado, destino)
        return resultado
    carpeta = Path(destino) if destino else ROOT / "salida_issue10"
    manifiesto = ejecutar(validada, carpeta)
    fichas = []
    for i in range(10):
        archivo = carpeta / f"DEP-{i:02d}.json"
        ficha = json.loads(archivo.read_text(encoding="utf-8"))
        if ficha["folio"] != FOLIO or ficha["departamento"] != f"DEP-{i:02d}":
            raise ValueError("Folio/departamento no coincide con expediente")
        fichas.append(ficha)
    resultado = {
        "folio": validada["folio"], "issue": origen,
        "motor": "Python determinista sin IA externa",
        "ejecucion": "LECTURA_GITHUB_ISSUE_VERIFICADA",
        "estado": "BORRADOR_PENDIENTE_REVISION",
        "calidad_aprobada": False,
        "conclusion": "Se comprobaron 10 borradores, NO diez agentes autónomos.",
        "total": len(fichas),
        "sha256_entrada": manifiesto["sha256_entrada"] if "sha256_entrada" in manifiesto
                          else hashlib.sha256(json.dumps(validada, sort_keys=True).encode()).hexdigest(),
        "sha256_por_departamento": {nombre: info["sha256"]
             for nombre, info in (json.loads((carpeta / "estado_issue_10.json").read_text(encoding="utf-8"))["departamentos"]).items()},
        "run_id": os.environ.get("GITHUB_RUN_ID", "PRUEBA_LOCAL"),
        "commit": os.environ.get("GITHUB_SHA", "NO_VERIFICADO"),
        "rama": os.environ.get("GITHUB_REF_NAME", "NO_VERIFICADO"),
        "departamentos": fichas,
        "pendientes": ["Dictamen Claudia", "Aprobación humana", "Integración de cola general",
                       "Registro automático de recibos requiere permiso de escritura", "Ensayo schedule real"],
    }
    guardar_caso_coordinado(resultado, destino)
    return resultado


if __name__ == "__main__":
    try:
        r = procesar()
    except (OSError, ValueError, TypeError, KeyError, UnicodeError) as exc:
        raise SystemExit(f"SYSD issue #10 BLOQUEADO: {type(exc).__name__}: {exc}") from None
    print(json.dumps({"folio": r["folio"], "estado": r["estado"], "total": r["total"],
                      "sha256_cuerpo": r["issue"]["sha256_cuerpo"]}, ensure_ascii=False))
