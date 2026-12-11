# 此心安处

用 AI 拍的一部 101 秒短片：苏轼的一生，一镜到底。

一条路上，人来了又走，他一直往前。从汴京的春天，走进乌台的牢房，走过黄州的雨、赤壁的月、惠州的荔枝林，一直走到儋州的海边。最后他第一次回身，看见身后所有陪他走过的人。

> 心似已灰之木，身如不系之舟。问汝平生功业，黄州惠州儋州。
> ——苏轼《自题金山画像》

这个仓库公开的是**制作方法**：分镜、提示词、生成与合成脚本。成片和 AI 生成的图片、视频、音乐不在仓库里。

## 流程

| 步骤 | 工具 | 脚本 |
|---|---|---|
| 1. 定妆照与关键帧 | 火山方舟 Seedream 5.5（图生图保持人物一致） | `scripts/keyframes.sh` |
| 2. 镜头 | 火山方舟 Seedance 2.5（首尾帧衔接） | `scripts/shots.py` |
| 3. 配音 | MiniMax speech-2.8-hd + 音色设计 | `scripts/voice_design.py`、`scripts/tts.py` |
| 4. 配乐 | Suno（手动生成，不在仓库里） | — |
| 5. 书法字幕层 | Canvas 逐帧渲染透明 PNG | `overlay/` |
| 6. 剪辑与混音 | ffmpeg + Python | `scripts/build_video.sh`、`scripts/mix.py` |

**一镜到底的做法：** 相邻两个镜头共用同一张关键帧，前一镜以它结尾、后一镜以它开头（Seedance 的 `first_frame` / `last_frame`）。11 个镜头首尾相接，看起来就是一个不间断的长镜头。

## 运行

需要 Python 3、Node 18+、ffmpeg，以及 [Lemo-Opuscar](https://github.com/lemomo-ai/lemo-opuscar)（MIT 部分：页面渲染器和环境声合成）。

```sh
cp .env.example .env            # 填入 ARK_API_KEY、MINIMAX_API_KEY、LEMO_DIR
set -a; . ./.env; set +a
(cd overlay && npm install)     # 字体

sh scripts/keyframes.sh                       # 1. 定妆照和关键帧 → work/img/
python3 scripts/shots.py 480p                 # 2a. 草稿（先看节奏）
SEED_FILE=docs/seeds.json python3 scripts/shots.py 1080p   # 2b. 正式版
#   S10 要等 S09 出来后，取 S09 最后一帧再跑，见 shots.py 说明
python3 scripts/voice_design.py && python3 scripts/tts.py  # 3. 配音 → work/voice/
for r in "0 606" "606 1212" "1212 1818" "1818 2424"; do node overlay/render_png.mjs $r & done; wait   # 5. 字幕层
sh scripts/build_video.sh work/shots/1080p work/video.mp4  # 6a. 画面
python3 scripts/mix.py <你的配乐.mp3>                       # 6b. 混音 → work/mix.wav
ffmpeg -i work/video.mp4 -i work/mix.wav -map 0:v -map 1:a -c:v copy \
  -af loudnorm=I=-15:TP=-1.5:LRA=11 -c:a aac -b:a 192k -shortest 此心安处.mp4
```

AI 生成结果每次都不同，同样的提示词不会得到一模一样的画面。`docs/seeds.json` 是原片草稿用的随机种子，只能让同一账号、同一输入下的结果尽量接近。

## 成本

这一版实际花费约 **490 元**（火山方舟）加约 10 美元（MiniMax）：

| 项目 | 约合 |
|---|---|
| 480p 草稿 11 个镜头 | 60 元 |
| 1080p 正式版（含 5 个镜头重拍） | 400 元 |
| 测试镜头与约 25 张生图 | 35 元 |

参考价：Seedance 2.5 一个 5 秒镜头，480p 约 3.4 元，720p 约 7.6 元，1080p 约 18.7 元（火山方舟北京区刊例价，2026 年 11 月）。

省钱建议：正式版用 720p；草稿只跑转场等高风险镜头；定妆和关键帧先定死再开拍。照这样做，一部 100 秒大约 120～180 元。

## 踩过的坑

- 带图片输入时，Seedance 的 `ratio` 必须是 `adaptive`，否则报错。
- 真人感较强的正脸特写作为输入帧时，可能被判"疑似真人"而拒绝。结尾镜头因此只给了首帧。
- 模型有时会在一个镜头里擅自"跳切"，提示词里要明确写"全程一个连续镜头，不要切换画面"。
- MiniMax 默认把"一蓑烟雨任平生"的"任"读成 rén。`pronunciation_dict` 只标单字 `任/(ren4)` 不起作用，要连词一起标：`任平生/(ren4)(ping2)(sheng1)`。可以用 parselmouth 测这个字的音高走向，上扬是第二声，下降是第四声，不用全靠耳朵。
- 配音别给中年音色加 `emotion: happy`，音高会明显升高，听起来像换了个年轻人。
- 同一角色跨越十几年时，要单独出不同年龄的定妆照，否则人物会一直不变老。
- 火山方舟允许欠费，余额变负后所有生成请求都会返回 `AccountOverdueError`。建议在控制台设置费用预警。

## 目录

```
docs/storyboard.md     分镜表（时间线、诗句、字幕）
docs/seeds.json        原片草稿用的随机种子
prompts/*.txt          定妆照和关键帧的提示词
prompts/shots.json     11 个镜头：时长、首尾帧、提示词
voice/lines.json       7 句诗的文本、停顿、语速、多音字标注
voice/voices.json      音色 ID（中年、老年需自己生成）
overlay/               书法字幕层（钩子、竖排诗句、石刻说明、片名）
scripts/               生成、剪辑、混音脚本
```

## 素材与许可

- 诗词为苏轼作品，属于公有领域。
- 字体：马善政楷书（Ma Shan Zheng）、思源宋体（Noto Serif SC），均为 SIL OFL 许可，通过 npm 安装，不随仓库分发。
- 依赖的 Lemo-Opuscar 代码部分为 MIT 许可。
- AI 生成的图片、视频、配音和音乐不在仓库中。自己生成时，请遵守火山方舟、MiniMax、Suno 各自的使用条款。用 Suno 免费版生成的音乐只能用于非商业用途。
