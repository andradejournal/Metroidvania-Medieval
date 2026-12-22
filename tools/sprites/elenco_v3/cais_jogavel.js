// Gerador das peças do cais jogável (Beta 0.1). Requer só Node.js.
// Mesmas cores e traço do cais provisório (cais.js, pacote V3), separado em
// camadas para um mundo mais largo que uma tela:
//   ceu_mar.png       640x360  céu, cidade e mar; repete na horizontal (parallax)
//   pilar.png          46x290  coluna do cais (decoração, sem colisão)
//   cantaria_topo.png 256x14   fileira de topo com a borda dourada (repete em x)
//   cantaria.png      256x56   corpo de pedra (repete em x e y)
//   escada.png         20x16   segmento de escada de madeira (repete em y)
//   oratorio.png       56x96   oratório com ícone e velas (ponto de descanso)
//   boneco.png         32x60   boneco de treino de palha
// Uso: node tools/sprites/elenco_v3/cais_jogavel.js
const fs = require('fs'), zip = require('zlib'), path = require('path')
const OUT = path.join(__dirname, '../../../assets/environment/cais_jogavel/')
fs.mkdirSync(OUT, { recursive: true })

function int(n) { let b = Buffer.alloc(4); b.writeUInt32BE(n >>> 0); return b }
function chunk(tag, content) {
	let s = Buffer.concat([Buffer.from(tag), content]), crc = -1
	for (let n of s) { crc ^= n; for (let i = 0; i < 8; i++) crc = (crc >>> 1) ^ ((crc & 1) ? 0xedb88320 : 0) }
	return Buffer.concat([int(content.length), s, int(~crc)])
}
function canvas(w, h) {
	const data = Buffer.alloc(w * h * 4)
	const c = { w, h, data, wrap: false, oy: 0 }
	c.rect = (color, x, y, rw, rh) => {
		y += c.oy
		for (let j = y; j < y + rh; j++) for (let i = x; i < x + rw; i++) {
			let X = c.wrap ? ((i % w) + w) % w : i
			if (X < 0 || j < 0 || X >= w || j >= h) continue
			data.writeUInt32BE(((color << 8) | 0xff) >>> 0, (j * w + X) * 4)
		}
	}
	c.px = (color, x, y) => c.rect(color, x, y, 1, 1)
	c.dome = (color, x, y, r) => { for (let i = 0; i <= r; i++) { let q = Math.floor(Math.sqrt(r * r - i * i)); c.rect(color, x - q, y - i, q * 2, 1) } }
	c.save = (name) => {
		let rows = []
		for (let i = 0; i < h; i++) rows.push(Buffer.from([0]), data.subarray(i * w * 4, (i + 1) * w * 4))
		fs.writeFileSync(OUT + name, Buffer.concat([Buffer.from('89504e470d0a1a0a', 'hex'),
			chunk('IHDR', Buffer.concat([int(w), int(h), Buffer.from([8, 6, 0, 0, 0])])),
			chunk('IDAT', zip.deflateSync(Buffer.concat(rows))), chunk('IEND', Buffer.alloc(0))]))
		console.log('gerado', name, w + 'x' + h)
	}
	return c
}
let seed = 1203
const rand = n => Math.floor((seed = seed * 16807 % 2147483647) / 2147483647 * n)
const TAU = Math.PI * 2

// ---------------------------------------------------------------- céu e mar
{
	const z = canvas(640, 360); z.wrap = true
	for (let [i, c] of [0x343254, 0x544365, 0x764f6e, 0x9c5a70, 0xbd6970, 0xd77c70, 0xf19675, 0xffbb83].entries()) z.rect(c, 0, i * 26, 640, 26)
	for (let i = 0; i < 120; i++) z.rect([0xa95d70, 0xd47873, 0xe39179, 0x714362][rand(4)], rand(640), 56 + rand(132), 5 + rand(66), 1 + rand(3))
	z.dome(0xffe2a0, 369, 172, 26); z.rect(0xffe2a0, 343, 172, 52, 30)
	// Colinas periódicas em 640 px para a emenda do parallax não aparecer.
	for (let i = 0; i < 640; i++) { let h = Math.floor(15 + Math.sin(i / 640 * TAU * 2) * 10 + Math.cos(i / 640 * TAU * 6) * 4 + rand(3)); z.rect(0x944d64, i, 205 - h, 1, h) }
	for (let i = 0; i < 40; i++) { let x = 420 + rand(212), y = 142 + rand(50); z.rect(0x533452, x, y, 23, 205 - y); z.dome(0x533452, x + 11, y, 11) }
	const church = (x, y, w) => {
		z.rect(0x3a2b49, x - w, y, w * 2, 206 - y); z.rect(0x753e53, x - w, y, 8, 206 - y); z.dome(0x392944, x, y, w)
		z.rect(0x31273e, x - 1, y - w - 14, 3, 16); z.rect(0x31273e, x - 6, y - w - 10, 13, 2)
		z.rect(0x201f37, x - w - 3, y, w * 2 + 6, 4)
		for (let i = x - w + 4; i < x + w - 4; i += 9) { z.rect(0x191930, i, y + 13, 5, 17); z.dome(0x191930, i + 2, y + 13, 2); z.rect(0xf9a25d, i, y + 15, 2, 12) }
	}
	church(538, 100, 42); church(597, 137, 19); church(473, 145, 24); church(536, 164, 32)
	// Mar até o fim da tela: aparece nos vãos do cais (abismo).
	z.rect(0x473451, 0, 205, 640, 155)
	for (let i = 0; i < 1500; i++) z.rect([0x645273, 0x866078, 0x332a47][rand(3)], rand(640), 205 + rand(155), rand(22), 1)
	for (let i = 0; i < 140; i++) z.rect([0xffaf69, 0xe07162][rand(2)], 359 + rand(60) - rand(60), 205 + rand(77), rand(18), 1)
	// Escurece o fundo do mar em faixas (profundidade), sem gradiente suave.
	for (let y = 300; y < 360; y++) for (let x = 0; x < 640; x++) if ((x + y) % (y < 330 ? 4 : 2) === 0) z.px(0x281f36, x, y)
	z.save('ceu_mar.png')
}

// ---------------------------------------------------------------- pilar
{
	const z = canvas(46, 290), x = 6
	z.rect(0x1b192d, x, 0, 34, 290); z.rect(0x32273b, x + 26, 0, 8, 290)
	z.rect(0x19172b, x - 6, 65, 46, 12); z.rect(0x19172b, x - 5, 263, 45, 25)
	z.save('pilar.png')
}

// ---------------------------------------------------------------- cantaria
// Pedra construída por planos (reforma 2026-12-21): cada bloco tem face, aresta de luz em cima,
// sombra embaixo, manchas em grupos de 2–5 px e, às vezes, lasca, rachadura ou mancha de umidade.
// Fiadas de alturas diferentes (14/10/12/12 + junta de 2) e blocos de larguras irregulares,
// com emenda estável em x (256) e em y (56). Só cores já usadas no cais V3.
// Usa gerador próprio (nada depois consome `rand`), então as outras peças não mudam.
function rngLocal(seedIni) {
	let t = seedIni
	return n => Math.floor((t = t * 16807 % 2147483647) / 2147483647 * n)
}
const PEDRA = { junta: 0x171525, sombra: 0x282236, base: [0x302539, 0x39293b, 0x302539], luz: 0x553749, umido: 0x323032, limo: 0x464036 }
function bloco(z, r, x, y, w, h, top, ouro) {
	const f = PEDRA.base[r(3)]
	z.rect(f, x, y, w, h)
	// manchas agrupadas (tom vizinho), longe das arestas
	for (let i = 0, n = 3 + r(4); i < n && w > 8; i++) {
		const mw = 2 + r(4), mh = 1 + r(2)
		z.rect([0x39293b, 0x282236][r(2)], x + 2 + r(Math.max(1, w - mw - 3)), y + 2 + r(Math.max(1, h - mh - 4)), mw, mh)
	}
	// sombra embaixo e à direita, luz em cima e à esquerda
	z.rect(PEDRA.sombra, x, y + h - 2, w, 2)
	z.rect(PEDRA.sombra, x + w - 1, y + 1, 1, h - 1)
	z.rect(ouro ? 0xf1ad74 : PEDRA.luz, x, y, w - 1, ouro ? 2 : 1)
	z.rect(0x39293b, x, y + (ouro ? 2 : 1), 1, h - 3)
	// lasca no canto (cor da junta), às vezes
	if (r(4) === 0 && w > 14) {
		const lx = r(2) ? x + w - 3 : x, ly = r(2) ? y : y + h - 3
		z.rect(PEDRA.junta, lx, ly, 3, 1); z.rect(PEDRA.junta, lx + (lx === x ? 0 : 1), ly + (ly === y ? 1 : -1), 2, 1)
	}
	// rachadura fina em diagonal, rara
	if (!top && r(8) === 0 && h > 10 && w > 20) {
		let cx = x + 6 + r(w - 14), cy = y + 3
		for (let k = 0; k < 6; k++) { z.px(PEDRA.junta, cx + (k >> 1), cy + k) }
	}
	// umidade: fio vertical sob a aresta de cima, raro
	if (!top && r(9) === 0 && h > 10) {
		const ux = x + 3 + r(Math.max(1, w - 6)), len = 4 + r(5)
		for (let k = 0; k < len; k++) z.px(k > len - 3 ? PEDRA.limo : PEDRA.umido, ux, y + 1 + k)
	}
}
function fiada(z, r, y, h, top, ouro) {
	z.wrap = true
	let x = r(30)
	const fim = x + z.w
	while (x < fim) {
		let w = 24 + r(36)
		if (fim - x - 2 < 56) w = fim - x - 2          // fecha a fiada sem sobra pequena
		bloco(z, r, x, y, w, h - 2, top, ouro)
		x += w + 2
	}
}
function muro(z, alturas, top) {
	const r = rngLocal(top ? 9101 : 7331)
	z.wrap = true
	z.rect(PEDRA.junta, 0, 0, z.w, z.h)
	let y = 0
	for (const h of alturas) { fiada(z, r, y, h, top, top); y += h }
}
{ const z = canvas(256, 14); muro(z, [14], true); z.save('cantaria_topo.png') }
{ const z = canvas(256, 56); muro(z, [16, 12, 14, 14], false); z.save('cantaria.png') }

// ---------------------------------------------------------------- escada
{
	const z = canvas(20, 16)
	z.rect(0x503032, 1, 0, 3, 16); z.rect(0x714136, 2, 0, 1, 16)
	z.rect(0x503032, 16, 0, 3, 16); z.rect(0x714136, 17, 0, 1, 16)
	z.rect(0x512c2b, 4, 6, 12, 3); z.rect(0x95563b, 4, 6, 12, 1); z.rect(0x38212b, 4, 9, 12, 1)
	z.save('escada.png')
}

// ---------------------------------------------------------------- oratório
{
	const z = canvas(56, 96); z.oy = 8
	// Nicho de pedra com arco.
	z.rect(0x302539, 4, 20, 48, 68); z.dome(0x302539, 28, 20, 24)
	z.rect(0x553749, 4, 20, 2, 68); z.rect(0x1b192d, 46, 20, 6, 68)
	z.rect(0x171525, 10, 24, 36, 50); z.dome(0x171525, 28, 24, 18)
	// Cruz no alto.
	z.rect(0x553749, 27, -8, 3, 10); z.rect(0x553749, 23, -5, 11, 2)
	z.rect(0xf1ad74, 28, -8, 1, 9); z.rect(0xf1ad74, 24, -5, 4, 1)
	// Ícone bizantino: Cristo Pantocrator em busto sobre fundo de ouro. Moldura de
	// madeira com filete vermelho, nimbo cruciforme, IC XC nos cantos, mão direita
	// abençoando, Evangelho na esquerda, quíton vermelho com clavo e himácio azul.
	{
		const K = {
			g: 0xde9653, G: 0xffdb8e, o: 0xb67547, e: 0x4a1729, H: 0x38212b,
			f: 0xdd9b81, s: 0xb67547, x: 0xae2936, r: 0x8c2031, d: 0x4a1729,
			b: 0x544365, B: 0x343254, l: 0x645273, W: 0x38212b, R: 0xae2936,
		}
		const icon = [
			'gegeeggggggggggegeee',
			'gegegggoooooogggegeg',
			'gegeeoGGGxxGGGoegeee',
			'ggggoGGGGxxGGGGogggg',
			'gggoGGGHHHHHHGGGoggg',
			'gggoGGHHHHHHHHGGoggg',
			'ggoGGGHHffffHHGGGogg',
			'ggoxxGHfsffsfHGxxogg',
			'ggoxxGHfeffesHGxxogg',
			'ggoGGGHfffsfsHGGGogg',
			'ggoGGGHfffsfsHGGGogg',
			'gggoGGHfHHHHsHGGoggg',
			'gggoGGHHHxxHHHGGoggg',
			'ggggoGHHHHHHHHGogggg',
			'gggggoHrHHHHrHoggggg',
			'ggrrrGrrrHHrbbbbbBgg',
			'gdrrrGrffrrrlbbbbBBg',
			'gdrrrGrfffrrlbbbbbBg',
			'gdrrrGrfffsrlbbbbbBg',
			'gdrrrGddfdrbooooobBg',
			'ddrrrGrrrrrboGGGobbB',
			'ddrrrGrrrrbboGxGobbB',
			'drrrrGrrrbbboxxxolbB',
			'drrrrGrrbbbloGxGobbB',
			'drrrrGrbbbbboGGGobbB',
			'drrrrGbbblbbooooobbB',
			'drrrGbbbbbbbbblbbbbB',
			'drrGbbbbblbbbbbbbbbB',
			'drrbbbbbbbbbblbbbbbB',
			'drBbbbbbbbbbbbbbbbbB',
		]
		const ix = 16, iy = 18
		z.rect(K.W, ix, iy, 24, 34); z.rect(K.R, ix + 1, iy + 1, 22, 32)
		icon.forEach((row, j) => {
			if (row.length !== 20) throw new Error('linha do ícone ' + j + ' com ' + row.length)
			for (let i = 0; i < 20; i++) z.px(K[row[i]], ix + 2 + i, iy + 2 + j)
		})
		z.rect(0x1b192d, ix + 1, iy + 34, 22, 1)   // sombra do painel no nicho
	}
	// Mesa do altar com toalha.
	z.rect(0x39293b, 8, 60, 40, 28); z.rect(0x553749, 8, 60, 40, 2)
	z.rect(0xd9b890, 10, 62, 36, 6); z.rect(0xb38b74, 10, 67, 36, 1); z.rect(0xae2936, 26, 62, 4, 10)
	// Lamparina de vidro vermelho diante do ícone.
	z.rect(0x8c2031, 26, 55, 4, 5); z.rect(0xae2936, 27, 55, 2, 4); z.rect(0xb67547, 25, 54, 6, 1)
	z.px(0xf9bb64, 28, 52); z.px(0xffe7b5, 28, 53)
	// Velas.
	for (let x of [12, 41]) {
		z.rect(0xf2d7a8, x, 50, 3, 10); z.rect(0xd9b890, x + 2, 50, 1, 10)
		z.rect(0xf9bb64, x + 1, 46, 1, 4); z.px(0xffe7b5, x + 1, 47)
	}
	z.save('oratorio.png')
}

// ---------------------------------------------------------------- boneco de treino
{
	const z = canvas(32, 60)
	z.rect(0x38212b, 14, 20, 4, 40); z.rect(0x714136, 15, 20, 1, 40)    // poste
	z.rect(0x503032, 2, 26, 28, 3); z.rect(0x95563b, 2, 26, 28, 1)      // travessa
	z.rect(0x95563b, 7, 22, 18, 26); z.rect(0xb67547, 8, 22, 14, 26)     // saco de palha
	z.rect(0xde9653, 9, 24, 3, 22); z.rect(0x71372b, 22, 22, 3, 26)
	for (let y of [28, 38]) { z.rect(0x512c2b, 7, y, 18, 2) }            // amarras
	z.dome(0xb67547, 16, 16, 6); z.rect(0x95563b, 10, 14, 12, 4)         // cabeça
	z.rect(0x512c2b, 10, 15, 12, 1); z.px(0xde9653, 14, 11)
	z.rect(0x503032, 6, 56, 20, 4); z.rect(0x714136, 6, 56, 20, 1)       // base
	z.save('boneco.png')
}
