// Rasterizza gli SVG dei fogli della salita in PNG (900 px di larghezza, scala 2).
// Uso: node genera_fogli_salita.js <cartella-uscita> <credito.svg> <foglio.svg>...
// Provvisorio come genera_fogli_salita.py, che lo lancia. Serve playwright (canale unstable, ADR-0099).
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
(async()=>{const b=await chromium.launch();const p=await b.newPage({deviceScaleFactor:2});
const [out,credito,...files]=process.argv.slice(2);
const dato=s=>`data:image/svg+xml;base64,${Buffer.from(s).toString('base64')}`;
const misure=s=>s.match(/viewBox="[-\d.]+ [-\d.]+ ([\d.]+) ([\d.]+)"/).slice(1).map(Number);
const c=fs.readFileSync(credito,'utf8'),[cw,ch]=misure(c);
for(const f of files){const s=fs.readFileSync(f,'utf8'),[w,h]=misure(s);
// Il foglio sta dov'è sempre stato; la fascia comincia al primo pixel intero sotto di lui.
const alto=Math.ceil(900*h/w),fascia=Math.ceil(900*ch/cw);
await p.setViewportSize({width:900,height:alto+fascia});
await p.setContent(`<body style="margin:0"><img style="width:900px;display:block" src="${dato(s)}"><img style="width:900px;display:block;position:absolute;left:0;top:${alto}px" src="${dato(c)}">`);
await p.waitForFunction(()=>[...document.images].every(i=>i.complete));
await p.screenshot({path:path.join(out,path.basename(f,'.svg')+'.png')});}
await b.close();})().catch(e=>{console.error(e.message);process.exit(1);});
