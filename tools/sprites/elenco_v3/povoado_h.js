// Gerador das peças do Povoado (H01–H03, Prólogo). Requer só Node.js.
// Mesmo padrão e mesmas cores de praca_p03.js (rampas do elenco e do cais V3, todas da
// paleta de raster.js), mais a rampa `folha` de vale_v.js (aprovada pelo dono).
//   casario_rural.png  640x144  povoado da Macedônia bizantina (parallax L4, repete em x):
//                               casas baixas de térreo de pedra e sobrado de taipa com
//                               enxaimel, telhado de quatro águas de telha canal e beiral
//                               largo, galeria de madeira em algumas; igrejinha de nave
//                               única com abside e campanário de empena; árvores de pomar,
//                               ciprestes, cerca de vime e meda de palha. Pé na linha 143.
// Casa da varanda da H02, em escala jogável (cores da camada jogável, luz de oeste):
//   pedra_seca.png      64x64   térreo de pedra seca, pedras irregulares e argamassa
//                               grossa; repete em x e em y
//   sobrado.png        128x144  sobrado de taipa caiada com enxaimel: esteio a cada 64,
//                               frechal no alto, viga do piso com pontas de barrote,
//                               mãos-francesas espelhadas nos dois vãos; reboco gasto
//                               com um remendo de vime; repete em x
//   beiral.png          64x28   beiral de telha canal visto de frente: três fiadas,
//                               bocas das telhas, caibros e sombra; repete em x
//   janela_rural.png    36x34   janelinha com portadas de tábua abertas e peitoril
//   porta_rural.png     44x68   porta de tábuas com cintas de ferro, ombreiras de pedra
//                               e verga de madeira
// Uso: node tools/sprites/elenco_v3/povoado_h.js
const fs = require('fs'), zip = require('zlib'), path = require('path')
const OUT = path.join(__dirname, '../../../assets/environment/povoado_h/')
fs.mkdirSync(OUT, { recursive: true })

// ------------------------------------------------------------------ paleta (rampas V3)
const RAMPAS = {
	madeira: [0x38212b, 0x503032, 0x714136, 0x95563b, 0xb67547, 0xde9653, 0xf9bb64, 0xffdb8e],
	casco: [0x2d1728, 0x38212b, 0x512c2b, 0x71372b, 0x91442c, 0xb4532e, 0xde7039],
	pano: [0x2b2739, 0x433645, 0x63505a, 0x876b6c, 0xb38b74, 0xd9b890, 0xf2d7a8],
	limo: [0x202028, 0x323032, 0x464036, 0x63553c, 0x827242, 0xac9659],
	vermelho: [0x2d1728, 0x4a1729, 0x67192c, 0x8c2031, 0xae2936, 0xd44232],
	sombra: [0x100c1c, 0x1c1325, 0x25192c, 0x362137],
	pele: [0x4b2b3c, 0x66394a, 0x80505b, 0xac7471, 0xdd9b81, 0xffc48c, 0xffe7b5],
	cantaria: [0x171525, 0x282236, 0x302539, 0x39293b, 0x553749, 0xf1ad74],
	mar: [0x281f36, 0x332a47, 0x473451, 0x645273, 0x866078],
	reflexo: [0xe07162, 0xffaf69],
	longe: [0x191930, 0x201f37, 0x31273e, 0x392944, 0x3a2b49, 0x533452, 0x753e53, 0x944d64],
	janela: [0xf9a25d],
	frio: [0x1e1c32, 0x2b2943, 0x393753, 0x4a4966, 0x626480, 0x8389a4],
	azul: [0x26344c, 0x354865, 0x4b6381, 0x6588a0],
	folha: [0x16172a, 0x1e2532, 0x283a36, 0x3a4f38, 0x56663b, 0x7c8044, 0xae9a55],
}
const RAMPA_DE = new Map()
for (const [nome, r] of Object.entries(RAMPAS)) r.forEach((c, i) => { if (!RAMPA_DE.has(c)) RAMPA_DE.set(c, [nome, i]) })
const M = RAMPAS.madeira, C = RAMPAS.casco, P = RAMPAS.pano, V = RAMPAS.vermelho, S = RAMPAS.sombra
const K = RAMPAS.cantaria, F = RAMPAS.longe, JAN = RAMPAS.janela[0], FR = RAMPAS.frio, AZ = RAMPAS.azul, PE = RAMPAS.pele
const FO = RAMPAS.folha, L = RAMPAS.limo

// ------------------------------------------------------------------ tela (igual à da P01)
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
	z.rect = (c, x, y, rw, rh) => { for (let j = y; j < y + rh; j++) for (let i = x; i < x + rw; i++) z.px(c, i, j) }
	z.line = (c, x0, y0, x1, y1) => {
		const n = Math.max(1, Math.abs(x1 - x0), Math.abs(y1 - y0))
		for (let k = 0; k <= n; k++) z.px(c, x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n)
	}
	// Contorno colorido: pixel opaco com vizinho transparente vira o tom 0 da própria rampa.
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


// ------------------------------------------------------------------ casario rural
// Camada L4 (parallax), como as fachadas da P03: um degrau mais claro e frio que a camada
// jogável. Luz baixa de oeste (quinas e beirais claros à esquerda). Repete em x: o desenho
// dá a volta na borda (px em módulo 640).
{
	const W = 640, H = 144, z = canvas(W, H); seed = 1071
	const BASE = H - 1
	const px0 = z.px
	z.px = (c, x, y) => px0(c, ((Math.round(x) % W) + W) % W, y)

	// Pedra seca do térreo: blocos irregulares de 3–6 px com junta escura.
	const pedra = (x0, y0, w, h) => {
		z.rect(P[1], x0, y0, w, h)
		for (let y = y0; y < y0 + h; y += 4) {
			let x = x0 - rand(4)
			while (x < x0 + w) {
				const bw = 3 + rand(4), a = Math.max(x, x0), b = Math.min(x + bw, x0 + w)
				if (b > a) {
					const tom = [P[3], P[2], P[2], P[2]][rand(4)]
					z.rect(tom, a, y, b - a, Math.min(3, y0 + h - y))
				}
				x += bw + 1
			}
		}
		z.rect(P[4], x0, y0, 1, h)                                          // quina ao sol
	}
	// Telhado de quatro águas, telha canal: canais a cada 3 px, fiadas, beiral claro.
	const telhado = (x0, w, top, ov = 4) => {
		const rh = Math.max(5, Math.round(w / 8))
		for (let r = 0; r < rh; r++) {
			const y = top - rh + r, ins = Math.round((rh - 1 - r) * 1.6)
			const a = x0 - ov + ins, b = x0 + w + ov - ins
			for (let x = a; x < b; x++) {
				const k = (x - x0 + 30) % 3
				let c = k === 0 ? C[2] : (k === 1 ? C[4] : C[3])
				if (r === 0) c = C[4]                                           // cumeeira
				if (x - a < 2) c = C[5]                                         // espigão ao sol
				if (b - x <= 2) c = C[2]
				z.px(c, x, y)
			}
		}
		z.rect(C[5], x0 - ov, top - 1, w + 2 * ov, 1)                       // beiral
		z.rect(C[1], x0 - ov + 1, top, w + 2 * ov - 2, 1)
		z.rect(S[3], x0, top + 1, w, 2)                                     // sombra no muro
	}
	const janela = (x, y, acesa) => {
		z.rect(F[1], x - 1, y - 1, 6, 7)
		z.rect(acesa ? JAN : F[0], x, y, 4, 5)
		z.rect(M[2], x - 3, y, 2, 5); z.rect(M[3], x - 3, y, 1, 5)          // portada aberta
		z.rect(F[5], x - 1, y + 6, 6, 1)                                    // peitoril
	}
	const porta = (x, y, h) => {
		z.rect(F[1], x - 1, y - 2, 9, h + 2)
		z.rect(M[1], x, y, 7, h); z.rect(M[2], x + 1, y + 1, 2, h - 1); z.rect(M[2], x + 4, y + 1, 2, h - 1)
		z.rect(F[6], x - 2, y - 3, 11, 2)                                   // verga de pedra
	}
	// Casa: térreo de pedra (gf px), sobrado de taipa com enxaimel saliente 2 px de cada lado.
	const casa = ({ x, w, h, gf = 22, galeria = false, tons = 0, acesa = false, chamine = false }) => {
		const top = BASE - h, reb = [[P[4], P[5], P[3]], [F[7], P[4], F[6]], [P[5], P[6], P[4]]][tons]
		pedra(x, BASE - gf, w, gf + 1)
		porta(x + 6 + rand(Math.max(1, w - 22)), BASE - 13, 14)
		if (h > gf + 8) {
			const sx = x - 2, sw = w + 4, sy = top, sh = h - gf
			z.rect(reb[0], sx, sy, sw, sh)
			z.rect(reb[1], sx, sy, 2, sh); z.rect(reb[2], sx + sw - 2, sy, 2, sh)
			for (let k = 0; k * 3 < sw; k++) z.px(M[1], sx + k * 3 + 1, sy + sh)     // pontas dos barrotes
			z.rect(M[2], sx, sy + sh - 2, sw, 2); z.rect(M[3], sx, sy + sh - 2, sw, 1) // frechal
			for (let xx = sx; xx < sx + sw; xx += 12) z.rect(M[2], xx, sy, 1, sh - 2)  // esteios
			z.rect(M[2], sx + sw - 1, sy, 1, sh - 2)
			z.line(M[2], sx + 1, sy + sh - 3, sx + 10, sy + 2)                         // mãos-francesas
			z.line(M[2], sx + sw - 2, sy + sh - 3, sx + sw - 11, sy + 2)
			for (let xx = sx + 16; xx + 8 < sx + sw; xx += 18) janela(xx, sy + 5, acesa && xx < sx + 30)
			if (galeria) {                                                              // galeria de madeira
				const gy = sy + sh - 3, gx0 = sx + sw - 30
				z.rect(S[2], gx0, sy + 2, 28, sh - 5)
				z.rect(M[2], gx0, gy - 1, 30, 2); z.rect(M[3], gx0, gy - 1, 30, 1)
				for (let xx = gx0 + 1; xx < gx0 + 30; xx += 2) z.rect(M[1], xx, gy - 7, 1, 6)
				z.rect(M[3], gx0, gy - 8, 30, 1)
				for (const xx of [gx0, gx0 + 14, gx0 + 29]) z.rect(M[2], xx, sy, 1, gy - sy)
				z.rect(P[5], gx0 + 4, gy - 6, 6, 4); z.rect(V[3], gx0 + 18, gy - 6, 5, 5) // pano no parapeito
			}
		} else {
			for (let xx = x + 16; xx + 8 < x + w; xx += 20) janela(xx, BASE - gf + 6, acesa)
		}
		if (chamine) { z.rect(F[5], x + w - 14, top - 12, 4, 8); z.rect(F[6], x + w - 14, top - 12, 1, 8); z.rect(F[2], x + w - 15, top - 13, 6, 1) }
		telhado(h > gf + 8 ? x - 2 : x, h > gf + 8 ? w + 4 : w, top)
	}
	// Árvore de pomar (copa de discos, luz de oeste) e cipreste.
	const arvore = (cx, r, tronco = 12) => {
		const cy = BASE - tronco - r
		z.rect(M[1], cx - 1, cy, 3, tronco + r); z.rect(M[2], cx - 1, cy + r, 1, tronco)
		const discos = [[0, 0, r], [-r * 0.6, r * 0.25, r * 0.7], [r * 0.6, r * 0.3, r * 0.65], [-r * 0.2, -r * 0.5, r * 0.6]]
		for (const [dx, dy, rr] of discos) for (let y = -rr; y <= rr; y++) for (let x = -rr; x <= rr; x++) {
			if (x * x + y * y > rr * rr) continue
			const l = (-x - y) / rr                                              // luz de cima e de oeste
			const c = l > 0.8 ? FO[4] : l > 0.1 ? FO[3] : l > -0.6 ? FO[2] : FO[1]
			z.px(c, cx + dx + x, cy + dy + y)
		}
		for (let k = 0; k < r; k++) z.px(FO[5], cx - r * 0.5 + rand(r), cy - r * 0.6 + rand(r))   // brilhos
	}
	const cipreste = (cx, h) => {
		for (let y = 0; y < h; y++) {
			const t = y / h, hw = Math.round(1 + 4 * Math.sin(Math.min(1, t * 1.3) * Math.PI * 0.5) * (t < 0.85 ? 1 : (1 - t) * 6.6))
			for (let x = -hw; x <= hw; x++) z.px(x < -hw / 3 ? FO[2] : (x + y) % 5 === 0 ? FO[0] : FO[1], cx + x, BASE - h + y)
		}
	}
	const meda = (cx) => {                                                    // meda de palha com mastro
		z.rect(M[2], cx, BASE - 30, 1, 30)
		for (let y = 0; y < 22; y++) {
			const hw = Math.round(2 + Math.sqrt(y) * 2.2)
			for (let x = -hw; x <= hw; x++) z.px(x < -hw / 2 ? L[4] : (y + x * 2) % 6 === 0 ? L[2] : L[3], cx + x, BASE - 22 + y)
		}
	}
	const cerca = (x0, x1) => {                                               // cerca de vime
		for (let x = x0; x < x1; x += 5) z.rect(M[1], x, BASE - 9, 1, 9)
		for (let x = x0; x < x1; x++) { z.px(M[2], x, BASE - 7 + (x % 2)); z.px(M[2], x, BASE - 4 + ((x + 1) % 2)) }
	}
	const muroSeco = (x0, x1, h = 8) => { pedra(x0, BASE - h, x1 - x0, h + 1); z.rect(P[3], x0, BASE - h, x1 - x0, 1) }

	// Igrejinha: nave de pedra com telhado de duas águas, abside a leste, campanário de empena.
	const igreja = (x0) => {
		const w = 78, h = 44, top = BASE - h
		arvore(x0 + w + 6, 11)
		pedra(x0 + w - 2, BASE - 30, 16, 31)                                   // abside
		for (let k = 0; k < 6; k++) { z.rect(C[3], x0 + w - 2 + k, BASE - 31 - k, 16 - 2 * k, 1); z.px(C[4], x0 + w - 2 + k, BASE - 31 - k) }
		z.rect(JAN, x0 + w + 5, BASE - 22, 2, 5)
		pedra(x0, top, w, h + 1)
		for (let y = top + 6; y < BASE; y += 9) z.rect(C[3], x0, y, w, 1)      // fiadas de tijolo (cloisonné)
		const meio = x0 + w / 2, alt = 14
		for (let x = x0 - 3; x < x0 + w + 3; x++) {
			const yy = top - Math.round(alt * (1 - Math.abs(x + 0.5 - meio) / (w / 2 + 3)))
			for (let y = yy; y < top; y++) z.px((x - x0) % 3 === 0 ? C[2] : x < meio ? C[4] : C[3], x, y)
			z.px(x < meio ? C[5] : C[4], x, yy)
		}
		z.rect(S[3], x0, top, w, 2)
		porta(x0 + 34, BASE - 16, 17)
		for (const xx of [x0 + 14, x0 + 58]) { z.rect(F[1], xx, top + 10, 3, 9); z.px(F[3], xx, top + 10); z.px(F[3], xx + 2, top + 10) }
		// campanário de empena sobre a fachada oeste: dois vãos com sinos, cruz no alto
		const bx = x0 + 2, by = top - 26
		pedra(bx, by, 18, 26); z.rect(P[3], bx, by, 18, 1)
		for (const xx of [bx + 3, bx + 10]) { z.rect(F[1], xx, by + 4, 5, 9); z.px(F[5], xx, by + 4); z.px(F[5], xx + 4, by + 4); z.rect(L[5], xx + 1, by + 8, 3, 3) }
		for (let k = 0; k < 4; k++) z.rect(C[4], bx - 1 + k, by - 1 - k, 20 - 2 * k, 1)
		z.rect(F[2], bx + 8, by - 12, 2, 8); z.rect(F[2], bx + 6, by - 10, 6, 2)
	}

	// Composição (de oeste para leste). O que passa de 640 volta na borda oeste.
	arvore(14, 13, 14)
	casa({ x: 30, w: 66, h: 56, galeria: true, tons: 0, acesa: true, chamine: true })
	cerca(96, 140); meda(118)
	casa({ x: 142, w: 46, h: 30, gf: 30, tons: 1 })
	cipreste(196, 58)
	igreja(208)
	arvore(316, 12)
	muroSeco(304, 338)
	casa({ x: 336, w: 70, h: 62, tons: 2, chamine: true })
	cerca(406, 432); arvore(420, 10, 10)
	casa({ x: 434, w: 50, h: 38, gf: 38, tons: 0, acesa: true })
	casa({ x: 492, w: 62, h: 58, galeria: true, tons: 1 })
	cipreste(562, 64); cipreste(572, 48)
	casa({ x: 582, w: 46, h: 46, tons: 2, acesa: true })
	muroSeco(628, 652)
	z.save('casario_rural.png')
}

// ------------------------------------------------------------------ casa da H02 (jogável)
// Tela com volta nas duas direções (peças que repetem).
function canvasVolta(w, h) {
	const z = canvas(w, h), px0 = z.px
	z.px = (c, x, y) => px0(c, ((Math.round(x) % w) + w) % w, ((Math.round(y) % h) + h) % h)
	return z
}

// Térreo de pedra seca: pedras arredondadas de 7–16 px em fiadas tortas, argamassa grossa.
{
	const z = canvasVolta(64, 64); seed = 2024
	z.rect(K[1], 0, 0, 64, 64)
	for (let y0 = 0; y0 < 64; y0 += 11) {
		let x = rand(8)
		while (x < 64 + 4) {
			const w = 7 + rand(10), h = 8 + rand(3), y = y0 + rand(2)
			const tom = [K[3], K[3], K[4], K[2]][rand(4)], luz = { [K[3]]: K[4], [K[4]]: P[2], [K[2]]: K[3] }[tom]
			for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) {
				const canto = (i === 0 || i === w - 1) && (j === 0 || j === h - 1)
				if (canto) continue
				let c = tom
				if (j === 0 || i === 0) c = luz                                // luz de cima e de oeste
				if (j === h - 1 || i === w - 1) c = tom === K[2] ? K[1] : K[2]
				z.px(c, x + i, y + j)
			}
			if (rand(3) === 0) z.px(K[2], x + 2 + rand(w - 4), y + 2 + rand(h - 4)) // poro
			x += w + 2
		}
	}
	z.save('pedra_seca.png')
}

// Sobrado de taipa caiada com enxaimel. Período 128: esteios em x 0 e 64, mãos-francesas
// espelhadas nos dois vãos; reboco mais escuro sob o beiral e um remendo onde aparece o vime.
{
	const W = 128, H = 144, z = canvasVolta(W, H); seed = 1054
	const TOPO = 7, PISO_V = H - 10
	for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
		let c = y < TOPO + 10 ? (y < TOPO + 4 || rand(3) ? P[2] : P[3]) : (rand(45) ? P[3] : P[2])
		if (y > TOPO + 10 && rand(140) === 0) c = P[4]
		z.px(c, x, y)
	}
	for (let k = 0; k < 10; k++) z.rect(P[2], 8 + rand(110), 20 + rand(100), 2 + rand(5), 1)   // manchas
	// remendo de vime: contorno irregular, reboco quebrado na borda
	const RX = 84, RY = 92
	for (let j = 0; j < 14; j++) for (let i = 0; i < 18; i++) {
		const d = Math.hypot((i - 9) / 9, (j - 7) / 7) + (rand(5) - 2) * 0.06
		if (d > 1.05) continue
		z.px(d > 0.85 ? P[1] : ((j % 3 === 0) || ((i + j) % 4 === 0) ? M[2] : M[1]), RX + i, RY + j)
	}
	z.rect(P[2], 6, TOPO, W, 3)                                                    // sombra do beiral
	for (const x0 of [0, 64]) {
		z.rect(M[2], x0, 0, 6, H); z.rect(M[3], x0, 0, 1, H); z.rect(M[1], x0 + 5, 0, 1, H)
		for (let y = 12 + rand(10); y < H - 12; y += 29) z.px(M[1], x0 + 2 + rand(2), y)
	}
	z.rect(M[2], 0, 0, W, TOPO); z.rect(M[3], 0, 0, W, 1); z.rect(M[1], 0, TOPO - 1, W, 1)
	z.rect(M[2], 0, PISO_V, W, 6); z.rect(M[3], 0, PISO_V, W, 1); z.rect(M[1], 0, PISO_V + 5, W, 1)
	for (let x = 4; x < W; x += 16) { z.rect(M[2], x, PISO_V + 6, 6, 4); z.rect(M[3], x, PISO_V + 6, 1, 4); z.rect(M[0], x, PISO_V + 9, 6, 1) }
	// mãos-francesas (4 px): sobe para leste no 1º vão, para oeste no 2º
	const mao = (xa, xb) => {
		const s = Math.sign(xb - xa)
		for (let k = 0; k < 4; k++) z.line([M[1], M[3], M[2], M[1]][k], xa + s * k, PISO_V - 1, xb + s * k, TOPO)
	}
	mao(6, 46); mao(122, 82)
	z.save('sobrado.png')
}

// Beiral de telha canal de frente: três fiadas de canais, bocas escuras, caibros embaixo.
{
	const W = 64, H = 28, z = canvasVolta(W, H)
	for (let f = 0; f < 3; f++) {
		const y0 = f * 6
		for (let x = 0; x < W; x++) {
			const k = x % 8
			const c = k < 4 ? (k === 0 ? C[5] : k === 3 ? C[3] : C[4]) : (k === 4 ? C[2] : C[3])
			z.rect(c, x, y0, 1, 7)
		}
		for (let x = 0; x < W; x += 8) z.rect(C[2], x + 4, y0 + 5, 4, 2)           // sobreposição
	}
	for (let x = 0; x < W; x += 8) {                                              // bocas das telhas
		z.rect(C[1], x + 1, 18, 3, 2); z.px(C[5], x, 18); z.rect(C[3], x + 4, 18, 4, 1)
	}
	z.rect(C[1], 0, 20, W, 1)
	z.rect(S[2], 0, 21, W, 7)                                                     // vão sob o beiral
	for (let x = 2; x < W; x += 16) { z.rect(M[2], x, 21, 4, 5); z.rect(M[3], x, 21, 1, 5); z.rect(M[0], x, 25, 4, 1) } // caibros
	z.rect(M[2], 0, 26, W, 2); z.rect(M[3], 0, 26, W, 1)                            // frechal
	z.save('beiral.png')
}

// Janelinha com portadas de tábua abertas.
{
	const z = canvas(36, 34)
	const portada = (x0) => {
		z.rect(M[2], x0, 3, 8, 24)
		for (const x of [x0 + 2, x0 + 5]) z.rect(M[1], x, 3, 1, 24)
		z.rect(M[3], x0, 3, 1, 24)
		for (const y of [7, 21]) z.rect(FR[2], x0, y, 8, 1)
	}
	portada(0); portada(28)
	z.rect(M[1], 8, 2, 20, 26)                                                    // marco
	z.rect(M[3], 8, 2, 20, 1)
	z.rect(S[1], 10, 4, 16, 22)
	z.rect(S[2], 10, 4, 16, 3); z.rect(V[1], 12, 20, 12, 6); z.rect(JAN, 21, 9, 2, 3) // dentro: pano e lamparina
	z.rect(M[2], 17, 4, 2, 22)                                                    // pinázio
	z.rect(K[4], 6, 28, 24, 3); z.rect(K[5], 6, 28, 24, 1); z.rect(K[2], 7, 31, 22, 2) // peitoril de pedra
	z.selout()
	z.save('janela_rural.png')
}

// Porta de tábuas com cintas de ferro, ombreiras de pedra e verga de madeira.
{
	const z = canvas(44, 68)
	for (const x of [0, 36]) for (let y = 8; y < 68; y += 12) {
		z.rect(K[3], x, y, 8, 11); z.rect(K[4], x, y, 8, 1); z.rect(K[4], x, y, 1, 11); z.rect(K[2], x, y + 10, 8, 1)
	}
	z.rect(M[2], 0, 0, 44, 8); z.rect(M[3], 0, 0, 44, 1); z.rect(M[1], 0, 7, 44, 1)
	for (const x of [6, 22, 36]) z.px(M[1], x, 3)
	z.rect(S[1], 8, 8, 28, 60)
	for (let x = 9; x < 35; x += 6) { z.rect(M[2], x, 9, 5, 59); z.rect(M[3], x, 9, 1, 59); z.rect(M[1], x + 4, 9, 1, 59) }
	for (const y of [16, 40, 60]) { z.rect(FR[2], 9, y, 26, 2); z.rect(FR[4], 9, y, 26, 1) }
	z.rect(FR[3], 29, 34, 3, 3); z.px(FR[5], 29, 34)                              // argola
	z.selout()
	z.save('porta_rural.png')
}

// ------------------------------------------------------------------ peças da H01 (referência do Codex: referencias/chatgpt/H/)
// Trigal: manchão de trigo maduro (espigas em madeira clara, colmos em limo), luz de oeste.
{
	const W = 96, H = 30, z = canvas(W, H); seed = 2201
	z.rect(L[2], 0, H - 3, W, 3)                                                  // torrão
	for (let x = 1; x < W - 1; x += 1) {
		const alt = 14 + rand(10) + Math.round(3 * Math.sin(x / 9))
		const top = H - 3 - alt
		z.rect(x % 3 ? L[4] : L[3], x, top + 4, 1, alt - 1)                                      // colmo
		z.rect(rand(3) ? M[5] : M[4], x, top, 1, 5)                               // espiga
		z.px(M[7], x, top)                                                        // ponta ao sol
	}
	for (let x = 0; x < W; x += 2) z.px(L[3], x, H - 4 - rand(4))                 // pé do trigo sombreado
	z.save('trigal.png')
}

// Horta: duas fileiras de couves, folhas redondas em três tons, terra revolvida.
{
	const W = 80, H = 22, z = canvas(W, H)
	z.rect(L[2], 0, H - 4, W, 4); z.rect(L[3], 0, H - 4, W, 1)
	for (let i = 0; i < 6; i++) {
		const x0 = 3 + i * 13, r = 6 - (i % 2)
		for (let y = -r; y <= 0; y++) for (let x = -r; x <= r; x++) {
			if (x * x + y * y * 1.6 > r * r) continue
			const luz = x < -1 ? FO[5] : x > 2 ? FO[3] : FO[4]
			z.px(y < -r + 2 && x < 0 ? FO[6] : luz, x0 + x + r, H - 5 + y)
		}
		z.line(FO[2], x0 + 2, H - 7, x0 + r, H - 6); z.line(FO[2], x0 + r + 2, H - 6, x0 + 2 * r - 1, H - 8)
	}
	z.save('horta.png')
}

// Palheiro: meda de palha cônica em torno de uma estaca, fios horizontais e topo atado.
{
	const W = 44, H = 36, z = canvas(W, H); seed = 2207
	const cx = W / 2
	for (let y = 0; y < H; y++) {
		const t = y / (H - 1), meia = Math.max(1, Math.round((W / 2 - 2) * Math.sqrt(t * (2 - t))))
		for (let x = Math.round(cx - meia); x <= Math.round(cx + meia - 1); x++) {
			const rel = (x - (cx - meia)) / (2 * meia)
			let c = rel < 0.3 ? M[5] : rel < 0.7 ? M[4] : M[3]
			if ((y + (x >> 1)) % 4 === 0) c = rel < 0.5 ? M[4] : M[3]            // fios de palha
			z.px(c, x, y)
		}
	}
	z.rect(M[2], cx - 1, 0, 2, 5); z.rect(M[3], cx - 1, 0, 1, 5)                  // estaca
	z.rect(M[1], cx - 3, 8, 6, 1)                                                 // atilho
	z.rect(S[2], 2, H - 2, W - 4, 2)                                              // sombra no pé
	z.selout()
	z.save('palheiro.png')
}
