"""Piloto operativo con diez departamentos, entradas ficticias, sin APIs ni acciones físicas."""
import json
import os
import sys
import subprocess
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "sysd_autonomo"))
from funciones import ejecutar
from modelo_local import extraer_respuesta

CASOS = [
    ("direccion", {"solicitud_usuario":"Samsung y flyer"}, "Organiza el trabajo en departamentos y explica las entregas."),
    ("android", {"sintomas_reportados":["No carga"],"antecedentes":"humedad"}, "Elabora un procedimiento seguro de recepción y diagnóstico sin energizar el equipo mojado."),
    ("moviles", {"equipo":"Tablet","falla_reportada":"Pantalla sin imagen"}, "Entrega una ficha de recepción y cotización pendiente, sin inventar precios."),
    ("iphone", {"sintomas":["No enciende"],"historial":"agua"}, "Propón diagnóstico no destructivo y protege Face ID y datos."),
    ("diseno", {"tipo_pieza":"lona triciclo"}, "Entrega el texto y especificación de una lona SYSD de 80 x 40 cm; no afirmes generar una imagen."),
    ("resumen", {"limite_palabras":25}, "Redacta un resumen ejecutivo de 20 a 25 palabras de los datos institucionales suministrados."),
    ("datos", {"campos_solicitados":["empresa","ubicacion","lema","dato_inexistente"]}, "Entrega ficha de datos sin completar campos desconocidos."),
    ("fechas", {"consulta_temporal":"fundación"}, "Entrega una ficha cronológica con la fecha oficial proporcionada."),
    ("puntos", {"texto_o_caso":"Caso ficticio: tablet lenta; sin inspección física"}, "Escribe tres apartados con los encabezados exactos REPORTADO:, COMPROBADO: y PENDIENTE:. No afirmes inspección física."),
    ("charla", {"mensaje_casual":"Quiero organizar mis ideas de trabajo"}, "Propón una idea concreta de organización para el director."),
]

def ahora():
    return datetime.now(timezone.utc).isoformat()

def run():
    dest = ROOT / "salida_piloto_departamentos"
    dest.mkdir(exist_ok=True)
    resultados = []
    seleccion = set(filter(None, os.getenv("SYSD_SOLO", "").split(",")))
    disponibles = {f"DEP-{i:02d}" for i in range(len(CASOS))}
    if seleccion - disponibles:
        raise ValueError("Selección de departamentos desconocida")
    esperados = len(seleccion or disponibles)
    for i, (nombre, entrada, orden) in enumerate(CASOS):
        ident = f"DEP-{i:02d}"
        if seleccion and ident not in seleccion:
            continue
        item = {"departamento": ident, "nombre": nombre, "ficticio": True,
                "fecha_utc": ahora(), "existe": True, "corre": False,
                "verificado": False, "formato_ia": False, "calidad_humana": "PENDIENTE",
                "orden": orden, "entrada": entrada}
        try:
            base = ejecutar(ident, entrada)
            item["corre"] = True
            item["resultado_reglas"] = base
            prompt = ("/no_think\nDepartamento " + nombre + " de SYSD. " +
                      ("Elabora un resumen en español mexicano de 20 a 25 palabras. " if nombre == "resumen" else "Elabora un entregable en español mexicano de 45 a 90 palabras. ") +
                      
                      "Usa únicamente los datos del caso. No inventes mediciones, precios, acciones ni hechos. "
                      "Caso ficticio, no realizar acciones externas.\nORDEN: " + orden +
                      "\nDATOS: " + json.dumps(base, ensure_ascii=False) + "\nFIN DEL MENSAJE")
            cmd = [os.getenv("LLAMA_CLI", "/tmp/llama.cpp/build/bin/llama-cli"),
                   "-m", os.getenv("MODEL_FILE", "/tmp/qwen.gguf"), "-p", prompt,
                   "-n","260","-c","3072","-t","4","--single-turn","--simple-io",
                   "--no-display-prompt","--no-show-timings","--reasoning","off","--temp","0.3"]
            item["intentos"] = []
            limite = 2 if nombre in ("resumen", "puntos") else 1
            for intento in range(1, limite + 1):
                prompt_actual = prompt
                if intento > 1:
                    prompt_actual += "\nREINTENTO: respeta exactamente el formato y longitud solicitados. No añadas introducción."
                cmd_actual = cmd.copy()
                cmd_actual[cmd_actual.index("-p") + 1] = prompt_actual
                try:
                    p = subprocess.run(cmd_actual, capture_output=True, text=True, stdin=subprocess.DEVNULL,
                                       timeout=110, check=False)
                    (dest / (ident + f"-intento-{intento}-stdout.txt")).write_text(p.stdout, encoding="utf-8")
                    item["retorno_motor"] = p.returncode
                    respuesta, motivo = extraer_respuesta(p.stdout, prompt_actual) if p.returncode == 0 else ("", "error_motor")
                    if motivo == "ok" and nombre == "resumen" and not 20 <= len(respuesta.split()) <= 25:
                        motivo = "resumen_fuera_de_rango"
                    if motivo == "ok" and nombre == "puntos" and not all(x in respuesta.upper() for x in ("REPORTADO:", "COMPROBADO:", "PENDIENTE:")):
                        motivo = "faltan_apartados"
                except subprocess.TimeoutExpired:
                    respuesta, motivo = "", "timeout"
                item["intentos"].append({"numero": intento, "motivo": motivo})
                item["motivo"] = motivo
                item["formato_ia"] = motivo == "ok"
                if item["formato_ia"]:
                    item["borrador_ia"] = respuesta
                    break
        except (OSError, ValueError, TypeError, KeyError, subprocess.TimeoutExpired) as exc:
            item["motivo"] = type(exc).__name__
        # Un modelo local con formato defectuoso no debe borrar un borrador
        # determinista válido. Se conservan ambos estados sin fingir calidad IA.
        if item["formato_ia"]:
            item["estado"] = "BORRADOR_PARA_REVISION"
            item["fuente_entregable"] = "Qwen; revisión humana pendiente"
        elif item["corre"]:
            item["estado"] = "BORRADOR_REGLAS_PARA_REVISION"
            item["fuente_entregable"] = "reglas Python, NO IA"
        else:
            item["estado"] = "ERROR_SIN_ENTREGABLE"
            item["fuente_entregable"] = "ninguna"
        (dest / (ident + ".json")).write_text(json.dumps(item, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
        resultados.append({k:item.get(k) for k in ("departamento","nombre","existe","corre","verificado","formato_ia","estado","motivo","fuente_entregable")})
        print(ident, item["estado"], flush=True)
    informe = {"fecha_utc": ahora(), "total":len(resultados),
               "funciones_ejecutadas":sum(x["corre"] for x in resultados),
               "formato_ia_valido":sum(x["formato_ia"] for x in resultados),
               "calidad_verificada":0,
               "entregables_para_revision":sum(x["estado"] in ("BORRADOR_PARA_REVISION", "BORRADOR_REGLAS_PARA_REVISION") for x in resultados),
               "departamentos":resultados,
               "alcance": "seleccionado" if seleccion else "completo", "esperados": esperados,
               "nota":"Piloto ficticio: calidad IA y revisión humana pendientes. Los respaldos de reglas NO son resultados IA."}
    (dest / "estado.json").write_text(json.dumps(informe,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(informe,ensure_ascii=False),flush=True)
    # Éxito de la entrega técnica; la cobertura IA queda informada aparte, nunca aprobada.
    return 0 if informe["total"] == informe["funciones_ejecutadas"] == informe["entregables_para_revision"] == esperados else 1

if __name__ == "__main__":
    sys.exit(run())
