// Gerador dos PNGs. Requer somente Node.js.
const fs=require('fs'),zip=require('zlib')
process.chdir(__dirname)
fs.mkdirSync('art',{recursive:true})
require('./niketas');require('./elenco');require('./cais')
function int(n){let b=Buffer.alloc(4);b.writeUInt32BE(n>>>0);return b}
function chunk(tag,content){
let s=Buffer.concat([Buffer.from(tag),content]),crc=-1
for(let n of s){crc^=n;for(let i=0;i<8;i++)crc=(crc>>>1)^((crc&1)?0xedb88320:0)}
return Buffer.concat([int(content.length),s,int(~crc)])
}
function png(path,w,h,data,channels=4){
let rows=[]
for(let i=0;i<h;i++)rows.push(Buffer.from([0]),data.subarray(i*w*channels,(i+1)*w*channels))
fs.writeFileSync(path,Buffer.concat([Buffer.from('89504e470d0a1a0a','hex'),chunk('IHDR',Buffer.concat([int(w),int(h),Buffer.from([8,channels==4?6:2,0,0,0])])),chunk('IDAT',zip.deflateSync(Buffer.concat(rows))),chunk('IEND',Buffer.alloc(0))]))
}
const names=['Niketas','Guillaume','Theodoros','Anselmo','Eirene','Rurik','Devotano','Kenosiano','Almanasiano','Reanimado']
const dir='../Godot/Elenco/',prev='../Previas/'
fs.mkdirSync(prev,{recursive:true})
fs.mkdirSync(dir,{recursive:true})
const bg=fs.readFileSync('art/cais.rgb')
png(dir+'Cais.png',640,360,bg,3)
let sheet=Buffer.alloc(960*320*4)
for(let [i,n] of names.entries()){
fs.mkdirSync(dir+n,{recursive:true})
for(let [j,pose] of ['equipado_D','equipado_E','livre_D','livre_E'].entries()){
let f=n+'_'+pose,raw=fs.readFileSync('art/'+(i?f:f.replace('equipado','armado'))+'.rgba')
let tile=Buffer.alloc(96*80*4)
if(!i){for(let y=0;y<70;y++)raw.copy(tile,((10+y)*96+(j%2?4:12))*4,320*y,320*y+320)}else raw.copy(tile)
let min=80,max=0
for(let y=0;y<80;y++){
tile.copy(sheet,((80*j+y)*960+96*i)*4,y*384,(y+1)*384)
for(let x=0;x<96;x++)if(tile[(y*96+x)*4+3]){
min=Math.min(y,min);max=Math.max(y,max)
if(x==0||x==95)throw Error('Borda '+f)
}}
if(max!==79)throw Error('Base '+f)
console.log(f,80-min)
png(dir+n+'/'+f+'.png',96,80,tile)
if(j===(i<6?0:1)){
let x0=[40,99,159,216,274,335,414,476,539,605][i]-48
for(let y=0;y<80;y++)for(let x=0;x<96;x++){
let index=4*(96*y+x)
if(tile[index+3])tile.copy(bg,((208+y)*640+x0+x)*3,index,index+3)
}}
}}
png(prev+'Cais_640x360.png',640,360,bg,3)
png(prev+'Elenco_960x320.png',960,320,sheet)
