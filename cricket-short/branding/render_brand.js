// node branding/render_brand.js -> branding/out/{logo.png, logo_icon.png, banner.png, banner_safe_area_preview.png}
const { chromium } = require('playwright');
const path = require('path'); const fs = require('fs');
(async () => {
  const out = path.join(__dirname, 'out'); fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch();
  const errs = [];
  for (const [mode, w, h, file] of [['logo', 800, 800, 'logo.png'], ['dp', 800, 800, 'logo_v2.png'], ['icon', 800, 800, 'logo_icon.png'], ['banner', 2560, 1440, 'banner.png'], ['banner2', 2560, 1440, 'banner_v2.png']]) {
    const p = await b.newPage({ viewport: { width: w, height: h } });
    p.on('pageerror', e => errs.push(e.message));
    await p.goto('file://' + path.join(__dirname, 'brand.html') + '?mode=' + mode);
    await p.waitForTimeout(300);
    await p.screenshot({ path: path.join(out, file), omitBackground: mode !== 'banner' });
    if (mode.startsWith('banner')) { const sfx = mode === 'banner2' ? '_v2' : ''; await p.screenshot({ path: path.join(out, `banner${sfx}.jpg`), type: 'jpeg', quality: 90 }); await p.screenshot({ path: path.join(out, `banner${sfx}_safe_area_preview.png`), clip: { x: 507, y: 508, width: 1546, height: 423 } }); }
    await p.close();
  }
  if (errs.length) console.log(errs);
  await b.close(); console.log('done');
})();
