# SYSD — Expediente de auditoría externa con código y log verificable

**Fecha:** 2026-12-05
**Fuente:** GitHub `adolfoabrahamcoria-collab/DYSD`, rama `sysd-auditoria-claudia-20261205`.
**Corrida comprobada directamente:** https://github.com/adolfoabrahamcoria-collab/DYSD/actions/runs/47528662158
**Job:** `145700758338`, conclusión `success`. Resultado del log: `Ran 38 tests in 1.439s` y `OK`.
**PR pendiente:** https://github.com/adolfoabrahamcoria-collab/DYSD/pull/1 (borrador, no fusionado a main).

## Aclaración importante de autoría

Las observaciones técnicas previas fueron aportadas mediante mensajes copiados de conversaciones externas. **No se puede confirmar que la IA que lea este expediente haya emitido esas observaciones en su sesión actual**. No se las atribuimos. Sol Ligero implementó las modificaciones descritas y comprobó las pruebas en GitHub.

## Alcance exacto de la evidencia

- Este expediente incluye la transcripción exacta de los archivos de la rama indicada y las líneas de prueba extraídas del log real de GitHub Actions.
- **38 pruebas automatizadas aprobadas** no equivalen a un recorrido real desde Android hasta Qwen. Todavía falta hacerlo tras autorización e integración en main.
- El generador escribe `coordinacion/estado.json`, pero el estado aún no se publica operativamente en `main`.
- Ni Claude ni Gemini tienen en sus conversaciones acceso directo de escritura al repositorio.
- El formulario `workflow_dispatch` es **público desde el envío** en repositorio público; ninguna validación posterior remueve esa exposición. Prohibido introducir información de clientes o credenciales.

## Registro de ejecución completo del paso de pruebas (extracto literal del log)

```text
2026-12-05T14:06:52.1357936Z ##[group]Run python3 -m unittest discover -s tests -p 'test_*.py' -v
2026-12-05T14:06:52.1360239Z python3 -m unittest discover -s tests -p 'test_*.py' -v
2026-12-05T14:06:52.1390101Z shell: /usr/bin/bash -e {0}
2026-12-05T14:06:52.1391280Z ##[endgroup]
2026-12-05T14:06:52.2621070Z test_error_no_inventa_respuesta (test_atender_buzon.TestAtender.test_error_no_inventa_respuesta) ... ok
2026-12-05T14:06:52.2625291Z test_extraccion_qwen (test_atender_buzon.TestAtender.test_extraccion_qwen) ... ok
2026-12-05T14:06:52.2631845Z test_filtra_id (test_atender_buzon.TestAtender.test_filtra_id) ... ok
2026-12-05T14:06:52.2635324Z test_no_lee_contexto_fuera_de_operaciones (test_atender_buzon.TestAtender.test_no_lee_contexto_fuera_de_operaciones) ... ok
2026-12-05T14:06:52.2638901Z test_prompt_truncado (test_atender_buzon.TestAtender.test_prompt_truncado) ... ok
2026-12-05T14:06:52.2647910Z test_responder_omite_direccion_y_no_mueve_entradas (test_atender_buzon.TestAtender.test_responder_omite_direccion_y_no_mueve_entradas) ... ok
2026-12-05T14:06:52.2670169Z test_dos_tareas_y_limite_uno (test_auditoria_claudia.TestAuditoriaClaudia.test_dos_tareas_y_limite_uno) ... ok
2026-12-05T14:06:52.2676178Z test_entrada_corrupta_no_bloquea_guardar (test_auditoria_claudia.TestAuditoriaClaudia.test_entrada_corrupta_no_bloquea_guardar) ... ADVERTENCIA: entrada inválida ignorada: rota.json
2026-12-05T14:06:52.2679543Z ok
2026-12-05T14:06:52.2688474Z test_error_qwen_persiste_sin_texto_y_sin_diagnostico_crudo (test_auditoria_claudia.TestAuditoriaClaudia.test_error_qwen_persiste_sin_texto_y_sin_diagnostico_crudo) ... ok
2026-12-05T14:06:52.2704112Z test_privacidad_rechaza_correo_telefono_y_token (test_auditoria_claudia.TestAuditoriaClaudia.test_privacidad_rechaza_correo_telefono_y_token) ... ok
2026-12-05T14:06:52.2759249Z test_prompt_ve_guardar_y_marca_truncamiento (test_auditoria_claudia.TestAuditoriaClaudia.test_prompt_ve_guardar_y_marca_truncamiento) ... ok
2026-12-05T14:06:52.2769522Z test_revision_requiere_decision_y_responsable (test_auditoria_claudia.TestAuditoriaClaudia.test_revision_requiere_decision_y_responsable) ... ok
2026-12-05T14:06:52.2785055Z test_segunda_ejecucion_no_repite_respuesta (test_auditoria_claudia.TestAuditoriaClaudia.test_segunda_ejecucion_no_repite_respuesta) ... ok
2026-12-05T14:06:52.2789624Z test_archivo_corrupto (test_buzon.TestBuzon.test_archivo_corrupto) ... ok
2026-12-05T14:06:52.2792616Z test_diez_departamentos (test_buzon.TestBuzon.test_diez_departamentos) ... ok
2026-12-05T14:06:52.2797899Z test_duplicados_entre_archivos (test_buzon.TestBuzon.test_duplicados_entre_archivos) ... ok
2026-12-05T14:06:52.2997898Z test_enruta_sin_fingir_trabajo (test_buzon.TestBuzon.test_enruta_sin_fingir_trabajo) ... ok
2026-12-05T14:06:52.3006033Z test_guarda_y_deduplica (test_buzon.TestBuzon.test_guarda_y_deduplica) ... ok
2026-12-05T14:06:52.3013827Z test_id_conflictivo (test_buzon.TestBuzon.test_id_conflictivo) ... ok
2026-12-05T14:06:52.3017271Z test_ruta_y_departamento_prohibidos (test_buzon.TestBuzon.test_ruta_y_departamento_prohibidos) ... ok
2026-12-05T14:06:52.3022803Z test_consulta_real_no_simulada_en_registro (test_consulta_departamento.ConsultaVentanilla.test_consulta_real_no_simulada_en_registro) ... ok
2026-12-05T14:06:52.3033328Z test_diez_roles (test_consulta_departamento.ConsultaVentanilla.test_diez_roles) ... ok
2026-12-05T14:06:52.3036900Z test_error_sin_falsa_respuesta (test_consulta_departamento.ConsultaVentanilla.test_error_sin_falsa_respuesta) ... ok
2026-12-05T14:06:52.3040997Z test_rechaza_departamento_desconocido (test_consulta_departamento.ConsultaVentanilla.test_rechaza_departamento_desconocido) ... ok
2026-12-05T14:06:52.3045229Z test_rechaza_peticiones_vacias_o_largas (test_consulta_departamento.ConsultaVentanilla.test_rechaza_peticiones_vacias_o_largas) ... ok
2026-12-05T14:06:52.4306299Z test_confirmacion_cli_rechaza_false_sin_crear_entrada (test_intercambio_publico.TestIntercambioPublico.test_confirmacion_cli_rechaza_false_sin_crear_entrada) ... ok
2026-12-05T14:06:52.4317790Z test_corrupto_igual_a_invalido_y_estado_es_estable (test_intercambio_publico.TestIntercambioPublico.test_corrupto_igual_a_invalido_y_estado_es_estable) ... ok
2026-12-05T14:06:52.4322929Z test_entrada_rechaza_si_no_confirma_publico (test_intercambio_publico.TestIntercambioPublico.test_entrada_rechaza_si_no_confirma_publico) ... ok
2026-12-05T14:06:52.4336246Z test_estados_persistidos_no_afirman_revisado_sin_aprobacion (test_intercambio_publico.TestIntercambioPublico.test_estados_persistidos_no_afirman_revisado_sin_aprobacion) ... ok
2026-12-05T14:06:52.4358012Z test_publicador_bash_sintaxis_y_reintentos (test_intercambio_publico.TestIntercambioPublico.test_publicador_bash_sintaxis_y_reintentos) ... ok
2026-12-05T14:06:52.4364207Z test_rechaza_entrada_larga_y_departamento_prohibido (test_intercambio_publico.TestIntercambioPublico.test_rechaza_entrada_larga_y_departamento_prohibido) ... ok
2026-12-05T14:06:52.4368786Z test_rechaza_privacidad_antes_del_commit (test_intercambio_publico.TestIntercambioPublico.test_rechaza_privacidad_antes_del_commit) ... ok
2026-12-05T14:06:52.4372486Z test_sin_entradas (test_intercambio_publico.TestIntercambioPublico.test_sin_entradas) ... ok
2026-12-05T14:06:53.6956670Z test_push_en_conflicto_recupera_estado_actualizado (test_publicador_reintentos.TestReintentosGit.test_push_en_conflicto_recupera_estado_actualizado) ... ok
2026-12-05T14:06:53.6972686Z test_no_registra_datos_cliente (test_registrar_respuesta.TestRegistro.test_no_registra_datos_cliente) ... ok
2026-12-05T14:06:53.6974710Z test_no_registra_resultado_invalido (test_registrar_respuesta.TestRegistro.test_no_registra_resultado_invalido) ... ok
2026-12-05T14:06:53.6983561Z test_no_registra_si_no_autorizado (test_registrar_respuesta.TestRegistro.test_no_registra_si_no_autorizado) ... ok
2026-12-05T14:06:53.6996337Z test_registro_autorizado_e_idempotente (test_registrar_respuesta.TestRegistro.test_registro_autorizado_e_idempotente) ... ok
2026-12-05T14:06:53.6997255Z 
2026-12-05T14:06:53.6997616Z ----------------------------------------------------------------------
2026-12-05T14:06:53.6998137Z Ran 38 tests in 1.439s
2026-12-05T14:06:53.6998464Z 
2026-12-05T14:06:53.6998648Z OK
```

## Archivos completos para revisión

### operaciones/entrada_movil.py

```python
"""Entrada manual segura para el buzón público de SYSD; sin API externa."""
import json
import os
from datetime import datetime, timezone
from pathlib import Path
import sys
from uuid import uuid4

from buzon import DEPTOS, guardar

BASE = Path(__file__).resolve().parents[1]
DEPARTAMENTOS = set(DEPTOS) - {"direccion"}


def crear_entrada(root, departamento, asunto, texto, confirmar_publico):
    """No admitir datos de clientes. La confirmación no sustituye las validaciones."""
    if confirmar_publico is not True:
        raise ValueError("Debes confirmar que el contenido puede ser público")
    if departamento not in DEPARTAMENTOS:
        raise ValueError("Departamento no permitido")
    if not isinstance(texto, str) or len(texto) > 1300:
        raise ValueError("Máximo 1300 caracteres para evitar truncamiento silencioso")
    mensaje = {
        "id": "dg-" + uuid4().hex[:16],
        "de": "direccion",
        "para": departamento,
        "asunto": asunto,
        "texto": texto,
        "fecha": datetime.now(timezone.utc).isoformat(),
        "autorizar_registro_publico": True,
        "datos_clientes": False
    }
    return guardar(Path(root), mensaje)


if __name__ == "__main__":
    try:
        resultado = crear_entrada(
            BASE, os.environ["DEPARTAMENTO"],
            os.environ["ASUNTO"], os.environ["MENSAJE"],
            os.environ.get("CONFIRMADO", "") == "true")
        # No imprimir asunto/texto ni secretos en los logs.
        print(json.dumps(resultado, ensure_ascii=False))
        gh_output = os.environ.get("GITHUB_OUTPUT")
        if gh_output:
            with open(gh_output, "a", encoding="utf-8") as f:
                f.write("nuevo=" + ("true" if resultado["estado"] == "REGISTRADO" else "false") + "\n")
                f.write("mensaje_id=" + resultado["id"] + "\n")
    except (KeyError, ValueError, OSError) as exc:
        # No volcar datos aportados por el usuario en logs.
        print("ERROR: solicitud rechazada por validación de entrada pública", file=sys.stderr)
        sys.exit(1)
```

### operaciones/estado_publico.py

```python
"""Genera un estado público mínimo de tareas SYSD a partir de archivos persistidos."""
import argparse
import json
from pathlib import Path
from buzon import estado_de, validar

BASE = Path(__file__).resolve().parents[1]
ESTADOS = ("NUEVO", "RESPONDIDO", "ERROR", "REVISADO", "INVALIDO")


def generar_estado(root=BASE):
    root = Path(root)
    entradas = root / "buzon" / "entradas"
    mensajes = []
    conteos = {e: 0 for e in ESTADOS}
    for archivo in sorted(entradas.glob("*.json")) if entradas.is_dir() else []:
        try:
            msg = validar(json.loads(archivo.read_text(encoding="utf-8")))
            if msg["id"] != archivo.stem:
                raise ValueError("ID no coincide con archivo")
            estado = estado_de(root, msg["id"])
            item = {"id": msg["id"], "para": msg["para"], "estado": estado}
        except (OSError, ValueError, TypeError, AttributeError, KeyError):
            estado = "INVALIDO"
            item = {"id": archivo.stem, "estado": estado}
        conteos[estado] += 1
        mensajes.append(item)
    return {"sistema": "SYSD", "fuente": "archivos_persistidos",
            "publico": True, "total": len(mensajes),
            "conteos": conteos, "mensajes": mensajes}


def escribir_estado(root=BASE, salida=None):
    root = Path(root)
    destino = Path(salida) if salida else root / "coordinacion" / "estado.json"
    destino.parent.mkdir(parents=True, exist_ok=True)
    estado = generar_estado(root)
    destino.write_text(json.dumps(estado, ensure_ascii=False, indent=2) + "\n",
                       encoding="utf-8")
    return estado


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--root", type=Path, default=BASE)
    p.add_argument("--salida", type=Path)
    args = p.parse_args()
    estado = escribir_estado(args.root, args.salida)
    print(json.dumps({"total": estado["total"], "conteos": estado["conteos"]},
                     ensure_ascii=False))
```

### .github/workflows/sysd-atender-buzon.yml

```yaml
name: SYSD Qwen atiende buzon
on:
  workflow_dispatch:
    inputs:
      mensaje_id:
        description: 'ID de tarea existente, sin datos privados'
        required: false
        default: ''
        type: string
  push:
    branches: [main]
    paths: ['buzon/entradas/**']
  schedule:
    - cron: '17 * * * *'  # recuperación de pendientes sin compilar si la cola está vacía
permissions:
  contents: read
concurrency:
  group: sysd-buzon
  cancel-in-progress: false
jobs:
  responder:
    permissions:
      contents: read
    runs-on: ubuntu-latest
    timeout-minutes: 15
    outputs:
      hay: ${{ steps.seleccion.outputs.hay }}
    steps:
      - uses: actions/checkout@v4
        with:
          fetch-depth: 0
          persist-credentials: false
      - name: Validar programas sin APIs de pago
        run: |
          python3 -m unittest discover -s tests -p 'test_atender_buzon.py' -v
          python3 -m unittest discover -s tests -p 'test_registrar_respuesta.py' -v
      - name: Revisar cola persistida en Git
        id: seleccion
        env:
          ID: ${{ inputs.mensaje_id }}
        run: |
          if [ -n "$ID" ]; then
            CANTIDAD=$(python3 operaciones/atender_buzon.py --contar-pendientes --id "$ID")
          else
            CANTIDAD=$(python3 operaciones/atender_buzon.py --contar-pendientes)
          fi
          echo "pendientes=$CANTIDAD"
          if [ "$CANTIDAD" -gt 0 ]; then echo 'hay=true' >> "$GITHUB_OUTPUT"; else echo 'hay=false' >> "$GITHUB_OUTPUT"; fi
      - name: Compilar motor local
        if: steps.seleccion.outputs.hay == 'true'
        run: |
          git clone --depth=1 https://github.com/ggml-org/llama.cpp.git /tmp/llama.cpp
          cmake -S /tmp/llama.cpp -B /tmp/llama.cpp/build -DGGML_NATIVE=OFF -DLLAMA_CURL=OFF -DLLAMA_BUILD_TESTS=OFF -DLLAMA_BUILD_EXAMPLES=ON
          cmake --build /tmp/llama.cpp/build --target llama-cli -j 4
      - name: Descargar Qwen sin API
        if: steps.seleccion.outputs.hay == 'true'
        run: |
          curl -fL --retry 2 --max-time 240 -o /tmp/qwen.gguf https://huggingface.co/Qwen/Qwen3-0.6B-GGUF/resolve/main/Qwen3-0.6B-Q8_0.gguf
          test $(stat -c%s /tmp/qwen.gguf) -gt 500000000
      - name: Atender máximo una tarea
        if: steps.seleccion.outputs.hay == 'true'
        env:
          ID: ${{ inputs.mensaje_id }}
        run: |
          if [ -n "$ID" ]; then
            python3 operaciones/atender_buzon.py --id "$ID" --max 3
          else
            python3 operaciones/atender_buzon.py --max 3
          fi
      - name: Guardar evidencia
        if: always()
        uses: actions/upload-artifact@v4
        with:
          name: qwen-buzon-${{ github.run_number }}
          path: salida_respuestas/
          retention-days: 7
          if-no-files-found: warn

  registrar:
    needs: responder
    if: always() && needs.responder.outputs.hay == 'true' && github.ref == 'refs/heads/main'
    permissions:
      contents: write
    runs-on: ubuntu-latest
    timeout-minutes: 3
    steps:
      - uses: actions/checkout@v4
        with:
          ref: main
          fetch-depth: 0
      - name: Obtener evidencia de la misma ejecución
        uses: actions/download-artifact@v4
        with:
          name: qwen-buzon-${{ github.run_number }}
          path: salida_respuestas
      - name: Registrar respuestas y actualizar estado con reintentos
        run: bash operaciones/publicar_cambios.sh respuesta main
```

### .github/workflows/sysd-entrada-movil.yml

```yaml
name: SYSD - Enviar tarea desde Android
on:
  workflow_dispatch:
    inputs:
      departamento:
        description: 'Departamento destinatario'
        required: true
        type: choice
        options:
          - android
          - moviles
          - iphone
          - diseno
          - resumen
          - datos
          - fechas
          - puntos
          - charla
      asunto:
        description: 'PÚBLICO al enviarse: NO datos de clientes ni secretos. Máx. 180 caracteres'
        required: true
        type: string
      mensaje:
        description: 'PÚBLICO ANTES del filtro: NO teléfonos, correos, datos privados ni claves. Máx. 1300 caracteres'
        required: true
        type: string
      confirmar_publico:
        description: 'Entiendo que el formulario es PÚBLICO ANTES de validarse; no contiene datos privados'
        required: true
        type: boolean
        default: false
permissions:
  contents: read
concurrency:
  group: sysd-entrada-${{ github.ref }}
  cancel-in-progress: false
jobs:
  registrar_entrada:
    permissions:
      contents: write
      actions: write
    runs-on: ubuntu-latest
    timeout-minutes: 3
    steps:
      - uses: actions/checkout@v4
        with:
          ref: ${{ github.ref_name }}
          fetch-depth: 0
      - name: Validar mensaje y crear entrada publica
        id: entrada
        env:
          DEPARTAMENTO: ${{ inputs.departamento }}
          ASUNTO: ${{ inputs.asunto }}
          MENSAJE: ${{ inputs.mensaje }}
          CONFIRMADO: ${{ inputs.confirmar_publico }}
        run: python3 operaciones/entrada_movil.py
      - name: Registrar mensaje y estado con reintentos
        if: steps.entrada.outputs.nuevo == 'true'
        env:
          MID: ${{ steps.entrada.outputs.mensaje_id }}
        run: bash operaciones/publicar_cambios.sh entrada "$GITHUB_REF_NAME"
      - name: Solicitar procesamiento a Qwen
        if: steps.entrada.outputs.nuevo == 'true' && github.ref == 'refs/heads/main'
        env:
          GH_TOKEN: ${{ github.token }}
          MID: ${{ steps.entrada.outputs.mensaje_id }}
        run: |
          gh workflow run sysd-atender-buzon.yml --ref main -f mensaje_id="$MID"
```

### .github/workflows/sysd-estado.yml

```yaml
name: SYSD - Estado publico del buzon
on:
  workflow_dispatch:
  schedule:
    - cron: '33 * * * *'
  push:
    branches: [main]
    paths:
      - 'buzon/entradas/**'
      - 'buzon/respuestas/**'
      - 'buzon/revisiones/**'
      - 'buzon/errores/**'
permissions:
  contents: read
concurrency:
  group: sysd-estado
  cancel-in-progress: false
jobs:
  actualizar_estado:
    permissions:
      contents: write
    runs-on: ubuntu-latest
    timeout-minutes: 3
    steps:
      - uses: actions/checkout@v4
        with:
          ref: main
      - name: Publicar estado real con reintentos
        run: bash operaciones/publicar_cambios.sh estado main
```

### coordinacion/SEGURIDAD_VENTANILLA.md

```markdown
# SYSD — Seguridad de la ventanilla de GitHub Actions

**Repositorio público:** `adolfoabrahamcoria-collab/DYSD`.

## Antes de enviar una tarea desde Android

- **El contenido del formulario de `workflow_dispatch` puede quedar expuesto en la página pública de la corrida desde el momento del envío**, antes de que se ejecute el validador.
- No escribir nombres de clientes, correos, teléfonos, domicilios, números de serie identificables, contraseñas, códigos de verificación, tokens ni datos privados.
- Utilizar únicamente tareas internas ficticias o completamente despersonalizadas.
- La casilla de confirmación debe estar explícitamente activada; el script `entrada_movil.py` exige `CONFIRMADO == "true"`.
- El escáner de patrones de `buzon.py` es incompleto y **no previene que una entrada sensible ya quede visible en el historial de la ejecución**.

## Si se envió información privada por accidente

1. En GitHub, entrar a **Actions**, localizar la corrida y usar su menú de opciones para **Delete workflow run** cuando exista ese permiso.
2. Si se expuso una contraseña o un token, **revocarlo o rotarlo inmediatamente** en su proveedor y revisar los accesos recientes.
3. Si se expusieron datos de una persona, contactar al responsable de privacidad de SYSD para evaluar notificación y corrección.
4. Si el contenido también se guardó en archivos del repositorio, retirarlo del historial público requiere un procedimiento adicional. Borrar la corrida **no** revierte copias, capturas o descargas ya realizadas.
5. No publicar en el buzón una descripción textual del dato filtrado. Registrar solo un incidente con un identificador neutro.

## Alcance de la implementación

- La ventanilla con botón **Run workflow** se podrá usar desde la interfaz cuando el workflow forme parte de la rama predeterminada `main`. En esta rama de pruebas solo se ha validado el código y el flujo con pruebas automatizadas; **no se ha probado el recorrido completo desde Android hasta Qwen**.
- `operaciones/publicar_cambios.sh` obtiene el estado remoto, vuelve a generar `coordinacion/estado.json` y reintenta hasta cuatro veces las escrituras que coincidan con otras.
- El flujo `sysd-atender-buzon.yml` registra respuestas y recalcula el estado cuando se obtiene evidencia.
- `sysd-estado.yml` atiende cambios en `buzon/**` pero **no** vigila cambios en `coordinacion/estado.json`; así se evita un bucle por esa ruta.
- **No fusionar a `main` sin aprobación de Dirección General**.
```

### operaciones/publicar_cambios.sh

```bash
#!/usr/bin/env bash
# SYSD: escritura robusta, recomputando estado desde HEAD remoto en cada intento.
# Exclusivo para el runner efímero de Actions.
set -euo pipefail
MODO="$1"
BRANCH="$2"
case "$MODO" in entrada|respuesta|estado) ;; *) echo "Modo inválido" >&2; exit 2;; esac
git check-ref-format --branch "$BRANCH" >/dev/null
RESPALDO=""
if [[ "$MODO" == "entrada" ]]; then
  MID="$MID"
  [[ "$MID" =~ ^dg-[a-f0-9]{16}$ ]] || { echo "ID inválido" >&2; exit 2; }
  RESPALDO=$(mktemp)
  trap 'rm -f "$RESPALDO"' EXIT
  cp -- "buzon/entradas/$MID.json" "$RESPALDO"
fi
git config user.name "github-actions[bot]"
git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
for INTENTO in 1 2 3 4; do
  git fetch --no-tags origin "$BRANCH"
  git reset --hard FETCH_HEAD
  case "$MODO" in
    entrada)
      mkdir -p buzon/entradas
      if [[ -e "buzon/entradas/$MID.json" ]]; then
        cmp -s "$RESPALDO" "buzon/entradas/$MID.json" || {
          echo "Conflicto: ID ya existe con otro contenido" >&2; exit 1;
        }
      else
        cp -- "$RESPALDO" "buzon/entradas/$MID.json"
      fi
      ;;
    respuesta)
      # Solo archivos no versionados del intento anterior, nunca respuestas remotas.
      git clean -fd -- buzon/respuestas/ buzon/errores/
      python3 operaciones/registrar_respuesta.py --artefactos salida_respuestas
      ;;
    estado) ;;
  esac
  python3 operaciones/estado_publico.py
  case "$MODO" in
    entrada) git add -- "buzon/entradas/$MID.json" coordinacion/estado.json ;;
    respuesta) git add -- buzon/respuestas/ buzon/errores/ coordinacion/estado.json ;;
    estado) git add -- coordinacion/estado.json ;;
  esac
  if git diff --cached --quiet; then
    echo "Sin cambios; estado remoto ya actualizado"
    exit 0
  fi
  git commit -m "SYSD: registrar $MODO y actualizar estado público"
  if git push origin "HEAD:$BRANCH"; then
    echo "Cambios confirmados: $MODO"
    exit 0
  fi
  echo "Conflicto de push; releyendo rama para intento siguiente" >&2
  sleep 1
done
echo "No se pudo actualizar remoto después de 4 intentos" >&2
exit 1
```

### tests/test_intercambio_publico.py

```python
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "operaciones"))
from estado_publico import generar_estado, escribir_estado
from entrada_movil import crear_entrada
from buzon import estado_de


class TestIntercambioPublico(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory()
        self.addCleanup(self.t.cleanup)
        self.root = Path(self.t.name)

    def test_sin_entradas(self):
        estado = generar_estado(self.root)
        self.assertEqual(estado["total"], 0)
        self.assertEqual(estado["conteos"]["NUEVO"], 0)
        self.assertEqual(estado["mensajes"], [])

    def test_entrada_rechaza_si_no_confirma_publico(self):
        with self.assertRaisesRegex(ValueError, "confirmar"):
            crear_entrada(self.root, "datos", "Prueba", "Contenido interno", False)
        self.assertFalse((self.root / "buzon" / "entradas").exists())

    def test_confirmacion_cli_rechaza_false_sin_crear_entrada(self):
        cli = Path(__file__).resolve().parents[1] / "operaciones" / "entrada_movil.py"
        for confirmacion in ("false", "False", "", "TRUE"):
            with self.subTest(confirmacion=confirmacion):
                env = os.environ.copy()
                env.update({"DEPARTAMENTO": "datos", "ASUNTO": "Prueba",
                            "MENSAJE": "Mensaje de prueba sin datos reales",
                            "CONFIRMADO": confirmacion})
                proceso = subprocess.run([sys.executable, str(cli)],
                                         cwd=self.root, env=env, capture_output=True,
                                         text=True, timeout=10)
                self.assertNotEqual(proceso.returncode, 0)
                self.assertNotIn("Mensaje de prueba", proceso.stderr)

    def test_publicador_bash_sintaxis_y_reintentos(self):
        script = Path(__file__).resolve().parents[1] / "operaciones" / "publicar_cambios.sh"
        p = subprocess.run(["bash", "-n", str(script)], capture_output=True, text=True)
        self.assertEqual(p.returncode, 0, p.stderr)
        codigo = script.read_text()
        self.assertIn("for INTENTO in 1 2 3 4", codigo)
        self.assertIn("git reset --hard FETCH_HEAD", codigo)
        self.assertIn("python3 operaciones/estado_publico.py", codigo)

    def test_rechaza_privacidad_antes_del_commit(self):
        for texto in ["contacto@empresa.mx", "5512345678", "ghp_TOKEN_DE_PRUEBA"]:
            with self.subTest(texto=texto):
                with self.assertRaisesRegex(ValueError, "datos personales|credenciales"):
                    crear_entrada(self.root, "datos", "Prueba", texto, True)

    def test_rechaza_entrada_larga_y_departamento_prohibido(self):
        with self.assertRaises(ValueError):
            crear_entrada(self.root, "direccion", "Prueba", "Texto válido", True)
        with self.assertRaises(ValueError):
            crear_entrada(self.root, "datos", "Prueba", "X" * 1301, True)

    def test_estados_persistidos_no_afirman_revisado_sin_aprobacion(self):
        resultado = crear_entrada(self.root, "datos", "Auditoría",
                                   "Revisar código de prueba ficticio", True)
        mid = resultado["id"]
        estado = generar_estado(self.root)
        self.assertEqual(estado["mensajes"][0]["estado"], "NUEVO")
        self.assertEqual(estado["conteos"]["NUEVO"], 1)
        ruta = self.root / "buzon" / "respuestas" / ("re-" + mid + ".json")
        ruta.parent.mkdir(parents=True)
        ruta.write_text("{}")
        self.assertEqual(estado_de(self.root, mid), "RESPONDIDO")
        self.assertEqual(generar_estado(self.root)["conteos"]["RESPONDIDO"], 1)
        revision = self.root / "buzon" / "revisiones" / (mid + ".json")
        revision.parent.mkdir(parents=True)
        revision.write_text("{}")
        self.assertEqual(estado_de(self.root, mid), "RESPONDIDO")
        revision.write_text(json.dumps({"id": mid, "por": "Direccion General",
                                        "decision": "RECHAZADA"}))
        self.assertEqual(generar_estado(self.root)["conteos"]["REVISADO"], 1)

    def test_corrupto_igual_a_invalido_y_estado_es_estable(self):
        carpeta = self.root / "buzon" / "entradas"
        carpeta.mkdir(parents=True)
        (carpeta / "rota.json").write_text("{")
        a = escribir_estado(self.root)
        self.assertEqual(a["conteos"]["INVALIDO"], 1)
        contenido = (self.root / "coordinacion" / "estado.json").read_text()
        b = escribir_estado(self.root)
        self.assertEqual(contenido, (self.root / "coordinacion" / "estado.json").read_text())
        self.assertEqual(a, b)

if __name__ == "__main__":
    unittest.main()
```

### tests/test_publicador_reintentos.py

```python
"""Prueba de conflicto real entre dos escritores usando Git local, sin red."""
import json
import shlex
import subprocess
import tempfile
import unittest
from pathlib import Path


def cmd(*args, cwd=None):
    return subprocess.run(args, cwd=cwd, capture_output=True, text=True, check=True)


class TestReintentosGit(unittest.TestCase):
    def test_push_en_conflicto_recupera_estado_actualizado(self):
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp)
            remoto = raiz / "remoto.git"
            a = raiz / "worker"
            b = raiz / "otro"
            cmd("git", "init", "--bare", str(remoto))
            cmd("git", "clone", str(remoto), str(a))
            cmd("git", "switch", "-c", "main", cwd=a)
            for clave, valor in (("user.name", "SYSD test"),
                                 ("user.email", "sysd-test@example.invalid")):
                cmd("git", "config", clave, valor, cwd=a)
            (a / "operaciones").mkdir()
            (a / "buzon" / "entradas").mkdir(parents=True)
            (a / "buzon" / "entradas" / "uno.json").write_text("{}")
            codigo_estado = (
                "import json\n"
                "from pathlib import Path\n"
                "b = Path('buzon/entradas')\n"
                "p = Path('coordinacion/estado.json')\n"
                "p.parent.mkdir(exist_ok=True)\n"
                "p.write_text(json.dumps({'total': len(list(b.glob('*.json')))}))\n"
            )
            (a / "operaciones" / "estado_publico.py").write_text(codigo_estado)
            original = (Path(__file__).resolve().parents[1]
                        / "operaciones" / "publicar_cambios.sh")
            (a / "operaciones" / "publicar_cambios.sh").write_text(
                original.read_text(encoding="utf-8"), encoding="utf-8")
            cmd("git", "add", ".", cwd=a)
            cmd("git", "commit", "-m", "base", cwd=a)
            cmd("git", "push", "-u", "origin", "main", cwd=a)
            cmd("git", "clone", "-b", "main", str(remoto), str(b))
            for clave, valor in (("user.name", "SYSD test"),
                                 ("user.email", "sysd-test@example.invalid")):
                cmd("git", "config", clave, valor, cwd=b)

            hook = a / ".git" / "hooks" / "pre-push"
            testigo = raiz / "publicado.txt"
            hook.write_text(
                "#!/bin/sh\n"
                "set -e\n"
                "if [ ! -e " + shlex.quote(str(testigo)) + " ]; then\n"
                " touch " + shlex.quote(str(testigo)) + "\n"
                " echo '{}' > " + shlex.quote(str(b / "buzon/entradas/dos.json")) + "\n"
                " git -C " + shlex.quote(str(b)) + " add .\n"
                " git -C " + shlex.quote(str(b)) + " commit -m 'otra tarea'\n"
                " git -C " + shlex.quote(str(b)) + " push origin main\n"
                "fi\n"
            )
            hook.chmod(0o755)

            proceso = subprocess.run(
                ["bash", "operaciones/publicar_cambios.sh", "estado", "main"],
                cwd=a, capture_output=True, text=True, timeout=30
            )
            self.assertEqual(proceso.returncode, 0,
                             proceso.stdout + "\n" + proceso.stderr)
            self.assertTrue(testigo.exists())
            cmd("git", "pull", "--ff-only", "origin", "main", cwd=b)
            estado = json.loads((b / "coordinacion" / "estado.json").read_text())
            self.assertEqual(estado["total"], 2)
            self.assertIn("Conflicto de push", proceso.stderr)


if __name__ == "__main__":
    unittest.main()
```

## Solicitud concreta al auditor externo

Revisar seguridad, integridad de mensajes, concurrencia entre workflows, estado persistente y validez de los resultados. Separar: (A) defecto demostrado por código, (B) riesgo plausible sin prueba y (C) comportamiento ya probado en el log. Proponer cambios mínimos y pruebas reproducibles sin tocar main.
