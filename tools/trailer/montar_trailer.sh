#!/usr/bin/env bash
# Trailer vertical (reels) do Prólogo: grava no Godot e monta o MP4 1080x1920.
#   tools/trailer/montar_trailer.sh [saida.mp4]
# Precisa de janela (x11) e ffmpeg. Os quadros ficam numa pasta temporária.
set -euo pipefail
export LC_ALL=C
cd "$(dirname "$0")/../.."
OUT="${1:-docs/trailer/imago_dei_prologo_reels.mp4}"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
mkdir -p "$TMP/movie" "$TMP/q" "$(dirname "$OUT")"

# O Movie Maker fixa o passo em 60 FPS e grava o áudio (SFX); o script salva os quadros 360x640.
godot --display-driver x11 --path . --write-movie "$TMP/movie/f.png" \
	-s res://scripts/debug/trailer_prologo.gd -- "$TMP/q" | tee "$TMP/log.txt" | grep -E "SECAO|TRAILER|parou na parede|SCRIPT ERROR"
rm -f "$TMP"/movie/*.png

# Música: Kyrie desde o fim do aviso; Dies irae a partir dos inimigos.
sec() { awk -v n="$1" '$1=="SECAO" && $2==n {printf "%.3f", $3/60}' "$TMP/log.txt"; }
K0=$(sec _cinematica); D0=$(sec _inimigos)
KLEN=$(awk -v a="$K0" -v b="$D0" 'BEGIN{printf "%.3f", b-a+0.6}')
KOUT=$(awk -v l="$KLEN" 'BEGIN{printf "%.3f", l-1.4}')
TOTAL=$(ls "$TMP/q" | wc -l)
DLEN=$(awk -v t="$TOTAL" -v d="$D0" 'BEGIN{printf "%.3f", t/60-d}')
DOUT=$(awk -v l="$DLEN" 'BEGIN{printf "%.3f", l-2.5}')

ffmpeg -v error -y -framerate 60 -i "$TMP/q/q%05d.png" -i "$TMP/movie/f.wav" \
	-i assets/audio/music/cais_kyrie_ison.ogg -i assets/audio/music/cisterna_dies_irae.ogg \
	-filter_complex "\
[0:v]scale=1080:1920:flags=neighbor,format=yuv420p[v];\
[2:a]atrim=0:${KLEN},afade=t=in:d=1.5,afade=t=out:st=${KOUT}:d=1.4,volume=0.8,adelay=$(awk -v s="$K0" 'BEGIN{printf "%d", s*1000}'):all=1[k];\
[3:a]atrim=0:${DLEN},afade=t=in:d=0.6,afade=t=out:st=${DOUT}:d=2.5,volume=0.8,adelay=$(awk -v s="$D0" 'BEGIN{printf "%d", s*1000}'):all=1[d];\
[1:a][k][d]amix=inputs=3:normalize=0:duration=first,alimiter=limit=0.95[a]" \
	-map "[v]" -map "[a]" -c:v libx264 -preset slow -crf 16 -r 60 -c:a aac -b:a 192k \
	-movflags +faststart "$OUT"
echo "Trailer: $OUT"
