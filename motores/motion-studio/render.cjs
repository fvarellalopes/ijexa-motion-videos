const {createCanvas,loadImage,GlobalFonts}=require('@napi-rs/canvas')
for(const [f,fam] of [['Cinzel-500-latin.woff2','Cinzel'],['CormorantGaramond-400-latin.woff2','Cormorant Garamond'],['PlusJakartaSans-400-latin.woff2','Plus Jakarta Sans']])GlobalFonts.registerFromPath(__dirname+'/assets/fonts/'+f,fam)
const {setup,gem,PALETTES,modes}=require('./motor.cjs')
const fs=require('node:fs'),path=require('node:path')
const file=process.argv[2],cfg=JSON.parse(fs.readFileSync(file)),fps=24
const width=cfg.width||540,height=width*16/9
if(!Number.isInteger(height/2)||width%2||!(cfg.duration>0))throw Error('Formato inválido')
function sample(i,t){
  const canvas=createCanvas(540,960),c=canvas.getContext('2d')
  const pal=PALETTES[cfg.palettes[i]],g=c.createRadialGradient(270,420,4,270,420,560)
  g.addColorStop(0,pal.bgRadial);g.addColorStop(1,pal.bgBottom);c.fillStyle=g;c.fillRect(0,0,540,960)
  c.strokeStyle=pal.goldMid;c.lineWidth=1
  for(const r of [186,192,218]){
    c.beginPath();c.arc(270,422,r,0,2*Math.PI);c.stroke()
  }
  gem(c,cfg.cuts[i],270,422,196,t*1.3+i,pal)
  return canvas
}
async function run(){
  const canvas=createCanvas(width,height)
  if(![...fs.readFileSync(__dirname+"/motor.cjs","utf8").matchAll(/state.template === .([a-z0-9_]+)./g)].some(m=>m[1]===cfg.template))throw Error("Modelo inválido")
  const items=cfg.demo?cfg.cuts.map(()=>({})):await Promise.all(cfg.photos.map(async f=>({type:'image',element:await loadImage(fs.readFileSync(path.resolve(path.dirname(file),f)))})))
  if(!items.length)throw Error('Faltam fotos')
  if(cfg.logo){const logo=await loadImage(fs.readFileSync(path.resolve(path.dirname(file),cfg.logo)));cfg.customLogoImg=logo}
  const render=setup(canvas.getContext('2d'),{...cfg,width:1080,height:1920,resScale:width/1080,mediaItems:items})
  for(let f=0;f<fps*cfg.duration;f++){
    const t=f/fps
    if(cfg.demo){
      const i=Math.floor(t*items.length/cfg.duration)
      for(const j of [i,(i+1)%items.length])items[j].element=sample(j,t)
    }
    render(t)
    if(!process.stdout.write(canvas.toBuffer('image/png')))await require('events').once(process.stdout,'drain')
  }
}
run().catch(e=>{console.error(e);process.exitCode=1})
