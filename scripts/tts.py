#!/usr/bin/env python3
"""MiniMax 配音：把 voice/lines.json 里的诗句逐句合成。

用法：python scripts/tts.py [voice/lines.json] [work/voice]
lines.json 每项：{id, text, voice: young|mid|old, speed, emotion?, dict?}
  - voice 对应 voice/voices.json 里的音色 ID（mid / old 需先运行 voice_design.py 生成）
  - dict 是多音字标注。要连词一起标，例如 ["任平生/(ren4)(ping2)(sheng1)"]；只标单字不一定生效。
  - text 里的 <#0.3#> 表示停顿 0.3 秒
需要环境变量 MINIMAX_API_KEY。
"""
import json, os, subprocess, sys, urllib.request

KEY = os.environ.get('MINIMAX_API_KEY') or sys.exit('请先设置环境变量 MINIMAX_API_KEY')
lines = json.load(open(sys.argv[1] if len(sys.argv) > 1 else 'voice/lines.json', encoding='utf-8'))
voices = json.load(open('voice/voices.json', encoding='utf-8'))
out = sys.argv[2] if len(sys.argv) > 2 else 'work/voice'; os.makedirs(out, exist_ok=True)
MODELS = ['speech-2.8-hd', 'speech-2.6-hd', 'speech-02-hd']
for ln in lines:
    for m in MODELS:
        body = {'model': m, 'text': ln['text'], 'stream': False,
                'voice_setting': {'voice_id': voices[ln['voice']], 'speed': ln.get('speed', .9), 'vol': 1, 'pitch': 0,
                                  **({'emotion': ln['emotion']} if ln.get('emotion') else {})},
                **({'pronunciation_dict': {'tone': ln['dict']}} if ln.get('dict') else {}),
                'audio_setting': {'sample_rate': 44100, 'bitrate': 256000, 'format': 'wav', 'channel': 1}}
        req = urllib.request.Request('https://api.minimaxi.com/v1/t2a_v2', data=json.dumps(body).encode(),
                                     headers={'Authorization': f'Bearer {KEY}', 'Content-Type': 'application/json'})
        r = json.load(urllib.request.urlopen(req, timeout=120))
        if r.get('base_resp', {}).get('status_code') == 0 and r.get('data', {}).get('audio'): break
        print(m, r.get('base_resp'))
    else:
        sys.exit(f'失败：{ln["id"]}')
    p = f'{out}/{ln["id"]}.wav'; open(p, 'wb').write(bytes.fromhex(r['data']['audio']))
    d = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]).decode())
    print(ln['id'], m, f'{d:.2f}s')
print('提示：用 ffmpeg 的 silencedetect 量出每句里的停顿，更新 overlay/overlay.js 里 VO 的分句时间，字幕才能和声音对齐。')
