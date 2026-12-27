const {createCanvas,GlobalFonts}=require('@napi-rs/canvas'),fs=require('node:fs')
for(const [f,fam] of [['Cinzel-500-latin.woff2','Cinzel'],['CormorantGaramond-400-latin.woff2','Cormorant Garamond'],['PlusJakartaSans-400-latin.woff2','Plus Jakarta Sans']])if(!GlobalFonts.registerFromPath(__dirname+'/assets/fonts/'+f,fam))throw Error('Fonte nao registrou: '+f)
const {setup}=require('./motor.cjs')
const templates=[...fs.readFileSync(__dirname+'/motor.cjs','utf8').matchAll(/state.template === '([a-z0-9_]+)'/g)].map(m=>m[1])
const mediaItems=['#157891','#343434','#672332','#ccb182'].map(color=>{
 const element=createCanvas(210,320),c=element.getContext('2d')
 c.fillStyle=color;c.fillRect(0,0,210,320);return {element,type:'image'}
})
for(const template of new Set(templates)){
 const c=createCanvas(270,480),render=setup(c.getContext('2d'),{template,mediaItems,resScale:.25,title:'Teste',angleLabels:['A','B','C','D'],activeSymbols:['cristal_lapidado']})
 try{for(const t of [0,1.6,4,6.9])render(t);console.log(template,'ok')}catch(e){console.error(template,e.message,e.stack.split('\n')[1]);process.exitCode=1}
}
