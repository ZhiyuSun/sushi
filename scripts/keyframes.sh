#!/bin/sh
# 生成全部定妆照和关键帧（按依赖顺序）。在仓库根目录运行。
# 约 18 张图，每张 2K 约 0.6 元。
set -e
G="python3 scripts/gen_image.py"
P=prompts
I=work/img

# 1. 定妆照
$G sushi_char $P/char_sushi.txt                                  # 苏轼：青年 / 中年 / 老年
$G cast       $P/cast.txt       --ref $I/sushi_char.png          # 苏辙、二十岁的王朝云
$G zhaoyun_33 $P/zhaoyun_33.txt --ref $I/cast.png                # 三十三岁的王朝云（惠州）

# 2. 关键帧（参考图1 = 苏轼定妆，参考图2 = 苏辙 / 朝云定妆）
for k in K01_bianjing K02_fork K06_rain_side K07_chibi K09_lychee_laugh; do
  $G $k $P/$k.txt --ref $I/sushi_char.png $I/cast.png &
done
for k in K03_alley K04_cell K05_rain_back K10_danzhou_beach; do
  $G $k $P/$k.txt --ref $I/sushi_char.png &
done
$G K08_huizhou $P/K08_huizhou.txt --ref $I/sushi_char.png $I/cast.png &
wait

# 3. 把惠州两帧里的朝云换成三十三岁的样子（保持构图不变）
$G K08_huizhoub      $P/K08_huizhoub.txt      --ref $I/K08_huizhou.png      $I/zhaoyun_33.png &
$G K09_lychee_laughb $P/K09_lychee_laughb.txt --ref $I/K09_lychee_laugh.png $I/zhaoyun_33.png &
wait
echo done
