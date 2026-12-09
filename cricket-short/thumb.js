// Screenshot a scene's renderThumb() to a PNG.  Usage: SCENE=rohit.html node thumb.js out/thumb.png
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await p.goto('file://' + __dirname + '/' + process.env.SCENE);
  await p.evaluate(() => document.fonts.ready);
  await p.evaluate(() => renderThumb());
  await p.waitForTimeout(300);
  await p.screenshot({ path: process.argv[2] });
  await b.close();
})();
