global.THREE=require('./three.min.js')
const cut=require('./cortes.js'),T=THREE,V=T.Vector3,pi=Math.PI,{cos,sin,abs,exp,max,min}=Math
const W=1080,H=1920,cam=new T.PerspectiveCamera(50,W/H,.1,200)
cam.position.z=12
cam.updateMatrixWorld()
const palette=[[235,18,49],[241,167,68],[68,53,68],[250,215,168]]
const cuts=['faceted_60','bicone_swarovski','diamond_brilliant','emerald_octagon','teardrop_briolette','rondelle_crystal'].map(s=>cut(s).attributes.position)
const clamp=x=>max(0,min(1,x))
function render(t){
 let jewels=[]
 const scene=Math.floor(t/2.5),u=t%2.5,d=t-2.5*Math.round(t/2.5),boom=exp(-((d/.24)**2)),end=clamp((15.05-t)*3)
 function gem(x,y,z,r,k,c,a,b,l,opacity){
  const geo=cuts[k],rot=new T.Quaternion().setFromEuler(new T.Euler(a,b,l)),pos=new V(x,y,z),tint=palette[c],faces=[]
  const eye=cam.position.clone().sub(pos).normalize()
  for(let j=0;j<geo.count;j+=3){
   let points=[0,1,2].map(i=>new V().fromBufferAttribute(geo,j+i).applyQuaternion(rot))
   const normal=points[1].clone().sub(points[0]).cross(points[2].clone().sub(points[0])).normalize()
   let f=normal.dot(eye)
   if(f<0)normal.negate()
   const ref=eye.clone().negate().reflect(normal)
   let h=ref.y*.55+ref.x*.32+ref.z*.15
   const streak=exp(-((h-.37)**2)*110)+.48*exp(-((h+.58)**2)*210)
   const spec=.9*streak+.3*(1-abs(f))**3+.46*max(0,ref.dot(new V(-.55,.68,.48)))**9
   let sparkle=.46+.35*sin(ref.x*7+ref.z*6)+.3*ref.y+.18*abs(f)
   const rgb=tint.map((v,i)=>Math.round(255*clamp(.03+v/255*sparkle+spec*[1,.94,.85][i])))
   const coords=points.flatMap(p=>{p.multiplyScalar(r).add(pos).project(cam);return [Math.round((1+p.x)*540),Math.round((1-p.y)*960)]})
   faces.push([points.reduce((sum,p)=>sum-p.z,0),...rgb,...coords])
  }
  const p=pos.clone().project(cam)
  jewels.push([z,Math.round(540+540*p.x),Math.round(960-960*p.y),Math.round(1235*r/(12-z)),opacity,faces.sort((a,b)=>a[0]-b[0])])
 }
 for(let side of [-1,1])for(let i=0;i<5;i++){
  let phase=(t*.26+i*.2+(side+1)*.033)%1
  let ang=phase*pi*2+t*.52+side*.6
  let z=1.75*sin(ang),y=(.32+phase*5.35)*(12-z)/12
  const lateral=scene>=6?2.94:scene===2?2.88:scene<2?2.41:2.85
  const x=side*(lateral+(scene<2?.32:.09)*cos(ang))*(12-z)/12
  let r=(.21+.32*(sin(ang)+1)/2)*(1+.56*boom)
  if(scene>=2)r*=.66
  let fade=clamp(min(phase,1-phase)*8)*(scene<6&&scene!==2?clamp((u-.88)*3.8):1)
  gem(x,y,z,r,(i+(side+1))%6,[0,1,2,0,3][i],ang+t*.5,t*1.65+i,side*ang,fade)
 }
 if(t>2.05&&t<15.48&&abs(d)<.46){
  let sign=Math.round(t/2.5)%2?1:-1
  for(let i=0;i<5;i++){
   let q=(d+(2-i)*.043)/.27
   let z=7.7-3*q*q
   gem(sign*q*2.55,.86+q*.55+i*.083,z,[.21,.43,1.06,.36,.19][i],i%2?1:0,i%2,2*q+i,2.4*q,.45*q,clamp((.46-abs(d))*10))
  }
 }
 return jewels.sort((a,b)=>a[0]-b[0])
}
for(let i=0;i<480;i++)console.log(JSON.stringify(render(i/24)))
