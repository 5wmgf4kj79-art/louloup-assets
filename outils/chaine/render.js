// node render.js page.html out.png W H  -> capture d'écran (fond transparent si la page n'en a pas)
const { chromium } = require('playwright');
(async () => {
  const [html, out, w, h] = process.argv.slice(2);
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: +w, height: +h }, deviceScaleFactor: 1 });
  await p.goto('file://' + require('path').resolve(html)); await p.evaluate(() => document.fonts.ready);
  await p.waitForTimeout(150); await p.screenshot({ path: out, omitBackground: true }); await b.close();
})();
