"""Prueba integrada, ficticia, sin API ni publicaciones. No certifica IA."""
import hashlib
import json
from pathlib import Path
import tempfile
import sys
from decimal import Decimal
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "operaciones"))
import cartera_departamental as cartera
import control_calidad_diseno as diseno
from entrada_movil import crear_entrada
from buzon import procesar

def exigir(condicion, detalle):
    if not condicion:
        raise RuntimeError(detalle)

def main():
    out = ROOT / "salida_cierre_autonomia"
    out.mkdir(exist_ok=True)
    cartera_out = out / "cartera"
    resultado = cartera.procesar(cartera_out)
    exigir(resultado["total"] == resultado["entregables_validos"] == 10, "Cartera incompleta")
    for d in resultado["departamentos"]:
        exigir(hashlib.sha256((cartera_out / d["archivo"]).read_bytes()).hexdigest() == d["sha256"], "Huella distinta")
    ficha = json.loads((cartera_out / "catalogo.json").read_text(encoding="utf-8"))
    remoto = ficha["diseno_a_distancia"]
    exigir("WhatsApp privado" in remoto["recepcion"] and "boceto" in remoto["recepcion"], "Recepcion remota")
    exigir("digital" in remoto["entrega"] and len(remoto["tipos"]) == 5, "Catalogo remoto")
    protocolo = (ROOT / "protocolos" / "SYSD_REGLA_DEP04_PUBLICIDAD_LOCAL_V1.md").read_text(encoding="utf-8")
    exigir("SYSD-PERSISTENCIA-DEP04-V2" in protocolo and "No copiar archivos de clientes" in protocolo, "Protocolo remoto")
    informe = diseno.informe()
    exigir(informe["controles_basicos_ok"], "Control tecnico de diseno")
    exigir(informe["controles"]["contacto_institucional"], "Contacto incorrecto")
    exigir(informe["estado"] != "LISTO_PARA_PUBLICAR", "Aprobacion no autorizada")
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        a = crear_entrada(root, "iphone", "Prueba ficticia", "Pantalla quebrada; sin mediciones fisicas.", True)
        b = crear_entrada(root, "iphone", "Prueba ficticia", "Pantalla quebrada; sin mediciones fisicas.", True)
        exigir(a["estado"] == "REGISTRADO" and b["estado"] == "DUPLICADO" and a["id"] == b["id"], "Duplicados")
        rechazados = 0
        for mensaje, confirma in [("Ejemplo " + "000 000 0000", True), ("Ejemplo " + "0"*15, True), ("Ejemplo prueba@example.invalid", True), ("Caso ficticio", False)]:
            try:
                crear_entrada(root, "iphone", "Prueba rechazo", mensaje, confirma)
            except ValueError:
                rechazados += 1
        exigir(rechazados == 4, "Filtro de privacidad o confirmacion")
        bus = procesar(root)
        exigir(bus["total"] == 1 and bus["enrutados"] == 1 and bus["errores"] == 0, "Enrutamiento")
    # Caso del expediente; cifras ficticias no cotizacion vigente ni factura.
    casos = [("A", "483.99", "220", "905.17", "144.83", "1050"),
             ("B", "629", "250", "1077.59", "172.41", "1250"),
             ("C", "999", "250", "1422.41", "227.59", "1650")]
    fin = []
    for nombre, ins, mano, sub, iva, total in casos:
        i,m,s,v,t = map(Decimal, (ins,mano,sub,iva,total))
        exigir(s+v == t and (s*Decimal("0.16")).quantize(Decimal("0.01")) == v, "Cuadre")
        fin.append({"opcion":nombre, "costo":str(i), "mano_obra":str(m), "subtotal":str(s), "iva":str(v), "total":str(t), "margen_directo_estimado":str(s-i-m)})
    (out / "finanzas_simuladas.json").write_text(json.dumps(fin, ensure_ascii=False, indent=2), encoding="utf-8")
    reporte = {"folio":"SOL-AUTO-002", "fecha_utc":datetime.now(timezone.utc).isoformat(),
               "departamentos_reglas_validados":10, "huellas_validadas":10,
               "diseno":informe, "entrada_sandbox":"REGISTRADO Y ENRUTADO", "duplicado":"RECHAZADO",
               "entradas_invalidas_rechazadas":rechazados, "escenarios_financieros_cuadrados":3, "diseno_remoto_catalogo_y_protocolo":"VERIFICADOS",
               "llamadas_api":0, "publicaciones_clientes":0, "gastos_iniciados":0,
               "calidad_ia":"NO EVALUADA POR ESTA PRUEBA", "produccion":"NO AUTORIZADA"}
    (out / "informe.json").write_text(json.dumps(reporte, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(reporte, ensure_ascii=False))
if __name__ == "__main__":
    main()
