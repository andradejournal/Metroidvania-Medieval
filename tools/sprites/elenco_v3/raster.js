const fs=require('fs')
const sources={A:[1536,1024],B:[1536,1024],C:[1774,887]}
for(let key in sources)sources[key].push(require('child_process').execFileSync('magick',['Matrizes/'+key+'.png','-depth','8','rgba:-'],{maxBuffer:12000000}))
const data=[
['Niketas','A',0,70,263,284],
['Guillaume','A',1,71,750,757],
['Theodoros','B',0,65,314,314],
['Anselmo','B',1,65,761,761],
['Eirene','B',2,62,1187,1187],
['Rurik','A',2,77,1260,1260],
['Devotano','C',0,64,176,176],
['Kenosiano','C',1,68,635,635],
['Almanasiano','C',2,71,1085,1085],
['Reanimado','C',3,69,1525,1525]]
for(let [n,key,col,h,...center] of data)for(let row=0;row<2;row++){
const [w,H,F]=sources[key],cw=w/(key=='C'?4:3)
let lo=1e4,hi=0,left=1e4,right=0
for(let j=Math.floor(H/2*row);j<Math.floor(H/2*(row+1));j++)for(let i=Math.floor(cw*col);i<cw*(col+1);i++)if(F[(j*w+i)*4+3]>150){lo=Math.min(lo,j);hi=Math.max(hi,j);left=Math.min(left,i);right=Math.max(right,i)}
console.log(n,row,left,right,lo,hi)
if(n==='Guillaume'&&!row)right=875
let sy=(hi-lo+1)/(h-2),sx=sy
if(n==='Rurik'&&!row){sx=5.86;center[0]=1270;left=996}
let pic=Array.from({length:80},()=>Array(96).fill(null))
const lum=c=>.26*c[0]+.62*c[1]+.12*c[2]
for(let y=81-h;y<79;y++)for(let x=1;x<95;x++){
let X=center[row]+(x-47.5)*sx,Y=lo+(y-81+h+.5)*sy
let weights=0,A=[0,0,0],pixels=[]
for(let i=Math.floor(X-sx*.62);i<=X+sx*.62;i++)for(let j=Math.floor(Y-sy*.62);j<=Y+sy*.62;j++){
if(j<lo||j>hi||i<left||i>right)continue
let d=((i-X)/sx)**2+((j-Y)/sy)**2
let k=(j*w+i)*4,t=F[k+3]/255*Math.exp(-d*5)
if(t<.05)continue
let rgb=[F[k],F[k+1],F[k+2]]
for(let q=0;q<3;q++)A[q]+=rgb[q]*t
weights+=t;pixels.push([rgb,t])
}
if(weights<sx*sy*.215)continue
let avg=A.map(v=>v/weights),L=lum(avg)
let peak=pixels.sort((a,b)=>b[1]*Math.abs(lum(b[0])-L)-a[1]*Math.abs(lum(a[0])-L))[0][0]
let m=lum(peak)>L?.18:.09
pic[y][x]=avg.map((v,i)=>v*(1-m)+m*peak[i])
}
const palette='100c1c 1c1325 25192c 362137 4b2b3c 66394a 80505b ac7471 dd9b81 ffc48c ffe7b5 fff6df 2d1728 4a1729 67192c 8c2031 ae2936 d44232 f46138 38212b 512c2b 71372b 91442c b4532e de7039 503032 714136 95563b b67547 de9653 f9bb64 ffdb8e 1e1c32 2b2943 393753 4a4966 626480 8389a4 abb6cc e1e6e1 2b2739 433645 63505a 876b6c b38b74 d9b890 f2d7a8 202028 323032 464036 63553c 827242 ac9659 26344c 354865 4b6381 6588a0'.split(' ').map(a=>a.match(/../g).map(v=>parseInt(v,16)))
function nearest(c){let best=1e8,out
for(let v of palette){let d=(c[0]-v[0])**2+1.35*(c[1]-v[1])**2+(c[2]-v[2])**2;if(d<best){best=d;out=v}}
return out}
const result=Buffer.alloc(96*80*4)
for(let y=0;y<80;y++)for(let x=0;x<96;x++){
let c=pic[y][x],adj=[pic[y-1]?.[x],pic[y+1]?.[x],pic[y][x-1],pic[y][x+1]].filter(Boolean)
if(!c&&!adj.length)continue
let out=palette[0]
if(c){
let L=lum(c),U=adj.reduce((s,v)=>s+lum(v),0)/(adj.length||1)
let V=L*1.09+(L-U)*.29+2
if(n=='Almanasiano'||n=='Anselmo')V+=6
if(n=="Rurik"&&x<46&&y<56&&c[0]>c[2]+9)c=[c[0]*.86,c[1]*1.13,c[2]]
out=nearest(c.map((v,i)=>V+(v-L)*1.49+(i===2?6:0)))
}
result.set([...out,255],(y*96+x)*4)
}
function px(x,y,i){result.set([...palette[i],255],4*(y*96+x))}
function line(x,y,u,v,i){let d=Math.max(1,Math.abs(x-u),Math.abs(y-v));for(let k=0;k<=d;k++)px(Math.round(x+(u-x)*k/d),Math.round(y+(v-y)*k/d),i)}
function eye(x,y){px(x-1,y,2);px(x,y,0);px(x+1,y,8);px(x,y+1,9);px(x-1,y+1,28)}
if(n=='Niketas'){
let x=row?54:59,y=row?18:20
line(x-8,y-2,x+1,y-2,29);line(x-2,y-2,x,y-2,31);eye(x,y);px(x+1,y+1,9);px(x,y+3,28)
if(!row){
for(let j=33;j<=48;j++)for(let i=62;i<=71;i++)if((i-66.5)**2/26+(j-40)**2/93<1)px(i,j,j<39?13:12)
line(67,33,67,47,29);line(67,33,69,33,30);line(70,34,70,36,29);line(69,37,67,38,29)
line(63,37,71,44,29);line(63,44,71,37,29);line(67,34,67,39,30);px(67,40,31)
line(40,53,46,57,40);line(41,53,48,58,11)
}}
if(n=='Guillaume'){eye(row?53:55,row?17:20);if(!row){line(44,12,44,33,38);line(45,12,45,33,11)}}
if(n=='Rurik'){eye(61,row?8:9);line(60,12,63,13,22);px(62,15,23)}
if(n=='Theodoros'){eye(59,22);line(58,25,57,29,46);line(53,34,53,39,30);line(51,36,55,36,30);px(53,36,10)}
if(n=='Anselmo'){eye(53,21);if(!row){line(60,30,60,34,30);line(59,31,61,31,30)}}
if(n=='Eirene'){eye(53,23);px(54,26,22);px(50,22,31)}
if(n=='Reanimado'){line(66,20,70,20,0);px(68,20,10);px(69,20,11);line(67,23,70,23,1)}
if(n=='Kenosiano'){line(48,19,53,15,46);px(54,15,11);if(!row)line(72,47,76,47,30)}
if(n=='Almanasiano'){line(54,14,56,14,0);px(56,15,31);px(57,16,30)}
let f=n+'_'+(row?'livre':'equipado')
fs.writeFileSync('art/'+f+'_D.rgba',result)
const opposite=Buffer.alloc(result.length)
for(let y=0;y<80;y++)for(let x=0;x<96;x++){
let i=4*(96*y+x)
result.copy(opposite,4*(96*y+95-x),i,i+4)
}
if(!row&&n==='Niketas')for(let j=33;j<=39;j++)for(let i=64;i<=70;i++){
let k=4*(96*j+i)
result.copy(opposite,4*(96*j+28+i-67),k,k+4)}
fs.writeFileSync('art/'+f+'_E.rgba',opposite)
}
