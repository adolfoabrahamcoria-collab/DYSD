"""Motor común de entregables SYSD. Sin red, sin gastos, sin publicar."""
import argparse
import csv
import hashlib
import io
import json
import re
from pathlib import Path
from datetime import datetime, timezone
from funciones import ejecutar, DATOS
from diseno_nube import render

BASE=Path(__file__).resolve().parent
NOMBRES=["Dirección General","Reparación Android","Recepción móvil y cotizaciones","Diagnóstico avanzado iPhone","Diseño Gráfico Sol","Resumen Sol Ligero","Elaboración de datos","Fechas de creación","Resumir puntos clave","Sol Ligero Charla"]
IDS=["DEP-%02d"%i for i in range(10)]
def texto(v, limite=4000):
    if not isinstance(v,str) or not v.strip() or len(v)>limite:
        raise ValueError("Texto requerido o demasiado largo")
    return v.strip()

def validar(t):
    if not isinstance(t,dict) or not re.fullmatch(r"[A-Z0-9-]{1,40}",str(t.get("id",""))):
        raise ValueError("Folio inválido")
    if t.get("departamento") not in IDS or not isinstance(t.get("entrada"),dict):
        raise ValueError("Departamento o entrada inválida")
    if t.get("publicar") is not False:
        raise ValueError("No se permite publicar")
    if t.get("ficticia") is not True:
        raise ValueError("Este piloto público solo admite pruebas ficticias")
    return t

def archivo_csv(registro):
    f=io.StringIO()
    w=csv.writer(f)
    w.writerow(["campo","valor"])
    for k,v in registro.items():
        s=str(v)
        if s.startswith(("=","+","-","@","\t","\r")): s="'"+s
        w.writerow([k,s])
    return f.getvalue()

def preparar(t):
    dep=t["departamento"]; d=t["entrada"]
    extras={}
    if dep=="DEP-04":
        if d.get("tipo")!="lona": raise ValueError("Plantilla disponible: lona")
        orden={"id":t["id"],"departamento":dep,"tipo":"lona",
               "aprobada_produccion":True,"publicar":False,
               "ancho_cm":d.get("ancho_cm"),"alto_cm":d.get("alto_cm")}
        extras["lona.svg"]=render(orden)
        r={"pieza":"Lona vectorial","medidas_cm":[orden["ancho_cm"],orden["alto_cm"]],
           "pendiente":"Logotipo oficial, contacto, inspección visual y autorización de impresión"}
    elif dep=="DEP-05":
        fuente=texto(d.get("texto"))
        limite=d.get("limite_palabras")
        if type(limite) is not int or not 1<=limite<=200: raise ValueError("Límite inválido")
        palabras=fuente.split()
        r={"extracto":" ".join(palabras[:limite]),"metodo":"Extracto literal; no síntesis semántica",
           "recortado":len(palabras)>limite}
    elif dep=="DEP-09":
        peticion=texto(d.get("mensaje_casual"))
        r={"solicitud":peticion,"respuesta":"Hola, gracias por contactar a SYSD. ¿Qué equipo o servicio necesitas revisar? Con gusto te orientamos.",
           "alcance":"Plantilla de bienvenida; no respuesta generativa libre ni envío"}
    else:
        r=ejecutar(dep,d)
        if dep=="DEP-06": extras["datos.csv"]=archivo_csv(r)
        if dep=="DEP-02": extras["recepcion.csv"]=archivo_csv(r)
    return r,extras

def markdown(t,r):
    lineas=["# "+NOMBRES[IDS.index(t["departamento"])],
             "", "Folio: "+t["id"],"Estado: PENDIENTE_REVISION",
             "Caso ficticio. No autoriza acción externa.",""]
    for k,v in r.items():
        lineas.extend(["## "+k.replace("_"," ").capitalize(), "",
           json.dumps(v,ensure_ascii=False,indent=2) if not isinstance(v,str) else v,""])
    return "\n".join(lineas)

def ejecutar_lote(ordenes,salida):
    if not isinstance(ordenes,list) or not ordenes or len(ordenes)>100: raise ValueError("Lote inválido")
    if len({t.get("id") for t in ordenes if isinstance(t,dict)})!=len(ordenes): raise ValueError("Folios duplicados")
    salida.mkdir(parents=True,exist_ok=True)
    registros=[]
    for t in ordenes:
        validar(t)
        rec={"folio":t["id"],"departamento":t["departamento"],"responsable":NOMBRES[IDS.index(t["departamento"])],
             "motor":"Plantilla local determinista","ficticia":True,"archivos":[]}
        if t.get("aprobada") is not True:
            rec["estado"]="NO_AUTORIZADA"; registros.append(rec); continue
        try:
            r,extras=preparar(t)
            archivos={"entrega.md":markdown(t,r),"resultado.json":json.dumps(r,ensure_ascii=False,indent=2),**extras}
            dest=salida/t["id"];dest.mkdir(exist_ok=True)
            for nombre,contenido in archivos.items():
                data=contenido.encode("utf-8")
                (dest/nombre).write_bytes(data)
                rec["archivos"].append({"ruta":t["id"]+"/"+nombre,"sha256":hashlib.sha256(data).hexdigest()})
            rec["estado"]="PENDIENTE_REVISION"
        except (ValueError,KeyError,TypeError,IndexError) as e:
            rec.update(estado="ERROR",detalle=type(e).__name__)
        registros.append(rec)
    informe={"fecha_utc":datetime.now(timezone.utc).isoformat(),"total":len(registros),
             "departamentos_cubiertos":sorted({r["departamento"] for r in registros if r["estado"]=="PENDIENTE_REVISION"}),
             "registros":registros}
    (salida/"manifiesto.json").write_text(json.dumps(informe,ensure_ascii=False,indent=2),encoding="utf-8")
    return informe

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--ordenes",type=Path,default=BASE/"ordenes_nube.json")
    p.add_argument("--salida",type=Path,default=BASE/"salida_nube")
    p.add_argument("--prueba-diez",action="store_true")
    a=p.parse_args()
    r=ejecutar_lote(json.loads(a.ordenes.read_text(encoding="utf-8")),a.salida)
    print(json.dumps(r,ensure_ascii=False,indent=2))
    if any(x["estado"]=="ERROR" for x in r["registros"]): raise SystemExit("Hay órdenes con error")
    if a.prueba_diez and r["departamentos_cubiertos"]!=IDS: raise SystemExit("Cobertura incompleta")
if __name__=="__main__": main()
