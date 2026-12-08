// Usage: node preview.js out.png t1 t2 ...  -> contact sheet of frames at given times
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const [out, ...times] = process.argv.slice(2);
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  const errs = []; page.on('pageerror', e => errs.push(e.message));
  await page.goto('file://' + path.resolve(__dirname, process.env.SCENE || 'scene.html'));
  await page.evaluate(() => document.fonts.ready);
  const imgs = [];
  for (const t of times) { await page.evaluate(t => renderFrame(t), parseFloat(t)); imgs.push((await page.screenshot({ type: 'jpeg', quality: 80 })).toString('base64')); }
  const sheet = await browser.newPage({ viewport: { width: 270 * Math.min(times.length, 6), height: 480 * Math.ceil(times.length / 6) } });
  await sheet.setContent(`<body style="margin:0;display:flex;flex-wrap:wrap">${imgs.map((b, i) => `<div style="position:relative"><img src="data:image/jpeg;base64,${b}" width=270 height=480><span style="position:absolute;top:4px;left:4px;background:#000;color:#fff;font:14px sans-serif">${times[i]}</span></div>`).join('')}</body>`);
  await sheet.screenshot({ path: out, fullPage: true });
  if (errs.length) console.log('ERRORS', errs);
  await browser.close();
})();
