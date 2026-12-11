// 《一路向南》文字层：钩子、竖排诗句、石刻地名、片名（透明底）
const cv = document.getElementById('c'), ctx = cv.getContext('2d');
window.DUR = 101;
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const seg = (t, a, b) => clamp((t - a) / (b - a));
const ss = x => x * x * (3 - 2 * x), eo = x => 1 - (1 - x) ** 3;
const IV = '#f6eedb', GOLD = '#ffd27a';

// 配音放置时间 + 每个分句在音频里的起止（由停顿测得）
const VO = {
  v1: { at: 16.0, ph: [['但愿人长久', .23, 1.14], ['千里共婵娟', 1.97, 3.11]], cols: [1700, 1600], top: 150, size: 66 },
  v2: { at: 37.0, ph: [['一蓑烟雨', .23, 1.56], ['任平生', 2.33, 3.34, 1]], cols: [1700, 1590], top: 150, size: 70 },
  v3: { at: 45.0, ph: [['大江东去', .24, 1.30], ['浪淘尽', 2.17, 3.29], ['千古风流人物', 3.98, 5.52]], cols: [1720, 1625, 1530], top: 130, size: 66 },
  v4: { at: 63.5, ph: [['日啖荔枝三百颗', .25, 2.25], ['不辞长作岭南人', 3.13, 5.43]], cols: [1720, 1625], top: 130, size: 62 },
  v5: { at: 71.0, ph: [['不合时宜', .32, 1.55], ['惟有朝云', 2.65, 4.07], ['能识我', 4.94, 5.90, 1]], cols: [380, 285, 180], top: 170, size: 66 },
  v6: { at: 81.0, ph: [['九死南荒吾不恨', .23, 2.96], ['兹游奇绝冠平生', 3.98, 6.60]], cols: [1720, 1625], top: 130, size: 62 },
  v7: { at: 90.5, end: 98.3, ph: [['问汝平生功业', .24, 2.12], ['黄州', 3.49, 4.12, 2], ['惠州', 5.14, 5.74, 2], ['儋州', 6.66, 7.15, 2]], cols: [480, 360, 250, 140], top: 170, size: 58 },
};
const HOLD = 1.8, FADE = .7;

function glyph(ch, x, y, size, col, k, alpha) {
  if (k <= 0) return;
  const e = eo(k), sc = 1.18 - .18 * e;
  ctx.save(); ctx.translate(x, y); ctx.scale(sc, sc);
  ctx.font = `${size}px "Ma Shan Zheng"`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  ctx.globalAlpha = alpha * ss(clamp(k * 1.4));
  ctx.shadowColor = 'rgba(8,10,14,.8)'; ctx.shadowBlur = size * .22; ctx.shadowOffsetY = 2;
  ctx.fillStyle = col; ctx.fillText(ch, 0, 0);
  if (col === GOLD) { ctx.shadowColor = 'rgba(255,190,90,.7)'; ctx.shadowBlur = size * .5; ctx.shadowOffsetY = 0; ctx.fillText(ch, 0, 0); }
  ctx.restore();
}
function poem(t, v) {
  const end = v.end ?? (v.at + v.ph[v.ph.length - 1][2] + HOLD), alpha = 1 - ss(seg(t, end, end + FADE));
  if (t < v.at || alpha <= 0) return;
  v.ph.forEach(([txt, a, b, kind], i) => {
    const x = v.cols[i], size = kind === 2 ? v.size * 1.9 : kind === 1 ? v.size * 1.3 : v.size, col = kind ? GOLD : IV;
    const n = txt.length, step = size * 1.08;
    let y = v.top + (kind === 2 ? 30 : 0);
    for (let j = 0; j < n; j++) {
      const t0 = v.at + a + (b - a) * j / n;
      glyph(txt[j], x, y + size / 2, size, col, seg(t, t0, t0 + .45), alpha);
      y += step;
    }
  });
}
// 石刻小字：左下角，竖线分隔
function stone(t, t0, t1, place, year, right) {
  const a = ss(seg(t, t0, t0 + .8)) * (1 - ss(seg(t, t1 - .8, t1))); if (a <= 0) return;
  ctx.save(); ctx.globalAlpha = a * .92; ctx.shadowColor = 'rgba(0,0,0,.75)'; ctx.shadowBlur = 8;
  ctx.fillStyle = IV; ctx.textBaseline = 'alphabetic'; ctx.textAlign = right ? 'right' : 'left';
  const x = right ? 1850 : 70;
  ctx.font = '600 36px "Noto Serif SC"'; ctx.fillText(place, x, 990);
  ctx.font = '400 24px "Noto Serif SC"'; ctx.globalAlpha = a * .75; ctx.fillText(year, x, 1030);
  ctx.restore();
}
function hook(t) {
  const L = [['他叫苏轼', .6], ['一生三次被贬　越贬越远', 2.0], ['最后只写下三个地名', 3.4]];
  L.forEach(([s, t0], i) => {
    const a = ss(seg(t, t0, t0 + .9)) * (1 - ss(seg(t, 5.9, 6.8))); if (a <= 0) return;
    ctx.save(); ctx.globalAlpha = a; ctx.textAlign = 'center'; ctx.font = '400 46px "Noto Serif SC"'; ctx.fillStyle = '#efe6d2';
    ctx.fillText(s, 960, 460 + i * 76); ctx.restore();
  });
}
function title(t) {
  const a = ss(seg(t, 98.6, 99.6)); if (a <= 0) return;
  ctx.fillStyle = `rgba(0,0,0,${.55 * a})`; ctx.fillRect(0, 0, 1920, 1080);
  ctx.save(); ctx.globalAlpha = a; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  ctx.shadowColor = 'rgba(0,0,0,.7)'; ctx.shadowBlur = 20;
  ctx.font = '150px "Ma Shan Zheng"'; ctx.fillStyle = IV; ctx.fillText('此心安处', 960, 500);
  ctx.font = '400 30px "Noto Serif SC"'; ctx.globalAlpha = a * .85; ctx.fillText('苏轼　一〇三七 — 一一〇一', 960, 630);
  ctx.restore();
}
function render(t) {
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.clearRect(0, 0, 1920, 1080);
  hook(t);
  stone(t, 8.5, 13.5, '汴京', '一〇五七 · 苏轼与弟弟苏辙同榜进士');
  stone(t, 22.5, 27.5, '乌台', '一〇七九 · 因诗获罪，下狱一百三十日');
  stone(t, 31.5, 36.5, '黄州', '一〇八〇 · 出狱被贬，一住四年');
  stone(t, 40.5, 45.0, '王朝云', '苏轼侍妾，随他南迁', true);
  stone(t, 57.5, 62.5, '惠州', '一〇九四 · 再贬岭南');
  stone(t, 76.8, 80.8, '朝云', '卒于惠州　年三十四', true);
  stone(t, 81.5, 86.5, '儋州', '一〇九七 · 六十二岁，贬至天涯海角');
  for (const k in VO) poem(t, VO[k]);
  title(t);
}
window.render = render;
window.VO_AT = Object.fromEntries(Object.entries(VO).map(([k, v]) => [k, v.at]));
(async () => {
  await Promise.all(['72px "Ma Shan Zheng"', '400 30px "Noto Serif SC"', '600 36px "Noto Serif SC"'].map(f => document.fonts.load(f, '他一生被贬了十几次最后只写下三个地名。，但愿人长久千里共婵娟一蓑烟雨任平生大江东去浪淘尽千古风流人物日啖荔枝三百颗不辞长作岭南人合时宜惟有朝云能识我九死南荒吾恨兹游奇绝冠问汝功业黄州惠儋路向苏轼〇三七—汴京五乌台下狱十日八二四卒于年')));
  window.READY = true;
})();
