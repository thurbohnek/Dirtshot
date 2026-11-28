// Builds the app version of Dirtshot: app/dist/index.html from ../index.html (the web game stays untouched).
//   node app/build.mjs
// 1. Google Fonts are downloaded and put inside the file, so the app looks right offline (the web version keeps the link).
// 2. Small app-only patches (each must match exactly, otherwise the build stops so a game change cannot silently break it):
//    - anonymous stats: the app runs at https://localhost (Android) / capacitor://localhost (iPhone), which the game treats as
//      a developer machine and turns stats off. In the app they stay on.
//    - the "start" event reports app-android / app-ios instead of localhost as host.
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));
let html = readFileSync(join(here, '..', 'index.html'), 'utf8');
const ver = (html.match(/const VER = '(v\d+)'/) || [])[1];
if (!ver) throw new Error('VER not found in index.html');

function patch(from, to, what) {
  const n = html.split(from).length - 1;
  if (n !== 1) throw new Error(`App patch "${what}": expected 1 match, found ${n}`);
  html = html.replace(from, to);
}
const NATIVE = `(window.Capacitor && window.Capacitor.isNativePlatform && window.Capacitor.isNativePlatform())`;
patch(`/^(localhost|127\\.)/.test(location.hostname)`, `(!${NATIVE} && /^(localhost|127\\.)/.test(location.hostname))`, 'stats on in app');
patch(`host: location.hostname || 'artifact'`, `host: (${NATIVE} ? 'app-' + window.Capacitor.getPlatform() : location.hostname) || 'artifact'`, 'host label');

// Fonts
const link = html.match(/<link rel="stylesheet" href="(https:\/\/fonts\.googleapis\.com\/[^"]+)">/);
if (link && !process.env.SKIP_FONTS) {
  const UA = 'Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Mobile Safari/537.36';
  const css = await (await fetch(link[1].replace(/&amp;/g, '&'), { headers: { 'User-Agent': UA } })).text();
  // keep only the latin and latin-ext subsets (the game's text is English; ext covers æøå and other accents)
  const blocks = css.split(/(?=\/\* )/).filter(b => /^\/\* (latin|latin-ext) \*\//.test(b));
  if (!blocks.length) throw new Error('No font blocks found:\n' + css.slice(0, 400));
  let out = '';
  for (const b of blocks) {
    const url = (b.match(/url\((https:[^)]+)\)/) || [])[1];
    const buf = Buffer.from(await (await fetch(url)).arrayBuffer());
    out += b.replace(url, `data:font/woff2;base64,${buf.toString('base64')}`);
  }
  html = html.replace(link[0], `<style>/* fonts built in for the app */\n${out}</style>`);
  console.log(`Fonts built in: ${blocks.length} files, ${Math.round(out.length / 1024)} KB`);
} else if (!link) console.log('No Google Fonts link found (nothing to build in)');

mkdirSync(join(here, 'dist'), { recursive: true });
writeFileSync(join(here, 'dist', 'index.html'), html);
writeFileSync(join(here, 'dist', 'version.txt'), ver + '\n');
console.log(`app/dist/index.html: Dirtshot ${ver}, ${Math.round(html.length / 1024)} KB`);
