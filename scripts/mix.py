"""混音：音乐 + 7 句配音 + 环境声，输出 work/mix.wav。
用法：python scripts/mix.py <音乐文件>
环境声合成用到 Lemo-Opuscar（MIT）的 core/audio，设环境变量 LEMO_DIR 指向它的目录（默认 ~/lemo-opuscar）。
"""
import os, sys, json, numpy as np, soundfile as sf, subprocess
sys.path.insert(0, os.environ.get('LEMO_DIR', os.path.expanduser('~/lemo-opuscar')))
from core.audio.sfx import SR, add, noise, brown, lp, hp, bp, thump, limit

DUR = 101.0
N = int(DUR * SR)
def load(p):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()
t = np.arange(N) / SR
def env(points):  # 分段线性包络 [(t, v), ...]
    xs, ys = zip(*points); return np.interp(t, xs, ys).astype(np.float32)

# —— 音乐 ——
mus = np.zeros((N, 2), np.float32); m = load(sys.argv[1]); mus[:min(N, len(m))] = m[:N]
# —— 配音 ——
VO_AT = {'v1': 16.0, 'v2': 37.0, 'v3': 45.0, 'v4': 63.5, 'v5': 71.0, 'v6': 81.0, 'v7': 90.5}
vo = np.zeros(N, np.float32)
for k, at in VO_AT.items():
    x = load(f'work/voice/{k}.wav').mean(1); s = int(at * SR); vo[s:s + len(x)] += x[:N - s]
vo = vo / (np.abs(vo).max() + 1e-9) * .85
# 配音时压低音乐
e = np.convolve(np.abs(vo), np.ones(int(.3 * SR)) / int(.3 * SR), 'same')
duck = 1 - .5 * np.clip(e / .04, 0, 1)
mus *= (duck * .62)[:, None]

# —— 环境声 ——
amb = np.zeros((N, 2), np.float32)
def bed(sig, points, gain, width=2400):
    g = env(points) * gain; amb[:, 0] += sig * g; amb[:, 1] += np.roll(sig, width) * g
rng = np.random.default_rng(7)
crowd = bp(noise(DUR), 250, 1800); crowd *= (1 + .5 * np.sin(2 * np.pi * .7 * t + rng.random() * 6)); bed(crowd, [(6.5, 0), (8, 1), (13.5, 1), (15.5, 0)], .03)      # 汴京街市
wind = lp(brown(DUR), 700); bed(wind, [(14, 0), (16, 1), (20, .6), (22, 0), (43, 0), (45, 1), (52, 1), (55, .3), (60, 0)], .05)                           # 岔路口 / 赤壁高空风
rain = hp(lp(noise(DUR), 7000), 500); bed(rain, [(31, 0), (32.5, 1), (39, 1), (42, .2), (44, 0)], .05)                                                    # 黄州雨
river = lp(brown(DUR), 400); bed(river, [(42, 0), (45, 1), (52, 1), (55, 0)], .06)                                                                         # 大江
cic = bp(noise(DUR), 4200, 6500) * (.6 + .4 * np.sin(2 * np.pi * 9 * t) ** 2); bed(cic, [(60, 0), (63, 1), (76, .6), (80, 0)], .012)                       # 荔枝林蝉声
waves = lp(noise(DUR), 1200) * (.55 + .45 * np.sin(2 * np.pi * t / 6.5) ** 2); bed(waves, [(80, 0), (83, 1), (96, 1), (100.5, 0)], .05)                  # 儋州海浪
# 乌台铁门合上（S03 第 4.6 秒左右）
def clank(d=1.6):
    tt = np.arange(int(d * SR)) / SR
    s = sum(np.sin(2 * np.pi * f * tt) * np.exp(-tt * k) for f, k in [(180, 6), (437, 9), (811, 12), (1523, 18)])
    return (s / 4 * .8 + lp(noise(d), 1500) * np.exp(-tt * 30) * 2).astype(np.float32)
add(amb, clank(), 25.6, .35); add(amb, thump(.6, 50), 25.6, .5)

mix = mus + amb
mix[:, 0] += vo; mix[:, 1] += vo
fade = np.ones(N, np.float32); n = int(.8 * SR); fade[-n:] = np.linspace(1, 0, n)
mix = np.stack([limit(mix[:, 0], .9), limit(mix[:, 1], .9)], 1) * fade[:, None]
sf.write('work/mix.wav', mix, SR)
print('ok')
