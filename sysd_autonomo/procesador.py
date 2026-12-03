import json
import os
from pathlib import Path

ANDROID = "sol-ligero-reparacion-android"

def tarea_unica(cola, folio, tipo):
    candidatas = [t for t in cola["tareas"] if t["id"] == folio]
    if len(candidatas) != 1:
        raise ValueError(f"{folio}: se requiere una sola tarea.")
    tarea = candidatas[0]
    if tarea["tipo"] != tipo or tarea.get("aprobacion_humana_requerida") is not False:
        raise ValueError(f"{folio}: tipo inválido o requiere revisión humana.")
    return tarea

def procesar(cola):
    departamentos = cola["departamentos"]
    if not isinstance(departamentos, list) or len(departamentos) != 10 or any(not isinstance(d, str) or not d.strip() for d in departamentos) or len(set(departamentos)) != 10:
        raise ValueError("Se esperaban diez departamentos distintos.")
    estructura = tarea_unica(cola, "TASK-001", "verificacion_estructura")
    if estructura["departamento"] != "sysd-direccion-general" or estructura["departamento"] not in departamentos:
        raise ValueError("TASK-001: Dirección General no registrada.")
    android = tarea_unica(cola, "ANDROID-001", "prueba_ficticia")
    if android["departamento"] != ANDROID or ANDROID not in departamentos:
        raise ValueError("ANDROID-001: asignación incorrecta.")
    caso = android["caso"]
    if caso.get("ficticio") is not True or not isinstance(caso.get("humedad_reportada"), bool) or not caso.get("reporte"):
        raise ValueError("ANDROID-001: solo se permiten datos ficticios válidos.")
    if caso["humedad_reportada"]:
        plan = "No encender ni conectar el equipo. Priorizar la inspección segura por el taller."
    else:
        plan = "Primero preguntar por líquido, calor anormal o batería hinchada; si hay señales, no conectar. Si no hay señales de riesgo, probar con cable y cargador compatibles conocidos, cambiando un componente por vez."
    return {
        "TASK-001": {"estado": "VERIFICADO", "departamentos_reconocidos": len(departamentos), "departamentos": departamentos},
        "ANDROID-001": {"estado": "CASO_FICTICIO_PROCESADO", "departamento": ANDROID, "ficticio": True, "diagnostico_confirmado": False, "pruebas_fisicas": 0, "bloques": {
            "Observado": "Reporte del cliente ficticio: " + caso["reporte"],
            "Posible": "Accesorios, puerto o batería son hipótesis sin confirmar.",
            "Desconocido": "Modelo, estado de los accesorios y causa de la falla.",
            "Plan": plan,
            "Verificado": "Ninguna prueba física; diagnóstico pendiente."
        }}
    }

def main():
    ruta = Path(__file__).with_name("cola_tareas.json")
    try:
        resultado = procesar(json.loads(ruta.read_text(encoding="utf-8")))
    except (OSError, ValueError, TypeError, KeyError) as error:
        raise SystemExit(f"ERROR: {error}") from error
    evidencia = json.dumps(resultado, ensure_ascii=False, indent=2)
    print("VERIFICADO: TASK-001 y diez departamentos en la cola.")
    print(evidencia)
    if resumen := os.environ.get("GITHUB_STEP_SUMMARY"):
        with Path(resumen).open("a", encoding="utf-8") as salida:
            salida.write("## Evidencia del piloto SYSD\n\n```json\n" + evidencia + "\n```\n")

if __name__ == "__main__":
    main()
