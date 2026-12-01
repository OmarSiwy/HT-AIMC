#!/usr/bin/env bash
# usage: get.sh name url  -> web/name.raw, web/name.txt ; prints http code, size, type
S=/tmp/claude-1000/-home-omare-Documents-Projects-Research-HT-AIMC/0a750a55-d20a-474a-8388-47784607e323/scratchpad/p3_lit
n="$1"; u="$2"
out=$(curl -sS -L -m 40 -A "Mozilla/5.0 (X11; Linux x86_64) research-reader" -o "$S/web/$n.raw" -w '%{http_code} %{size_download} %{content_type} %{url_effective}' -- "$u" 2>&1)
echo "$n: $out"
if head -c 5 "$S/web/$n.raw" 2>/dev/null | grep -q '%PDF'; then
  pdftotext -layout "$S/web/$n.raw" "$S/web/$n.txt" 2>/dev/null
else
  python3 -I "$S/bin/h2t.py" "$S/web/$n.raw" > "$S/web/$n.txt" 2>/dev/null
fi
wc -c < "$S/web/$n.txt" | sed "s/^/  text bytes: /"
