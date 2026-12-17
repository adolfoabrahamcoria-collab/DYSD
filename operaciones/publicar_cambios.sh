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
