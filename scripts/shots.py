#!/usr/bin/env python3
"""用 Seedance 2.5 生成镜头（首尾帧衔接成一镜到底）。

用法：
  python scripts/shots.py <分辨率> [镜头 ...]      分辨率：480p / 720p / 1080p
  例：python scripts/shots.py 480p                 全部镜头出草稿
      python scripts/shots.py 1080p S09            只重跑 S09
镜头定义在 prompts/shots.json。S10 的首帧取自 S09 成片的最后一帧，要等 S09 生成后再跑：
  ffmpeg -sseof -0.05 -i work/shots/<分辨率>/S09.mp4 -frames:v 1 -update 1 -q:v 2 work/img/S10_first.jpg
输出：work/shots/<分辨率>/<镜头>.mp4
需要环境变量 ARK_API_KEY。设 SEED_FILE=docs/seeds.json 可复用草稿的随机种子，让正式版动作与草稿一致。

参考价格（火山方舟北京区刊例价，2026-11）：5 秒 480p 约 3.4 元，720p 约 7.6 元，1080p 约 18.7 元。
"""
import base64, json, os, subprocess, sys, time, urllib.request, concurrent.futures as cf

KEY = os.environ.get('ARK_API_KEY') or sys.exit('请先设置环境变量 ARK_API_KEY')
H = {'Authorization': 'Bearer ' + KEY, 'Content-Type': 'application/json'}
U = 'https://ark.cn-beijing.volces.com/api/v3/contents/generations/tasks'
MODEL = os.environ.get('SEEDANCE_MODEL', 'doubao-seedance-2-5-260628')
TAIL = '整个镜头是一个连续不间断的长镜头，没有剪切。保持参考帧的画风（中国古风厚涂插画、宣纸水墨质感）、色彩和人物形象不变。画面中不要出现任何文字。'
SHOTS = json.load(open('prompts/shots.json', encoding='utf-8'))
SEEDS = json.load(open(os.environ['SEED_FILE'])) if os.environ.get('SEED_FILE') else {}

def b64(p):
    """PNG 先缩到 1920 宽的 JPG，减小请求体积。"""
    if p.endswith('.png'):
        j = p[:-4] + '_1080.jpg'
        if not os.path.exists(j):
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', p, '-vf', 'scale=1920:-2', '-q:v', '2', j], check=True)
        p = j
    return 'data:image/jpeg;base64,' + base64.b64encode(open(p, 'rb').read()).decode()

def run(name, res):
    s = SHOTS[name]
    content = [{'type': 'text', 'text': s['prompt'] + TAIL},
               {'type': 'image_url', 'role': 'first_frame', 'image_url': {'url': b64(s['first'])}}]
    if s.get('last'):
        content.append({'type': 'image_url', 'role': 'last_frame', 'image_url': {'url': b64(s['last'])}})
    body = {'model': MODEL, 'content': content, 'resolution': res,
            'ratio': 'adaptive',            # 带图片输入时必须是 adaptive
            'duration': s['duration'], 'watermark': False, 'generate_audio': False}
    if name in SEEDS: body['seed'] = SEEDS[name]
    try:
        r = json.load(urllib.request.urlopen(urllib.request.Request(U, data=json.dumps(body).encode(), headers=H), timeout=120))
    except urllib.error.HTTPError as e:
        return name, 'HTTP %d %s' % (e.code, e.read().decode()[:300])
    tid = r['id']; t0 = time.time()
    while True:
        time.sleep(10)
        st = json.load(urllib.request.urlopen(urllib.request.Request(f'{U}/{tid}', headers=H), timeout=60))
        if st['status'] in ('succeeded', 'failed', 'cancelled', 'expired'): break
        if time.time() - t0 > 1500: return name, 'timeout'
    if st['status'] != 'succeeded': return name, json.dumps(st, ensure_ascii=False)[:400]
    out = f'work/shots/{res}/{name}.mp4'; os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, 'wb').write(urllib.request.urlopen(st['content']['video_url'], timeout=300).read())
    return name, f"ok {time.time() - t0:.0f}s tokens={st['usage']['total_tokens']} seed={st.get('seed')}"

if __name__ == '__main__':
    res = sys.argv[1]; names = sys.argv[2:] or [n for n in SHOTS if n != 'S10']
    with cf.ThreadPoolExecutor(6) as ex:
        for n, msg in ex.map(lambda n: run(n, res), names): print(n, msg, flush=True)
