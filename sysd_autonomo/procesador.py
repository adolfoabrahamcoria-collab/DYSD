import json
from pathlib import Path


def main():
    ruta = Path(__file__).with_name("cola_tareas.json")
    cola = json.loads(ruta.read_text(encoding="utf-8"))

    departamentos = cola["departamentos"]
    if len(departamentos) != 10 or len(set(departamentos)) != 10:
        raise SystemExit("Error: se esperaban diez departamentos distintos.")

    for tarea in cola["tareas"]:
        if tarea["id"] != "TASK-001":
            continue
        if tarea["tipo"] != "verificacion_estructura":
            raise SystemExit("Error: TASK-001 tiene otro tipo de tarea.")
        if tarea.get("aprobacion_humana_requerida") is not False:
            raise SystemExit("TASK-001 requiere revisión humana.")

        print("VERIFICADO: TASK-001 y diez departamentos en la cola.")
        return

    raise SystemExit("Error: falta TASK-001 en la cola.")


if __name__ == "__main__":
    main()
