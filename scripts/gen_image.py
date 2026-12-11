#!/usr/bin/env python3
"""用火山方舟 Seedream 生成一张图。

用法：
  python scripts/gen_image.py <名字> <提示词文件> [--ref 参考图 ...] [--model 模型] [--size 2560x1440]
输出：work/img/<名字>.png
需要环境变量 ARK_API_KEY。
"""
import argparse, base64, json, os, sys, time, urllib.request

ap = argparse.ArgumentParser()
ap.add_argument('name'); ap.add_argument('prompt_file')
ap.add_argument('--ref', nargs='*', default=[])
ap.add_argument('--model', default='doubao-seedream-5-5-261028')
ap.add_argument('--size', default='2560x1440')
a = ap.parse_args()

key = os.environ.get('ARK_API_KEY') or sys.exit('请先设置环境变量 ARK_API_KEY')
prompt = open(a.prompt_file, encoding='utf-8').read().strip()
body = {'model': a.model, 'prompt': prompt, 'size': a.size, 'response_format': 'b64_json', 'watermark': False}
if a.ref:
    imgs = []
    for p in a.ref:
        ext = p.rsplit('.', 1)[-1].lower().replace('jpg', 'jpeg')
        imgs.append(f'data:image/{ext};base64,' + base64.b64encode(open(p, 'rb').read()).decode())
    body['image'] = imgs[0] if len(imgs) == 1 else imgs
req = urllib.request.Request('https://ark.cn-beijing.volces.com/api/v3/images/generations', data=json.dumps(body).encode(),
                             headers={'Authorization': f'Bearer {key}', 'Content-Type': 'application/json'})
t0 = time.time()
try:
    r = json.load(urllib.request.urlopen(req, timeout=300))
except urllib.error.HTTPError as e:
    sys.exit(f'HTTP {e.code} {e.read().decode()[:800]}')
os.makedirs('work/img', exist_ok=True)
for i, d in enumerate(r['data']):
    out = f'work/img/{a.name}' + (f'_{i}' if i else '') + '.png'
    open(out, 'wb').write(base64.b64decode(d['b64_json']))
    print(out, f'{time.time() - t0:.0f}s', r.get('usage', ''))
