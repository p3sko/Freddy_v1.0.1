#!/bin/sh
# The whole trailer: six parts drawn side by side, joined, then the sound.  sh render.sh
cd "$(dirname "$0")" && mkdir -p a/parts && : > a/parts/list.txt
i=0; for s in "0 10" "10 20" "20 30" "30 40.5" "40.5 51" "51 61"; do node render.mjs part $s a/parts/$i.mp4 24 3 & echo "file '$i.mp4'" >> a/parts/list.txt; i=$((i+1)); done; wait
ffmpeg -y -v error -f concat -i a/parts/list.txt -c copy a/picture.mp4 && python mix.py a/picture.mp4 Freddy-trailer-master.mp4
