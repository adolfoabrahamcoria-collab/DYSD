#!/usr/bin/env bash
# SYSD: las respuestas, entradas y estados se versionan SOLO en sysd-datos.
# El código siempre se ejecuta desde la rama de trabajo; jamás desde datos.
set -euo pipefail
MODO="${1:?modo requerido}"
BRANCH="${2:?rama requerida}"
[[ "$BRANCH" == "sysd-datos" ]] || { echo "Prohibido publicar fuera de sysd-datos" >&2; exit 2; }
case "$MODO" in entrada|respuesta|estado) ;; *) echo "Modo inválido" >&2; exit 2;; esac
CODE_ROOT="$(pwd)"
RESPALDO=""
if [[ "$MODO" == "entrada" ]]; then
  MID="${MID:?ID requerido}"
  [[ "$MID" =~ ^dg-[a-f0-9]{16}$ ]] || { echo "ID inválido" >&2; exit 2; }
  RESPALDO="$(mktemp)"
  cp -- "$CODE_ROOT/buzon/entradas/$MID.json" "$RESPALDO"
fi
DATA_ROOT="$(mktemp -d)"
cleanup() {
  git -C "$CODE_ROOT" worktree remove --force "$DATA_ROOT" >/dev/null 2>&1 || true
  rm -rf -- "$DATA_ROOT"
  if [[ -n "$RESPALDO" ]]; then rm -f -- "$RESPALDO"; fi
}
trap cleanup EXIT
git -C "$CODE_ROOT" fetch --no-tags origin "$BRANCH"
git -C "$CODE_ROOT" worktree add --detach "$DATA_ROOT" FETCH_HEAD
git -C "$DATA_ROOT" config user.name "github-actions[bot]"
git -C "$DATA_ROOT" config user.email "41898282+github-actions[bot]@users.noreply.github.com"

for INTENTO in 1 2 3 4; do
  git -C "$CODE_ROOT" fetch --no-tags origin "$BRANCH"
  git -C "$DATA_ROOT" reset --hard "$(git -C "$CODE_ROOT" rev-parse FETCH_HEAD)"
  case "$MODO" in
    entrada)
      mkdir -p "$DATA_ROOT/buzon/entradas"
      if [[ -e "$DATA_ROOT/buzon/entradas/$MID.json" ]]; then
        cmp -s "$RESPALDO" "$DATA_ROOT/buzon/entradas/$MID.json" || {
          echo "Conflicto de ID en rama de datos" >&2; exit 1;
        }
      else
        # Aplicar deduplicación contra la cola persistida; usar solo código confiable.
        RESULTADO=$(python3 "$CODE_ROOT/operaciones/buzon.py" --root "$DATA_ROOT" enviar "$RESPALDO")
        if [[ "$RESULTADO" == *'"DUPLICADO"'* ]]; then
          echo "Tarea duplicada en la cola; no se volverá a procesar" >&2
          exit 1
        fi
      fi
      ;;
    respuesta)
      git -C "$DATA_ROOT" clean -fd -- buzon/respuestas/ buzon/errores/
      python3 "$CODE_ROOT/operaciones/registrar_respuesta.py" \
        --root "$DATA_ROOT" --artefactos "$CODE_ROOT/salida_respuestas"
      ;;
    estado) ;;
  esac
  python3 "$CODE_ROOT/operaciones/estado_publico.py" --root "$DATA_ROOT"
  case "$MODO" in
    entrada) git -C "$DATA_ROOT" add -- "buzon/entradas/$MID.json" coordinacion/estado.json ;;
    respuesta) git -C "$DATA_ROOT" add -- buzon/respuestas/ buzon/errores/ coordinacion/estado.json ;;
    estado) git -C "$DATA_ROOT" add -- coordinacion/estado.json ;;
  esac
  if git -C "$DATA_ROOT" diff --cached --quiet; then
    echo "Sin cambios públicos nuevos"
    exit 0
  fi
  git -C "$DATA_ROOT" commit -m "SYSD datos: registrar $MODO y actualizar estado"
  if git -C "$DATA_ROOT" push origin "HEAD:$BRANCH"; then
    echo "Datos confirmados en $BRANCH"
    exit 0
  fi
  echo "Conflicto de publicación, reintentando con HEAD remoto" >&2
  sleep 1
done
echo "No se pudo guardar en sysd-datos tras cuatro intentos" >&2
exit 1
