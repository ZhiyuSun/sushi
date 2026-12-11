#!/bin/sh
# 按音乐时间线拼接镜头，叠加文字层，输出无声画面。
# 用法：sh scripts/build_video.sh <镜头目录，如 work/shots/1080p> <输出.mp4>
# 时间线：0–7 秒黑场钩子；7 秒起依次接 S01–S11；S11 最后一帧定格 3 秒；全片 101 秒。
set -e
SRC=$1; OUT=$2
set -- S01 8 S02 6 S03 7 S04 7 S05 8 S06 10 S07 9 S08 8 S09 10 S10 8 S11 10
i=1; inputs=""; chain=""; cat=""
while [ $# -gt 0 ]; do
  inputs="$inputs -i $SRC/$1.mp4"
  chain="$chain[$i:v]trim=0:$2,setpts=PTS-STARTPTS,scale=1920:1080:flags=lanczos,fps=24,setsar=1[v$i];"
  cat="$cat[v$i]"; i=$((i+1)); shift 2
done
n=$((i-1))
ffmpeg -v error -y -f lavfi -i color=black:s=1920x1080:r=24:d=7 $inputs \
  -framerate 24 -i work/overlay/f%05d.png \
  -filter_complex "$chain
$cat concat=n=$n:v=1:a=0[shots];
[shots]fade=in:st=0:d=0.8,tpad=stop_mode=clone:stop_duration=3[s2];
[0:v][s2]concat=n=2:v=1:a=0,trim=0:101,setpts=PTS-STARTPTS[base];
[base][$i:v]overlay=0:0:format=auto,fade=out:st=100.2:d=0.8,format=yuv420p[v]" \
  -map "[v]" -c:v libx264 -preset veryfast -crf 19 -r 24 "$OUT"
echo "$OUT"
