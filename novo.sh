#!/usr/bin/env bash
# Cria uma entrada nova a partir dos modelos e abre para escrever.
# Uso: ./novo.sh diario [AAAA-MM-DD] | artigo "título" | historia "título" | dica "título"
set -e
cd "$(dirname "$0")"

tipo="$1"; shift || true
hoje=$(date +%Y-%m-%d)

slug() { echo "$1" | iconv -f utf-8 -t ascii//TRANSLIT 2>/dev/null | tr '[:upper:]' '[:lower:]' | sed -E 's/[^a-z0-9]+/-/g; s/^-|-$//g'; }

case "$tipo" in
  diario)
    data="${1:-$hoje}"; ano="${data:0:4}"
    mkdir -p "diario/$ano"
    arquivo="diario/$ano/$data.md"; titulo="$data" ;;
  artigo|historia|dica)
    titulo="$*"
    [ -z "$titulo" ] && { echo "Falta o título. Ex: ./novo.sh $tipo \"Meu título\""; exit 1; }
    pasta="${tipo}s"; [ "$tipo" = "historia" ] && pasta="historias"
    arquivo="$pasta/$(slug "$titulo").md" ;;
  *)
    echo "Uso: ./novo.sh diario [AAAA-MM-DD] | artigo \"título\" | historia \"título\" | dica \"título\""; exit 1 ;;
esac

if [ ! -f "$arquivo" ]; then
  sed -e "s/{{TITULO}}/$titulo/" -e "s/{{DATA}}/$hoje/" "modelos/$tipo.md" > "$arquivo"
  echo "Criado: $arquivo"
else
  echo "Já existe: $arquivo"
fi

${EDITOR:-open} "$arquivo"
