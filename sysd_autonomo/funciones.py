import json
import re
from pathlib import Path

SERVICIOS = "Soporte técnico, computadoras, telefonía móvil, informática, IA y diseño gráfico"
DATOS = {"empresa":"SYSD - Soporte e IA Sol Ligero","fundacion":"2026-09-01","ubicacion":"Puruándiro, Michoacán","lema":"Tu equipo en buenas manos","servicios":SERVICIOS}

def direccion(d):
    t=d["solicitud_usuario"].lower()
    rutas=[]
    for palabras, dep in [(["android","samsung","galaxy"],"DEP-01"),(["celular","tablet","cotizar"],"DEP-02"),(["iphone"],"DEP-03"),(["flyer","lona","diseño"],"DEP-04")]:
        if any(p in t for p in palabras): rutas.append(dep)
    return {"plan_enrutamiento":rutas,"estado":"PLAN" if rutas else "PENDIENTE_REVISION"}

def diagnostico(d):
    sintomas=d.get("sintomas_reportados",d.get("sintomas",[]))
    contexto=str(d).lower()
    riesgo=any(p in contexto for p in ("humedad","mojó","mojado","líquido","agua"))
    return {"OBSERVADO":sintomas,"POSIBLE":["Falla de alimentación o periféricos"],"DESCONOCIDO":["Causa y mediciones físicas"],"PLAN":["No energizar; inspección por técnico"] if riesgo else ["Inspección visual y pruebas no destructivas con accesorios compatibles conocidos"],"VERIFICADO":[],"precio":None}

def recepcion(d):
    return {"equipo":d["equipo"],"falla_reportada":d.get("falla_reportada"),"pantalla":"DESCONOCIDO","accesorios":"DESCONOCIDO","cotizacion":"Pendiente de revisión física y tarifario"}

def iphone(d):
    r=diagnostico(d)
    r["advertencias"]=["Proteger Face ID y componentes emparejados; no restaurar sin autorización"]
    return r

def diseno(d):
    return {"pieza":d["tipo_pieza"],"medidas":"80 x 40 cm horizontal" if "triciclo" in d["tipo_pieza"].lower() else d.get("formato_dimensiones","PENDIENTE"),"paleta":["crema","café","dorado"],"estado":"BORRADOR"}

def resumen(d):
    return {"resumen_ejecutivo":" ".join((DATOS["empresa"]+". "+SERVICIOS+". "+DATOS["lema"]).split()[:max(0,int(d["limite_palabras"]))])}

def datos(d):
    return {k:DATOS.get(k,"DESCONOCIDO") for k in d["campos_solicitados"]}

def fechas(d):
    return {"fecha_fundacion_oficial":DATOS["fundacion"],"giro":SERVICIOS}

def seguimiento(d):
    return {"texto_fuente":d["texto_o_caso"],"reportado_cliente":d.get("reportado_cliente","DESCONOCIDO"),"comprobado_taller":d.get("comprobado_taller","DESCONOCIDO"),"pendiente":"Revisión humana de la ficha"}

def charla(d):
    return {"respuesta_conversacional":"¿Qué idea te gustaría desarrollar hoy?","sugerencia_creativa":"Preparar una plantilla de trabajo","estado":"PLANTILLA"}

FUNCIONES=[direccion,diagnostico,recepcion,iphone,diseno,resumen,datos,fechas,seguimiento,charla]

def ejecutar(dep, entrada):
    if not re.fullmatch(r"DEP-0[0-9]",dep): raise ValueError("Departamento inválido")
    return FUNCIONES[int(dep[-1])](entrada)

if __name__=="__main__":
    casos=[{"solicitud_usuario":"Samsung y flyer"},{"sintomas_reportados":["No carga"],"antecedentes":"humedad"},{"equipo":"Tablet"},{"sintomas":["No enciende"],"historial":"agua"},{"tipo_pieza":"lona triciclo"},{"limite_palabras":8},{"campos_solicitados":["empresa","dato_inexistente"]},{"consulta_temporal":"fundación"},{"texto_o_caso":"Cliente reporta lentitud"},{"mensaje_casual":"Hola"}]
    resultados=[ejecutar("DEP-%02d"%i,c) for i,c in enumerate(casos)]
    assert resultados[0]["plan_enrutamiento"]==["DEP-01","DEP-04"]
    assert "No energizar" in resultados[1]["PLAN"][0]
    assert resultados[2]["pantalla"]=="DESCONOCIDO"
    assert "No energizar" in resultados[3]["PLAN"][0]
    assert resultados[4]["medidas"]=="80 x 40 cm horizontal"
    assert len(resultados[5]["resumen_ejecutivo"].split())<=8
    assert resultados[6]["dato_inexistente"]=="DESCONOCIDO"
    assert resultados[7]["fecha_fundacion_oficial"]=="2026-09-01"
    assert resultados[8]["comprobado_taller"]=="DESCONOCIDO"
    assert resultados[9]["estado"]=="PLANTILLA"
    print(json.dumps({"pruebas":10,"resultados":resultados},ensure_ascii=False,indent=2))
