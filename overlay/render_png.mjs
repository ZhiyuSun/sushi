// 把文字层逐帧渲染成透明 PNG：node overlay/render_png.mjs <起始帧> <结束帧> [fps=24] [输出目录=work/overlay]
// 依赖 Lemo-Opuscar（MIT）的页面加载器：设环境变量 LEMO_DIR 指向它的目录（默认 ~/lemo-opuscar）
import fs from 'fs'; import path from 'path'; import os from 'os'; import { fileURLToPath, pathToFileURL } from 'url';
const LEMO = process.env.LEMO_DIR || path.join(os.homedir(), 'lemo-opuscar');
const { openDemo, closeServer } = await import(pathToFileURL(path.join(LEMO, 'core/render/page.mjs')).href);
const here = path.dirname(fileURLToPath(import.meta.url));
const [a, b, fps = 24, out = 'work/overlay'] = process.argv.slice(2); fs.mkdirSync(out, { recursive: true });
const blank = path.join(out, '_blank.png');
const { browser, page } = await openDemo(here, { w: 1920, h: 1080, q: '' });
for (let f = +a; f < +b; f++) {
  const p = path.join(out, `f${String(f).padStart(5, '0')}.png`);
  const empty = await page.evaluate(t => { window.render(t); const d = document.getElementById('c').getContext('2d').getImageData(0, 0, 1920, 1080).data; for (let i = 3; i < d.length; i += 4 * 97) if (d[i]) return false; return true; }, f / fps);
  if (empty && fs.existsSync(blank)) { fs.copyFileSync(blank, p); continue; }
  await page.screenshot({ path: p, type: 'png', omitBackground: true });
  if (empty) fs.copyFileSync(p, blank);
}
await browser.close(); try { closeServer(); } catch {}
