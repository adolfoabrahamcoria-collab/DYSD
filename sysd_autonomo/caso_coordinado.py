"""Coordinación del caso aprobado GitHub issue #10, sin API de IA de pago.

El flujo existente de main ejecuta este archivo después de los pilotos
deterministas. Esta versión no usa GEMINI_API_KEY, aunque el runner la pase.
"""
import json
from ingreso_desde_issue import procesar

if __name__ == "__main__":
    try:
        resultado = procesar()
    except Exception as exc:
        # Fail closed. Devolver error claro, sin divulgar credenciales.
        raise SystemExit("NO_VERIFICADO: lectura/procesamiento del issue #10 falló: "
                         + type(exc).__name__ + ": " + str(exc)) from None
    print(json.dumps({"folio": resultado["folio"],
                      "estado": resultado["estado"],
                      "total_departamentos": resultado["total"],
                      "motor": resultado["motor"],
                      "run_id": resultado["run_id"]}, ensure_ascii=False))
