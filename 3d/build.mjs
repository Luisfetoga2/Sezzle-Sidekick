// Bundles the 3D layer, model packs and audio into one offline page:  node 3d/build.mjs   (needs three, esbuild, fflate)
import fs from 'fs'; import path from 'path'; import { createRequire } from 'module'; import { fileURLToPath } from 'url';
const H = path.dirname(fileURLToPath(import.meta.url)), R = path.join(H, '..'), mods = process.env.NODE_MODULES || path.join(H, 'node_modules'), req = createRequire(path.join(mods, 'x.js')), esbuild = req('esbuild');
const out = process.argv[2] || path.join(R, 'index.html'), dev = process.argv.includes('--dev');
const b = await esbuild.build({ entryPoints: [path.join(H, 'src/main.js')], bundle: true, format: 'iife', minify: !dev, write: false, nodePaths: [mods], target: 'es2020', legalComments: 'none', logLevel: 'warning' });
const js = b.outputFiles[0].text.replace(/<\/script/g, '<\\/script'), css = fs.readFileSync(path.join(H, 'src/three.css'), 'utf8'), models = {}, audio = { data: {}, meta: {} };
for (const f of fs.readdirSync(path.join(H, 'assets')).sort()) if (f.endsWith('.bin')) models[f.slice(0, -4)] = fs.readFileSync(path.join(H, 'assets', f)).toString('base64');
const A = path.join(H, 'audio/out'); if (fs.existsSync(A)) for (const f of fs.readdirSync(A).sort()) if (/\.mp3$/.test(f)) audio.data[f.slice(0, -4)] = fs.readFileSync(path.join(A, f)).toString('base64'); else if (/\.json$/.test(f)) audio.meta[f.slice(0, -5)] = JSON.parse(fs.readFileSync(path.join(A, f), 'utf8'));
let h = fs.readFileSync(path.join(R, 'index-2d.html'), 'utf8'); const at = (s, f) => { const i = h.lastIndexOf(s); if (i < 0) throw new Error('marker ' + s); h = h.slice(0, i) + f + h.slice(i); };
const font = (n, f, w) => `@font-face{font-family:"${n}";src:url(data:font/woff2;base64,${fs.readFileSync(path.join(H, 'fonts', f)).toString('base64')}) format("woff2");font-weight:${w};font-display:block}\n`;
h = h.replace('</style>', () => font('Fredoka', 'fredoka-latin-wght-normal.woff2', '300 700') + font('Nunito', 'nunito-latin-wght-normal.woff2', '200 1000') + css + '</style>').replace('<div id="app">', () => '<div id="app">\n  <div id="s3load" aria-live="polite"><i></i><span>Opening Maple Row…</span></div>');
at('</body>', `<script>window.__S3D={models:${JSON.stringify(models)},audio:${JSON.stringify(audio)}};</script>\n<script>${js}</script>\n`);
fs.writeFileSync(out, h); console.log(path.basename(out), (h.length / 1048576).toFixed(2) + ' MB');
