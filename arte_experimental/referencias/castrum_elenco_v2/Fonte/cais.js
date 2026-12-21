const fs=require('fs'), z=Buffer.alloc(640*360*3)
let seed=1203,rand=n=>Math.floor((seed=seed*16807%2147483647)/2147483647*n)
function rect(c,x,y,w,h){for(let j=y;j<y+h;j++)for(let i=x;i<x+w;i++)if(i>=0&&j>=0&&i<640&&j<360)z.writeUIntBE(c,(j*640+i)*3,3)}
for(let [i,c] of [0x343254,0x544365,0x764f6e,0x9c5a70,0xbd6970,0xd77c70,0xf19675,0xffbb83].entries())rect(c,0,i*26,640,26)
for(let i=0;i<120;i++)rect([0xa95d70,0xd47873,0xe39179,0x714362][rand(4)],rand(640),56+rand(132),5+rand(66),1+rand(3))
function dome(c,x,y,r){for(let i=0;i<=r;i++){let w=Math.floor(Math.sqrt(r*r-i*i));rect(c,x-w,y-i,w*2,1)}}
dome(0xffe2a0,369,172,26);rect(0xffe2a0,343,172,52,30)
for(let i=0;i<640;i++){let h=Math.floor(15+Math.sin(i/64)*10+Math.cos(i/17)*4+rand(3));rect(0x944d64,i,205-h,1,h)}
for(let i=0;i<40;i++){let x=420+rand(212),y=142+rand(50);rect(0x533452,x,y,23,205-y);dome(0x533452,x+11,y,11)}
function church(x,y,w){
rect(0x3a2b49,x-w,y,w*2,206-y);rect(0x753e53,x-w,y,8,206-y);dome(0x392944,x,y,w)
rect(0x31273e,x-1,y-w-14,3,16);rect(0x31273e,x-6,y-w-10,13,2)
rect(0x201f37,x-w-3,y,w*2+6,4)
for(let i=x-w+4;i<x+w-4;i+=9){rect(0x191930,i,y+13,5,17);dome(0x191930,i+2,y+13,2);rect(0xf9a25d,i,y+15,2,12)}
}
church(538,100,42);church(597,137,19);church(473,145,24);church(536,164,32)
rect(0x473451,0,205,640,90)
for(let i=0;i<860;i++)rect([0x645273,0x866078,0x332a47][rand(3)],rand(640),205+rand(90),rand(22),1)
for(let i=0;i<140;i++)rect([0xffaf69,0xe07162][rand(2)],359+rand(60)-rand(60),205+rand(77),rand(18),1)
for(let i=0;i<4;i++){let x=[24,92,140,606][i];rect(0x1b192d,x,0,34,290);rect(0x32273b,x+26,0,8,290);rect(0x19172b,x-6,65,46,12);rect(0x19172b,x-5,263,45,25)}
rect(0x171525,0,288,640,72)
for(let y=288;y<360;y+=14)for(let x=-rand(40);x<640;){let w=27+rand(32);rect([0x39293b,0x302539,0x282236][rand(3)],x,y,w,12);rect(y==288?0xf1ad74:0x553749,x,y,w,2);x+=w+2}
fs.writeFileSync('art/cais.rgb',z)
