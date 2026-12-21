// Gerador das peças novas da P02 (Armazéns do porto de Dirráquio, Prólogo). Requer só Node.js.
// Mesmo padrão de cais_p01.js: cores do elenco e do cais V3 (rampas abaixo), fora de
// palette.py, por decisão do dono para o porto. Nenhuma cor fora das rampas é usada.
// Interior: parede do fundo um degrau mais escura e menos contrastada que o plano jogável;
// a luz entra pelas janelas altas a oeste e desce em feixes para a direita.
//   parede.png        256x168  pedra de cascalho com remendos de reboco (repete em x e y)
//   parede_base.png    64x24   fiada baixa de blocos grandes junto ao piso (repete em x)
//   forro.png          64x64   forro de tábuas escuro sob o telhado (repete em x e y)
//   tesoura.png       192x112  tesoura do telhado: linha, pernas, pendural e escoras (repete em x)
//   janela.png         40x64   fresta alta de arco pleno, sem vidro, céu do entardecer
//   feixe.png         168x340  feixe de luz filtrada, pontilhado (usar com modulate alfa;
//                              cortar a altura com region onde bate numa superfície)
//   piso.png           64x64   piso de tábuas e o vão escuro embaixo (repete em x)
//   plataforma.png     32x12   borda de patamar/mezanino: tábua e viga (repete em x)
//   esteio.png         10x16   esteio de madeira (repete em y)
//   sapata.png         14x6    sapata de pedra no pé do esteio
//   escora_e.png       32x24   mão-francesa à esquerda do esteio (a da P01 fica à direita)
//   guarda_corpo.png   32x20   guarda-corpo de ripas do mezanino (repete em x)
//   prateleira_a.png   64x60   estante com ânforas e sacos
//   prateleira_b.png   64x60   estante com rolos de pano e caixotes
//   talha.png          32x140  roldana pendurada na tesoura, corda e fardo suspenso
//   portal.png        112x136  arco pleno numa parede de ponta, luz de fora no vão
// Uso: node tools/sprites/elenco_v3/cais_p02.js
const fs = require('fs'), zip = require('zlib'), path = require('path')
const OUT = path.join(__dirname, '../../../assets/environment/cais_p02/')
fs.mkdirSync(OUT, { recursive: true })

// ------------------------------------------------------------------ paleta (rampas V3)
const RAMPAS = {
	madeira: [0x38212b, 0x503032, 0x714136, 0x95563b, 0xb67547, 0xde9653, 0xf9bb64, 0xffdb8e],
	casco: [0x2d1728, 0x38212b, 0x512c2b, 0x71372b, 0x91442c, 0xb4532e, 0xde7039],
	pano: [0x2b2739, 0x433645, 0x63505a, 0x876b6c, 0xb38b74, 0xd9b890, 0xf2d7a8],
	limo: [0x202028, 0x323032, 0x464036, 0x63553c, 0x827242, 0xac9659],
	vermelho: [0x2d1728, 0x4a1729, 0x67192c, 0x8c2031, 0xae2936, 0xd44232],
	sombra: [0x100c1c, 0x1c1325, 0x25192c, 0x362137],
	cantaria: [0x171525, 0x282236, 0x302539, 0x39293b, 0x553749, 0xf1ad74],
	longe: [0x191930, 0x201f37, 0x31273e, 0x392944, 0x3a2b49, 0x533452, 0x753e53, 0x944d64],
	janela: [0xf9a25d],
	// Faixas do céu do ceu_mar (cais_jogavel.js), do alto ao horizonte, e o sol.
	ceu: [0x343254, 0x544365, 0x764f6e, 0x9c5a70, 0xbd6970, 0xd77c70, 0xf19675, 0xffbb83, 0xffe2a0],
}
const RAMPA_DE = new Map()
for (const [nome, r] of Object.entries(RAMPAS)) r.forEach((c, i) => { if (!RAMPA_DE.has(c)) RAMPA_DE.set(c, [nome, i]) })
const M = RAMPAS.madeira, C = RAMPAS.casco, P = RAMPAS.pano, L = RAMPAS.limo, V = RAMPAS.vermelho, S = RAMPAS.sombra
const K = RAMPAS.cantaria, F = RAMPAS.longe, CEU = RAMPAS.ceu, JAN = RAMPAS.janela[0]

// ------------------------------------------------------------------ tela
function int(n) { let b = Buffer.alloc(4); b.writeUInt32BE(n >>> 0); return b }
function chunk(tag, content) {
	let s = Buffer.concat([Buffer.from(tag), content]), crc = -1
	for (let n of s) { crc ^= n; for (let i = 0; i < 8; i++) crc = (crc >>> 1) ^ ((crc & 1) ? 0xedb88320 : 0) }
	return Buffer.concat([int(content.length), s, int(~crc)])
}
function canvas(w, h) {
	const cor = new Array(w * h).fill(-1)
	const z = { w, h, cor }
	z.get = (x, y) => (x < 0 || y < 0 || x >= w || y >= h) ? -1 : cor[y * w + x]
	z.px = (c, x, y) => {
		x = Math.round(x); y = Math.round(y)
		if (x < 0 || y < 0 || x >= w || y >= h) return
		if (!RAMPA_DE.has(c)) throw new Error('cor fora da paleta: ' + c.toString(16))
		cor[y * w + x] = c
	}
	// Variante que dá a volta nas bordas: para peças que repetem sem emenda.
	z.pxw = (c, x, y) => z.px(c, ((Math.round(x) % w) + w) % w, ((Math.round(y) % h) + h) % h)
	z.rect = (c, x, y, rw, rh) => { for (let j = y; j < y + rh; j++) for (let i = x; i < x + rw; i++) z.px(c, i, j) }
	z.rectw = (c, x, y, rw, rh) => { for (let j = y; j < y + rh; j++) for (let i = x; i < x + rw; i++) z.pxw(c, i, j) }
	z.line = (c, x0, y0, x1, y1) => {
		const n = Math.max(1, Math.abs(x1 - x0), Math.abs(y1 - y0))
		for (let k = 0; k <= n; k++) z.px(c, x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n)
	}
	z.disk = (c, cx, cy, r) => { for (let y = -r; y <= r; y++) for (let x = -r; x <= r; x++) if (x * x + y * y <= r * r + r * 0.6) z.px(c, cx + x, cy + y) }
	z.selout = (pular = new Set()) => {
		const novo = cor.slice()
		for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
			const c = cor[y * w + x]
			if (c < 0 || pular.has(c)) continue
			if ([[1, 0], [-1, 0], [0, 1], [0, -1]].some(([dx, dy]) => z.get(x + dx, y + dy) < 0)) {
				const [nome] = RAMPA_DE.get(c)
				novo[y * w + x] = RAMPAS[nome][0]
			}
		}
		cor.splice(0, cor.length, ...novo)
	}
	z.save = (name) => {
		const rows = []
		for (let y = 0; y < h; y++) {
			const row = Buffer.alloc(1 + w * 4)
			for (let x = 0; x < w; x++) {
				const c = cor[y * w + x]
				if (c >= 0) row.writeUInt32BE(((c << 8) | 0xff) >>> 0, 1 + x * 4)
			}
			rows.push(row)
		}
		fs.writeFileSync(OUT + name, Buffer.concat([Buffer.from('89504e470d0a1a0a', 'hex'),
			chunk('IHDR', Buffer.concat([int(w), int(h), Buffer.from([8, 6, 0, 0, 0])])),
			chunk('IDAT', zip.deflateSync(Buffer.concat(rows))), chunk('IEND', Buffer.alloc(0))]))
		console.log('gerado', name, w + 'x' + h)
	}
	return z
}
let seed = 1064
const rand = n => Math.floor((seed = seed * 16807 % 2147483647) / 2147483647 * n)

// ------------------------------------------------------------------ parede do fundo
// Cascalho em fiadas de 14 px (como a cantaria do cais, mas blocos irregulares e tons do
// fundo: nada mais claro que F4). Remendos de reboco por cima, com a borda de baixo
// escura e algumas rachas. Repete em x e y: tudo é desenhado com volta nas bordas.
{
	const W = 256, H = 168, z = canvas(W, H); seed = 3101
	z.rect(K[1], 0, 0, W, H)
	for (let r = 0; r < H / 14; r++) {
		const y = r * 14
		let x = rand(24)
		const x0 = x
		while (x < x0 + W) {
			const w = 14 + rand(22), h = 11 + rand(2), dy = rand(2)
			const ww = Math.min(w, x0 + W - x - 2)
			if (ww > 3) {
				z.rectw([K[2], K[3], F[2], K[2]][rand(4)], x, y + dy, ww, h)
				z.rectw(F[4], x, y + dy, ww, 1)                                   // luz fria de cima
				z.rectw(K[1], x + ww - 1, y + dy + 1, 1, h - 1)                   // lado na sombra
				if (rand(3) === 0) z.rectw(F[3], x + 1 + rand(Math.max(1, ww - 6)), y + dy + 3 + rand(4), 3 + rand(3), 1)
			}
			x += w + 2
		}
	}
	// Remendos de reboco: restos irregulares, feitos de retalhos de 2 px, que deixam
	// pedra aparecendo nas bordas; a borda de baixo fica escura (descascado).
	for (let i = 0; i < 5; i++) {
		const cx = rand(W), cy = rand(H)
		for (let k = 0; k < 26; k++) {
			const x = cx + rand(26) - 13 + (k % 5) * 2, y = cy + rand(12) - 6, w = 4 + rand(8), h = 2 + rand(3)
			z.rectw(F[3], x, y, w, h); z.rectw(K[1], x + 1, y + h, w - 1, 1)
		}
		for (let k = 0; k < 6; k++) z.rectw(F[4], cx + rand(20) - 10, cy + rand(8) - 4, 2 + rand(4), 1)
	}
	// Rachas finas.
	for (let i = 0; i < 6; i++) {
		let x = rand(W), y = rand(H)
		for (let k = 0; k < 9 + rand(8); k++) { z.pxw(K[0], x, y); y++; if (rand(3) === 0) x += rand(3) - 1 }
	}
	z.save('parede.png')
}
{
	const W = 64, H = 24, z = canvas(W, H); seed = 3102
	z.rect(K[1], 0, 0, W, H)
	let x = -rand(12)
	while (x < W) {
		const w = 22 + rand(14)
		z.rectw(K[3], x, 2, w, 20); z.rectw(K[2], x, 14, w, 8); z.rectw(F[4], x, 2, w, 1); z.rectw(K[1], x + w - 1, 3, 1, 19)
		x += w + 2
	}
	z.rect(S[2], 0, 0, W, 1); z.rect(S[1], 0, H - 2, W, 2)
	z.save('parede_base.png')
}

// ------------------------------------------------------------------ forro e tesoura do telhado
{
	const z = canvas(64, 64); seed = 3103
	z.rect(S[2], 0, 0, 64, 64)
	for (let y = 0; y < 64; y += 8) {
		z.rect(S[0], 0, y + 7, 64, 1)
		let x = rand(20); while (x < 64) { z.rect(S[1], x, y, 1, 7); x += 20 + rand(20) }
		z.rect(S[3], 0, y, 64, 1)
	}
	for (const x of [10, 42]) { z.rect(S[0], x, 0, 6, 64); z.rect(M[0], x + 1, 0, 4, 64); z.rect(M[1], x + 1, 0, 1, 64) }   // caibros
	z.save('forro.png')
}
{
	const W = 192, H = 112, z = canvas(W, H), CX = 96, BASE = 100
	// Pernas: das pontas da linha até o topo do pendural.
	const perna = (x0, x1) => {
		for (let k = 0; k <= 96; k++) {
			const x = Math.round(x0 + (x1 - x0) * k / 96), y = Math.round(BASE - 2 - (BASE - 4) * k / 96)
			for (let e = 0; e < 7; e++) z.px(e === 0 ? M[3] : e < 3 ? M[2] : M[1], x, y + e)
		}
	}
	perna(0, CX - 3); perna(W - 1, CX + 2)
	// Pendural no meio, com a ponta talhada embaixo.
	z.rect(M[1], CX - 4, 2, 9, BASE); z.rect(M[2], CX - 3, 2, 6, BASE); z.rect(M[3], CX - 3, 2, 1, BASE)
	z.rect(M[1], CX - 5, BASE - 10, 11, 4)
	// Escoras do pé do pendural até o meio das pernas.
	for (const s of [-1, 1]) for (let k = 0; k <= 44; k++) {
		const x = CX + s * (4 + k), y = BASE - 12 - Math.round(k * 0.95)
		z.px(M[1], x, y); z.px(M[3], x, y + 1); z.px(M[2], x, y + 2); z.px(M[1], x, y + 3)
	}
	// Linha (viga de amarração): face da madeira com a luz das janelas por baixo.
	z.rect(M[1], 0, BASE, W, 12); z.rect(M[2], 0, BASE + 1, W, 8); z.rect(M[3], 0, BASE + 1, W, 1)
	z.rect(M[0], 0, BASE + 9, W, 1); z.rect(M[3], 0, BASE + 10, W, 1); z.rect(M[0], 0, BASE + 11, W, 1)
	for (const x of [24, 70, 122, 168]) z.rect(M[1], x, BASE + 2, 1, 6)       // fendas
	// Estribo de ferro no encontro do pendural com a linha.
	z.rect(L[1], CX - 6, BASE - 2, 13, 12); z.rect(L[2], CX - 5, BASE - 1, 11, 10); z.rect(L[3], CX - 5, BASE - 1, 11, 1)
	for (const x of [CX - 3, CX + 3]) z.px(L[4], x, BASE + 4)
	z.selout(new Set([M[1]]))
	z.save('tesoura.png')
}

// ------------------------------------------------------------------ janela alta
// Fresta de arco pleno com derrame fundo (a parede é grossa): a face oeste do derrame pega
// o sol que entra, a leste fica na sombra. No vão, o céu do entardecer em faixas.
{
	const W = 40, H = 64, z = canvas(W, H), cx = 20
	const arco = (x, y, r, yi) => y >= yi ? Math.abs(x + 0.5 - cx) < r : (x + 0.5 - cx) ** 2 + (y + 0.5 - yi) ** 2 < r * r
	// Aduelas em volta do derrame.
	for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
		if (!arco(x, y, 19, 19) || y > 56) continue
		const ang = Math.atan2(19 - y, x + 0.5 - cx), seg = Math.floor((ang * 180 / Math.PI + 10) / 20)
		z.px(y < 19 ? (seg % 2 ? K[3] : K[2]) : K[2], x, y)
	}
	for (let y = 0; y < 19; y++) for (let x = 0; x < W; x++) if (arco(x, y, 19, 19) && !arco(x, y, 17, 19)) z.px(K[0], x, y)
	// Derrame: de 15 px de raio até a fresta de 6.
	for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
		if (!arco(x, y, 15, 20) || y > 54) continue
		z.px(x < cx ? K[4] : K[1], x, y)
		if (x < cx && !arco(x - 2, y, 15, 20)) z.px(K[3], x, y)
	}
	for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) if (arco(x, y, 15, 20) && !arco(x, y, 14, 20) && y <= 54 && x < cx) z.px(K[5], x, y)
	// Vão com o céu.
	const faixas = [CEU[4], CEU[5], CEU[6], CEU[7], CEU[8]]
	for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
		if (!arco(x, y, 6, 22) || y > 48) continue
		const t = Math.max(0, Math.min(4, Math.floor((y - 14) / 7)))
		z.px(((x + y) % 2 === 0 && (y - 14) % 7 === 0) ? faixas[Math.max(0, t - 1)] : faixas[t], x, y)
	}
	z.rect(K[5], cx - 6, 48, 12, 1)                                             // peitoril ao sol
	// Peitoril saliente embaixo.
	z.rect(K[0], cx - 17, 54, 34, 6); z.rect(K[3], cx - 16, 55, 32, 3); z.rect(K[4], cx - 16, 55, 32, 1); z.rect(S[1], cx - 15, 60, 30, 2)
	z.save('janela.png')
}

// ------------------------------------------------------------------ feixe de luz
// Banda diagonal (desce para a direita: o sol é a oeste) em pontilhado 2x2: miolo com
// metade dos pixels, bordas com um quarto, e o pé vai rareando. Usar com modulate alfa.
{
	const W = 168, H = 340, z = canvas(W, H), INC = 0.42
	for (let y = 0; y < H; y++) {
		const x0 = 2 + y * INC, larg = 22 + y * 0.03
		for (let x = Math.floor(x0); x < x0 + larg; x++) {
			const d = Math.min(x - x0, x0 + larg - 1 - x)
			const miolo = d >= 5 && y < H - 60
			if (miolo ? (x + y) % 2 === 0 : (x % 2 === 0 && y % 2 === 0)) z.px(miolo && d >= 9 && (x + y) % 4 === 0 ? M[7] : JAN, x, y)
		}
	}
	z.save('feixe.png')
}

// ------------------------------------------------------------------ piso e patamares
{
	const z = canvas(64, 64); seed = 3104
	z.rect(M[5], 0, 0, 64, 1); z.rect(M[4], 0, 1, 64, 2); z.rect(M[1], 0, 3, 64, 1)          // tábua onde se pisa
	z.rect(M[2], 0, 4, 64, 7); z.rect(M[3], 0, 4, 64, 1); z.rect(M[0], 0, 11, 64, 1)          // viga de borda
	for (const x of [5, 37]) { z.rect(M[1], x, 4, 1, 7); z.px(M[6], x + 3, 7) }
	for (const x of [21, 53]) z.px(M[1], x, 1)
	// Vão escuro sob o piso, barrotes em corte e fundação de pedra.
	z.rect(S[1], 0, 12, 64, 52); z.rect(S[0], 0, 12, 64, 2)
	for (const x of [10, 42]) { z.rect(M[0], x, 14, 10, 9); z.rect(M[1], x + 1, 15, 8, 7); z.rect(M[2], x + 1, 15, 8, 1); z.px(M[0], x + 5, 18) }
	let x = -6; while (x < 64) { const w = 18 + rand(10); z.rect(K[1], x, 40, w, 10); z.rect(K[2], x, 41, w, 1); x += w + 2 }
	x = -14; while (x < 64) { const w = 18 + rand(10); z.rect(K[1], x, 52, w, 12); z.rect(K[2], x, 53, w, 1); x += w + 2 }
	z.rect(S[0], 0, 38, 64, 2)
	z.save('piso.png')
}
{
	const z = canvas(32, 12)
	z.rect(M[5], 0, 0, 32, 1); z.rect(M[4], 0, 1, 32, 2); z.rect(M[1], 0, 3, 32, 1)
	z.rect(M[2], 0, 4, 32, 7); z.rect(M[3], 0, 4, 32, 1); z.rect(M[0], 0, 11, 32, 1)
	for (const x of [3, 19]) { z.rect(M[1], x, 4, 1, 7); z.px(M[6], x + 3, 7) }
	for (const x of [11, 27]) z.px(M[1], x, 1)
	z.save('plataforma.png')
}
{
	const z = canvas(10, 16)
	z.rect(M[0], 0, 0, 10, 16); z.rect(M[2], 1, 0, 8, 16); z.rect(M[4], 1, 0, 1, 16); z.rect(M[3], 2, 0, 2, 16); z.rect(M[1], 7, 0, 2, 16)
	z.rect(M[1], 4, 5, 1, 4); z.px(M[1], 5, 12)                              // veios
	z.save('esteio.png')
}
{
	const z = canvas(14, 6)
	z.rect(K[0], 0, 0, 14, 6); z.rect(K[3], 1, 1, 12, 4); z.rect(K[4], 1, 1, 12, 1); z.rect(K[5], 1, 1, 1, 4); z.rect(K[1], 1, 4, 12, 1)
	z.save('sapata.png')
}
{
	const z = canvas(32, 24)
	// Mão-francesa espelhada da P01, mas com a luz ainda vindo de cima/oeste.
	for (let k = 0; k <= 26; k++) { const x = 29 - k, y = 21 - Math.round(k * 0.75); z.px(M[0], x, y + 2); z.px(M[2], x, y + 1); z.px(M[4], x, y) }
	z.rect(M[1], 28, 19, 4, 4); z.rect(M[1], 0, 0, 6, 3)
	z.save('escora_e.png')
}
{
	const z = canvas(32, 20)
	z.rect(M[0], 0, 0, 32, 5); z.rect(M[5], 0, 0, 32, 1); z.rect(M[4], 0, 1, 32, 1); z.rect(M[2], 0, 2, 32, 2)   // corrimão
	for (const x of [3, 11, 19, 27]) { z.rect(M[0], x - 1, 5, 4, 15); z.rect(M[2], x, 5, 2, 15); z.rect(M[4], x, 5, 1, 15) }
	z.rect(M[0], 0, 17, 32, 3); z.rect(M[3], 0, 17, 32, 1); z.rect(M[2], 0, 18, 32, 1)   // travessa de baixo
	z.save('guarda_corpo.png')
}

// ------------------------------------------------------------------ estantes
function estante(nome, s, itens) {
	const W = 64, H = 60, z = canvas(W, H); seed = s
	const tabuas = [18, 38, 57]
	// Travessa em X no fundo (madeira escura), montantes e tábuas.
	z.line(M[1], 4, 2, 59, 56); z.line(M[1], 59, 2, 4, 56)
	for (const y of tabuas) { z.rect(M[4], 0, y, W, 1); z.rect(M[3], 0, y + 1, W, 1); z.rect(M[1], 0, y + 2, W, 1) }
	for (const x of [0, 60]) { z.rect(M[2], x, 0, 4, H); z.rect(M[4], x, 0, 1, H); z.rect(M[1], x + 3, 0, 1, H) }
	z.rect(M[3], 0, 0, 4, 1); z.rect(M[3], 60, 0, 4, 1)
	for (let i = 0; i < 3; i++) itens(z, i === 0 ? 0 : tabuas[i - 1] + 3, tabuas[i])
	z.selout(new Set([M[1]]))
	z.save(nome)
}
const anfora = (z, x, y) => {
	// Ânfora de pé, 6 x 13, boca no alto e pé fino.
	z.rect(C[3], x - 3, y - 10, 7, 7); z.rect(C[5], x - 2, y - 10, 2, 5); z.rect(C[1], x + 2, y - 9, 2, 5)
	z.rect(C[3], x - 1, y - 3, 3, 3); z.rect(C[3], x - 1, y - 13, 3, 3); z.px(C[5], x - 1, y - 13)
	z.px(C[1], x - 2, y - 12); z.px(C[1], x + 2, y - 12); z.px(C[2], x, y - 1)
}
const saco = (z, x, y, w, h) => {
	for (let j = 0; j < h; j++) {
		const r = j < 3 ? w / 2 - 3 + j : w / 2
		for (let i = -Math.floor(r); i < r; i++) z.px(i < -r + 2 ? P[5] : i > r - 3 ? P[3] : P[4], x + i, y - h + j)
	}
	z.rect(P[2], x - 1, y - h - 2, 3, 2); z.rect(M[2], x - 2, y - h + 1, 5, 1)
}
const rolo = (z, x, y, c) => { z.disk(c[0], x, y - 4, 4); z.disk(c[1], x, y - 4, 3); z.disk(c[2], x - 1, y - 5, 1); z.px(c[0], x, y - 4) }
const caixote = (z, x, y, w, h) => {
	z.rect(M[2], x, y - h, w, h); z.rect(M[3], x, y - h, w, 1); z.rect(M[4], x, y - h, 1, h)
	z.line(M[1], x + 1, y - 2, x + w - 2, y - h + 1); z.rect(M[1], x, y - Math.ceil(h / 2), w, 1)
}
estante('prateleira_a.png', 3201, (z, top, y) => {
	if (top === 0) { for (const x of [10, 19, 28]) anfora(z, x, y); saco(z, 46, y, 14, 12) }
	else if (y === 38) { saco(z, 14, y, 14, 13); saco(z, 27, y, 12, 10); anfora(z, 44, y); anfora(z, 52, y) }
	else { caixote(z, 6, y, 16, 12); for (const x of [30, 38]) anfora(z, x, y); saco(z, 51, y, 12, 9) }
})
estante('prateleira_b.png', 3202, (z, top, y) => {
	const panos = [[V[1], V[3], V[5]], [P[2], P[4], P[6]], [C[2], C[4], C[6]], [L[2], L[4], L[5]]]
	if (top === 0) { for (let i = 0; i < 5; i++) rolo(z, 10 + i * 9, y, panos[i % 4]); rolo(z, 14, y - 8, panos[1]); rolo(z, 23, y - 8, panos[3]) }
	else if (y === 38) { caixote(z, 6, y, 18, 14); caixote(z, 26, y, 14, 10); saco(z, 50, y, 14, 12) }
	else { for (const x of [10, 18]) anfora(z, x, y); caixote(z, 26, y, 18, 15); rolo(z, 52, y, panos[0]) }
})

// ------------------------------------------------------------------ talha
// Gancho de ferro preso à linha da tesoura, roldana de madeira com eixo de ferro, a corda
// do fardo descendo à esquerda e a ponta solta à direita, com laçada.
{
	const W = 32, H = 140, z = canvas(W, H), cx = 16
	z.rect(L[2], cx - 1, 0, 3, 6); z.rect(L[3], cx - 1, 0, 1, 6)
	z.disk(M[1], cx, 12, 7); z.disk(M[3], cx, 12, 6); z.disk(M[2], cx + 1, 13, 4); z.disk(L[2], cx, 12, 2); z.px(L[4], cx - 1, 11)
	z.rect(L[1], cx - 8, 10, 2, 6); z.rect(L[1], cx + 7, 10, 2, 6); z.rect(L[2], cx - 8, 9, 17, 2)   // braçadeira
	// Fardo de lona amarrado em cruz.
	const fy = 104
	z.rect(P[3], 2, fy, 28, 34); z.rect(P[4], 2, fy, 25, 31); z.rect(P[5], 3, fy, 22, 3); z.rect(P[5], 2, fy + 1, 2, 29)
	z.rect(M[2], 15, fy, 2, 34); z.rect(M[2], 2, fy + 16, 28, 2); z.rect(M[3], 15, fy, 1, 34); z.rect(M[3], 2, fy + 16, 28, 1)
	z.rect(P[3], cx - 9, fy - 2, 6, 3)
	z.selout(new Set())
	// Cordas (depois do contorno: 2 px, não viram contorno).
	for (let y = 12; y < 104; y++) { z.px(P[5], cx - 7, y); z.px(P[3], cx - 6, y) }
	for (let y = 12; y < 86; y++) { const x = cx + 7 + Math.round(Math.sin(y / 18) * 1); z.px(P[5], x, y); z.px(P[3], x + 1, y) }
	z.disk(P[3], cx + 8, 90, 4); z.disk(P[4], cx + 8, 90, 3)
	for (let y = 87; y <= 93; y++) for (let x = cx + 6; x <= cx + 10; x++) if ((x - cx - 8) ** 2 + (y - 90) ** 2 < 4) z.cor[y * W + x] = -1
	z.save('talha.png')
}

// ------------------------------------------------------------------ portal das pontas
// Arco pleno numa parede de fiadas de 14 px; vão de 72 x 112 com a luz de fora (o céu do
// entardecer em faixas e o lajedo da rua). Fica meio fora da sala: só a metade de dentro
// aparece, a oeste a metade direita e a leste a esquerda.
{
	const W = 112, H = 136, z = canvas(W, H); seed = 3301
	const cx = 56, r = 36, yi = 60
	z.rect(K[0], 0, 0, W, H)
	for (let y = 0; y < H; y += 14) {
		let x = -rand(20)
		while (x < W) { const w = 14 + rand(14); z.rect([K[3], K[2], K[2]][rand(3)], x, y, w, 12); z.rect(K[4], x, y, w, 1); x += w + 2 }
	}
	const dentro = (x, y) => (y >= yi && Math.abs(x + 0.5 - cx) < r) || ((x + 0.5 - cx) ** 2 + (y + 0.5 - yi) ** 2 < r * r)
	const faixas = [CEU[2], CEU[3], CEU[4], CEU[5], CEU[6], CEU[7], CEU[8]]
	for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) if (dentro(x, y)) {
		const t = Math.max(0, Math.min(6, Math.floor((y - (yi - r)) / 12)))
		const borda = (y - (yi - r)) % 12 === 0 && t > 0 && (x + y) % 2 === 0
		z.px(borda ? faixas[t - 1] : faixas[t], x, y)
	}
	// Lá fora: o lajedo da rua ao sol e a sombra do batente.
	z.rect(K[4], cx - r, H - 10, 2 * r, 10); z.rect(K[5], cx - r, H - 10, 2 * r, 1)
	for (let x = cx - r + 6; x < cx + r; x += 13) z.rect(K[3], x, H - 9, 1, 9)
	// Espessura da parede: faixa de 6 px em volta do vão (intradorso), oeste ao sol.
	for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
		if (!dentro(x, y)) continue
		const dx = x + 0.5 - cx, dy = y + 0.5 - yi, d = y < yi ? r - Math.hypot(dx, dy) : r - Math.abs(dx)
		if (d < 6) z.px(dx < 0 ? (d < 1 ? K[1] : K[4]) : (d < 1 ? K[0] : K[1]), x, y)
		if (d >= 5 && d < 6 && dx < 0) z.px(K[5], x, y)
	}
	// Aduelas.
	for (let y = 0; y <= yi; y++) for (let x = 0; x < W; x++) {
		const dx = x + 0.5 - cx, dy = y + 0.5 - yi, d = Math.hypot(dx, dy)
		if (d < r || d >= r + 11) continue
		const ang = Math.atan2(-dy, dx) * 180 / Math.PI, seg = Math.floor((ang + 6) / 12)
		const junta = ((ang + 6) % 12) < 12 / (d * 0.9)
		let c = seg % 2 ? K[3] : K[4]
		if (d >= r + 10 || junta) c = K[0]
		z.px(c, x, y)
	}
	z.rect(K[0], cx - 6, yi - r - 14, 13, 15); z.rect(K[4], cx - 5, yi - r - 13, 11, 13); z.rect(K[5], cx - 5, yi - r - 13, 11, 1)
	for (const x0 of [cx - r - 8, cx + r - 2]) { z.rect(K[0], x0, yi - 5, 10, 6); z.rect(K[4], x0, yi - 5, 10, 4); z.rect(K[5], x0, yi - 5, 10, 1) }
	z.rect(S[1], cx - r, H - 1, 2 * r, 1)
	z.save('portal.png')
}
