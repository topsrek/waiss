// Export the decks built by tools/deck.py:
//   node tools/export-deck.js                              every edition's deck (the "deck" of editions/*.json)
//   node tools/export-deck.js build/master exports/master  one deck
// A deck is skipped if nothing changed since its last export (<out dir>/.rendered); --force renders it anyway.
// -> one PNG per slide (the real deck, jumped to slide N) + waiss-slides.pdf (static fallback, ?print layout).
// Playwright's Chromium; the blob is WebGL, the swiftshader flags make it render without a GPU.
const { chromium } = require('playwright');
const crypto = require('crypto');
const fs = require('fs');
const path = require('path');

const args = process.argv.slice(2).filter((a) => a !== '--force');
const force = args.length < process.argv.length - 2;

// What the images depend on (the deck, this script, the browser version) plus the images themselves, so a PNG that is
// missing or was replaced (git checkout) also counts as a change. null: not all files are there.
function fingerprint(src, dst, slides) {
  const h = crypto.createHash('sha256');
  const files = [path.join(src, 'index.html'), __filename, path.join(__dirname, '..', 'package-lock.json'),
    ...slides.map((s) => path.join(dst, s + '.png')), path.join(dst, 'waiss-slides.pdf')];
  for (const f of files) {
    if (!fs.existsSync(f)) return null;
    h.update(crypto.createHash('sha256').update(fs.readFileSync(f)).digest());
  }
  return h.digest('hex');
}

async function exportDeck(src, dst) {
  const { slides } = JSON.parse(fs.readFileSync(path.join(src, 'meta.json'), 'utf8'));
  const stamp = path.join(dst, '.rendered');
  const before = fingerprint(src, dst, slides);
  if (!force && before && fs.existsSync(stamp) && fs.readFileSync(stamp, 'utf8') === before) {
    console.log(`${dst} is up to date (${slides.length} slides)`);
    return;
  }
  const url = 'file://' + path.resolve(src, 'index.html');
  fs.mkdirSync(dst, { recursive: true });
  for (const f of fs.readdirSync(dst)) if (f.endsWith('.png')) fs.unlinkSync(path.join(dst, f)); // no stale slides
  const browser = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader'] });
  // Each load compiles the shader in SwiftShader (CPU) and fetches Google Fonts: on a busy CI runner that can take
  // longer than Playwright's default 30 s, so wait longer and try once more before giving up.
  const open = async (suffix, tries = 2) => {
    const page = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
    let failed = null; // e.g. Google Fonts not reachable: the slide would be kept in a fallback font
    page.on('requestfailed', (r) => { if (/^https?:/.test(r.url())) failed = `${r.url()}: ${r.failure().errorText}`; });
    page.on('response', (r) => { if (r.status() >= 400) failed = `${r.url()}: ${r.status()}`; });
    page.on('console', (m) => m.type() === 'warning' || m.type() === 'error' ? console.warn(m.text()) : 0);
    try {
      await page.goto(url + (suffix.startsWith('#') ? '?still' : '') + suffix, { timeout: 120000 });
      await page.waitForFunction(() => document.documentElement.dataset.ready === '1', null, { timeout: 300000 });
      if (failed) throw new Error(failed);
    } catch (e) {
      await page.close();
      if (tries <= 1) throw e;
      console.warn(`retrying ${suffix}: ${e.message.split('\n')[0]}`);
      return open(suffix, tries - 1);
    }
    await page.waitForTimeout(1200); // slide fade-in (0.45 s delay + 0.55 s)
    return page;
  };
  // SwiftShader can lose the very first WebGL context while it compiles the shader: warm it up once.
  await (await open('#1')).close();
  for (let i = 0; i < slides.length; i++) {
    const page = await open('#' + (i + 1));
    const file = path.join(dst, slides[i] + '.png');
    await page.screenshot({ path: file });
    console.log('wrote', file);
    await page.close();
  }
  const page = await open('?print');
  const pdf = path.join(dst, 'waiss-slides.pdf');
  await page.pdf({ path: pdf, width: '1920px', height: '1080px', printBackground: true, preferCSSPageSize: true });
  console.log('wrote', pdf);
  await browser.close();
  fs.writeFileSync(stamp, fingerprint(src, dst, slides));
}

(async () => {
  const [src, dst] = args;
  if (src && !dst) { console.error('usage: node tools/export-deck.js [--force] [<build dir> <out dir>]'); process.exit(1); }
  if (src) return exportDeck(src, dst);
  for (const f of fs.readdirSync('editions').filter((f) => f.endsWith('.json')).sort()) {
    const { deck } = JSON.parse(fs.readFileSync(path.join('editions', f), 'utf8'));
    if (deck) await exportDeck(path.join('build', deck), path.join('exports', deck));
  }
})();
