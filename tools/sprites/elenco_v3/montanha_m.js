// Gerador do kit das Montanhas da Candávia (Prólogo, salas M01–M02). Requer só Node.js.
// Mesmo padrão de vale_v.js (helpers de tela, copa e tronco copiados de lá). Cores: rampas do
// elenco e do cais V3, sem cor nova (lista aprovada pelo dono em 2026-12-21). Luz da hora azul:
// o sol já se pôs, sobra um fio laranja no horizonte a oeste; luz fria do céu vinda de cima e
// um pouco de oeste. Rocha da montanha na rampa `ferro` (cinza-azulada), separada do calcário
// quente do Vale. Salas M01 e M02: 1280x768, chão em y = 704.
//   fundo_montanha.png 640x384  céu da hora azul, serras sobrepostas com névoa (parallax 0.3)
//   serras.png         640x300  encosta próxima com pinheiros em silhueta (parallax 0.5)
//   nevoa.png          640x40   fiapos de névoa (translúcido na cena, parallax 0.6)
//   pinhal.png         640x170  linha de pinheiros e abetos atrás da trilha (parallax 0.8)
//   trilha_topo.png     64x18   trilha de terra pedregosa (topo na linha 4, repete em x)
//   rocha_corpo.png     64x56   corpo de rocha do chão (repete em x e y)
//   pinheiro.png, pinheiro_b.png, arvore_seca.png, zimbro.png, capim_ralo.png,
//   pedra_fria_a/b.png, pegadas.png, farrapo.png                     vegetação e rastros
//   M01: terracos.png 288x100 (degraus 128..416), rochedo.png 416x164 (blocos 512..672 e a
//        laje saliente 672..928, topo 544, com a rota de baixo passando por baixo)
//   M02: paredao.png 640x360 (parede da garganta ao longe, lajes em pé, repete em x), escadaria_rocha.png 288x132
//        (degraus 768..960 e a plataforma 960..1056, topo 576), portal.png 120x262 (abertura
//        em 1056..1120 para o poço da D01, soleira no nível da plataforma), lanterna_caida.png, pedregulhos.png
// Uso: node tools/sprites/elenco_v3/montanha_m.js
const fs = require('fs'), zip = require('zlib'), path = require('path')
const OUT = path.join(__dirname, '../../../assets/environment/montanha_m/')
fs.mkdirSync(OUT, { recursive: true })

// ------------------------------------------------------------------ paleta
const RAMPAS = {
	madeira: [0x38212b, 0x503032, 0x714136, 0x95563b, 0xb67547, 0xde9653, 0xf9bb64, 0xffdb8e],
	casco: [0x2d1728, 0x38212b, 0x512c2b, 0x71372b, 0x91442c, 0xb4532e, 0xde7039],
	pano: [0x2b2739, 0x433645, 0x63505a, 0x876b6c, 0xb38b74, 0xd9b890, 0xf2d7a8],
	limo: [0x202028, 0x323032, 0x464036, 0x63553c, 0x827242, 0xac9659],
	vermelho: [0x2d1728, 0x4a1729, 0x67192c, 0x8c2031, 0xae2936, 0xd44232],
	sombra: [0x100c1c, 0x1c1325, 0x25192c, 0x362137],
	longe: [0x191930, 0x201f37, 0x31273e, 0x392944, 0x3a2b49, 0x533452, 0x753e53, 0x944d64],
	ceu: [0x343254, 0x544365, 0x764f6e, 0x9c5a70, 0xbd6970, 0xd77c70, 0xf19675, 0xffbb83],
	folha: [0x16172a, 0x1e2532, 0x283a36, 0x3a4f38, 0x56663b, 0x7c8044, 0xae9a55],
	mar: [0x281f36, 0x332a47, 0x473451, 0x645273, 0x866078],
	ferro: [0x1e1c32, 0x2b2943, 0x393753, 0x4a4966, 0x626480, 0x8389a4],
	janela: [0xf9a25d],
}
const RAMPA_DE = new Map()
for (const [nome, r] of Object.entries(RAMPAS)) r.forEach((c, i) => { if (!RAMPA_DE.has(c)) RAMPA_DE.set(c, [nome, i]) })
const M = RAMPAS.madeira, C = RAMPAS.casco, P = RAMPAS.pano, L = RAMPAS.limo, V = RAMPAS.vermelho, S = RAMPAS.sombra
const F = RAMPAS.longe, CE = RAMPAS.ceu, FO = RAMPAS.folha, MA = RAMPAS.mar, FE = RAMPAS.ferro, JAN = RAMPAS.janela[0]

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
	z.clear = (x, y) => { if (x >= 0 && y >= 0 && x < w && y < h) cor[y * w + x] = -1 }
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
		for (let i = 0; i < novo.length; i++) cor[i] = novo[i]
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
// Ruído fixo por célula (não depende da ordem de desenho).
const hash = (x, y) => { const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return s - Math.floor(s) }
const TAU = Math.PI * 2
// Onda periódica em 640 px (para as faixas de parallax emendarem).
const onda = (x, termos) => termos.reduce((s, [a, k, fase]) => s + a * Math.sin(TAU * k * x / 640 + fase), 0)

// Copa de folhas: união de discos, sombreada pela normal de cada disco com luz de oeste e um
// pouco de cima. Ruído em células de 3x3 dá os tufos; a borda perde pixels para parecer
// folhagem e não bolha. `tons` vai da sombra à luz. `wrap` repete os discos a cada W em x.
function copa(z, discos, tons, opts = {}) {
	const { borda = true, wrap = 0, luz = [-0.78, -0.55], celula = 3 } = opts
	const lista = wrap ? discos.flatMap(([x, y, r]) => [[x, y, r], [x - wrap, y, r], [x + wrap, y, r]]) : discos
	// Normal da copa inteira (centro e raio do conjunto): evita que cada disco vire uma bolha.
	const gx = discos.reduce((s, d) => s + d[0], 0) / discos.length, gy = discos.reduce((s, d) => s + d[1], 0) / discos.length
	const gr = Math.max(...discos.map(([x, y, r]) => Math.hypot(x - gx, y - gy) + r))
	const { global = 0 } = opts
	for (const [cx, cy, r] of lista) {
		for (let y = Math.floor(cy - r); y <= cy + r; y++) for (let x = Math.floor(cx - r); x <= cx + r; x++) {
			if (x < 0 || x >= z.w || y < 0 || y >= z.h) continue
			const dx = x - cx, dy = y - cy, d = Math.hypot(dx, dy)
			if (d > r) continue
			const cel = hash(Math.floor(x / celula), Math.floor(y / celula))
			if (borda && d > r - 2.2 && cel < 0.35) continue
			const nx = dx / r, ny = dy / r
			const ll = -(luz[0] * nx + luz[1] * ny) * (0.35 + 0.65 * d / r)
			const lg = -(luz[0] * (x - gx) + luz[1] * (y - gy)) / gr * 1.3
			let l = ll * (1 - global) + lg * global + (cel - 0.5) * 0.5
			const i = Math.max(0, Math.min(tons.length - 1, Math.floor((l + 0.75) / 1.6 * tons.length)))
			z.px(tons[i], x, y)
		}
	}
}

// Tronco que afina para cima, com galhos. Luz na face de oeste.
function tronco(z, x0, base, topo, larg) {
	for (let y = topo; y <= base; y++) {
		const t = (y - topo) / (base - topo)
		let w = Math.round(larg * (0.55 + 0.45 * t) + (t > 0.85 ? (t - 0.85) * 40 : 0))
		const x = Math.round(x0 - w / 2 + Math.sin(y / 23) * 2)
		z.rect(C[2], x, y, w, 1); z.rect(C[3], x, y, Math.max(1, Math.round(w / 3)), 1); z.px(M[4], x, y)
		z.rect(C[1], x + w - Math.max(1, Math.round(w / 4)), y, Math.max(1, Math.round(w / 4)), 1)
		if (hash(x0, y) < 0.18) z.px(C[1], x + 1 + Math.floor(hash(y, x0) * (w - 2)), y)
	}
}

// Tufo de capim ralo (3 a 5 folhas finas).
function tufo(z, x, y, alt, tons = [L[2], L[3], FO[3]]) {
	const n = 3 + rand(3)
	for (let k = 0; k < n; k++) {
		const dx = k - Math.floor(n / 2), h = alt - Math.abs(dx) - rand(2)
		for (let j = 0; j < h; j++) z.px(j < 1 ? tons[0] : (j > h - 2 && dx <= 0 ? tons[2] : tons[1]), x + dx + Math.round(dx * j / (h + 1) * 0.6), y - j)
	}
}

// Rocha natural (rampa ferro): facetas irregulares (células de Voronoi em grade de 44x26 px com
// sorteio fixo), cada faceta inclinada para a luz fria de cima/oeste; arestas escuras entre as
// facetas, o topo claro e o pé escurecendo. `topo(x)` = linha do topo (undefined = vazio).
// `tons` = [aresta, sombra, meio, luz, topo1, topo2].
// `cel` = {gx, gy, sx, sy}: tamanho da célula e peso da distância em x/y (padrão: lajes deitadas;
// o paredão usa lajes em pé). O pé escurece faceta a faceta (sem pontilhado).
function rocha(z, x0, y0, w, h, topo, s = 1, tons = [FE[0], FE[1], FE[2], FE[3], FE[4], FE[5]], cel = {}) {
	const G = cel.gy || 26, GX = cel.gx || 44, SX = cel.sx || 0.55, SY = cel.sy || 1
	const ponto = (cx, cy) => [cx * GX + hash(cx + s, cy) * GX, cy * G + hash(cx, cy + s) * G]
	for (let x = 0; x < w; x++) {
		const t = topo(x); if (t === undefined) continue
		for (let y = Math.max(0, Math.round(t)); y < h; y++) {
			const X = x0 + x, Y = y0 + y, gx = Math.floor(X / GX), gy = Math.floor(Y / G)
			let d1 = 1e9, d2 = 1e9, best = null
			for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) {
				const [px, py] = ponto(gx + a, gy + b), d = Math.hypot((X - px) * SX, (Y - py) * SY)
				if (d < d1) { d2 = d1; d1 = d; best = [px, py, gx + a, gy + b] } else if (d < d2) d2 = d
			}
			const [px, py, cx, cy] = best
			const inc = hash(cx * 3 + s, cy * 5)                                  // inclinação da faceta
			let l = -((X - px) * 0.3 + (Y - py) * 0.9) / G + (inc - 0.5) * 1.1
			let c = l < -0.45 ? tons[1] : l < 0.2 ? tons[2] : tons[3]
			if (d2 - d1 < 1.3) c = tons[0]
			else if (d2 - d1 < 2.4 && l > 0) c = tons[Math.min(4, tons.indexOf(c) + 1)]
			const d = y - t
			if (d < 1) c = tons[5]
			else if (d < 3) c = tons[4]
			const fundo = (py - y0 - t) / Math.max(30, h - t)                       // pela faceta, não pelo pixel
			if (d >= 3 && fundo > 0.5 + hash(cx, cy + 7) * 0.25) c = tons[Math.max(0, tons.indexOf(c) - 1)]
			z.px(c, X, Y)
		}
		if (hash((x0 + x) >> 3, t) < 0.35) { z.px(FO[3], x0 + x, y0 + t); if (hash(x0 + x, 3) < 0.5) z.px(FO[2], x0 + x, y0 + t + 1) }
	}
}

// Pinheiro: andares de galhos caídos, luz fria a oeste e nas pontas. `tons`: sombra, meio, luz, ponta.
function pinheiro(z, cx, base, h, larg, tons = [FO[0], FO[1], FO[2], FE[3]], tronco = true) {
	if (tronco) { z.rect(C[1], cx - 1, base - Math.round(h * 0.25), 3, Math.round(h * 0.25)); z.px(C[2], cx - 1, base - 3) }
	const andares = Math.max(3, Math.round(h / 16))
	for (let a = 0; a < andares; a++) {
		const y0 = base - h + Math.round(a * (h * 0.85) / andares), th = Math.round(h * 0.85 / andares) + 6
		const wa = 2 + larg * (a + 1) / andares
		for (let j = 0; j < th; j++) {
			const hw = Math.round(wa * (j + 1) / th + (j === th - 1 ? 1 : 0))
			for (let i = -hw; i <= hw; i++) {
				if (Math.abs(i) === hw && hash(cx + i, y0 + j) < 0.45) continue
				const u = (i + hw) / (2 * hw + 1)
				let c = u < 0.2 ? tons[2] : u < 0.65 ? tons[1] : tons[0]
				if (j >= th - 2 && hash(cx + i, y0) < 0.4) c = tons[0]
				if (u < 0.12 && hash(cx + i, y0 + j) < 0.3) c = tons[3]
				z.px(c, cx + i, y0 + j)
			}
		}
	}
}

// Pedra fria solta.
function pedraFria(z, x, y, w, h) {
	for (let j = 0; j < h; j++) {
		const t = j / h, ww = Math.round(w * Math.sqrt(1 - (1 - t) ** 2 * 0.7)), xx = x + Math.round((w - ww) / 2)
		for (let i = 0; i < ww; i++) {
			const u = i / ww
			let c = FE[3]
			if (j < 2 || (u < 0.25 && j < h - 2)) c = FE[4]
			if (j === 0 && u < 0.6) c = FE[5]
			if (u > 0.7 || j > h - 3) c = FE[2]
			z.px(c, xx + i, y + j)
		}
	}
}

// ------------------------------------------------------------------ fundos
{
	const W = 640, H = 384, z = canvas(W, H); seed = 7011
	const HOR = 262
	// Céu da hora azul: faixas frias e só um fio quente no horizonte.
	const faixas = [[0, CE[0]], [112, CE[1]], [158, CE[2]], [184, CE[3]], [200, CE[4]], [212, CE[5]], [222, CE[6]]]
	for (let y = 0; y < H; y++) {
		let i = 0
		while (i < faixas.length - 1 && y >= faixas[i + 1][0]) i++
		const prox = i < faixas.length - 1 ? faixas[i + 1][0] : 1e9, d = prox - y
		for (let x = 0; x < W; x++) {
			let c = faixas[i][1]
			if (d <= 2 && (x + y) % 2 === 0) c = faixas[i + 1][1]
			else if (d <= 6 && (x + 2 * y) % 4 === 0) c = faixas[i + 1][1]
			z.px(c, x, y)
		}
	}
	for (let i = 0; i < 160; i++) { const x = rand(W), y = rand(170); z.px(rand(5) ? MA[3] : FE[5], x, y) }   // estrelas
	// Três serras: a de trás clara (ar e névoa), a da frente escura.
	const serra = (base, amp, termos, cor, borda, nevoa) => {
		for (let x = 0; x < W; x++) {
			const hh = Math.round(base + onda(x, termos) * amp)
			z.rect(cor, x, HOR - hh, 1, H); if (borda >= 0 && hash(x, base) < 0.6) z.px(borda, x, HOR - hh)
		}
		if (nevoa) for (let y = HOR - nevoa[0]; y < HOR - nevoa[0] + nevoa[1]; y++) for (let x = 0; x < W; x++)
			if (z.get(x, y) === cor && ((x + y) % 2 === 0 || hash(x >> 3, y) < 0.3)) z.px(MA[4], x, y)
	}
	serra(120, 1, [[34, 1, 0.5], [20, 3, 2.1], [9, 7, 1], [4, 19, 0.3]], MA[3], CE[3], [40, 14])
	serra(80, 1, [[24, 2, 1.3], [14, 4, 0.2], [6, 11, 2.4]], F[5], MA[3], [18, 10])
	serra(40, 1, [[16, 1, 3.1], [10, 5, 1.7], [4, 13, 0.6]], F[3], F[5], null)
	z.save('fundo_montanha.png')
}
{
	const W = 640, H = 300, z = canvas(W, H); seed = 7021
	const topo = x => Math.round(110 + onda(x, [[40, 1, 2.2], [22, 2, 0.6], [9, 6, 1.9], [3, 15, 0.2]]))
	for (let x = 0; x < W; x++) { const t = topo(x); z.rect(F[2], x, t, 1, H - t); z.px(MA[3], x, t); if (hash(x, 2) < 0.5) z.px(F[4], x, t + 1) }
	// Manchas de rocha nua na encosta (curtas, em degrau).
	for (let i = 0; i < 26; i++) { const x = rand(W), t = topo(x) + 14 + rand(110), w = 6 + rand(10); for (let j = 0; j < 3; j++) z.rect(j ? F[1] : F[3], x + j, t + j, w - 2 * j, 1) }
	// Pinheiros em silhueta pela encosta.
	for (let i = 0; i < 90; i++) {
		const x = rand(W), t = topo(x) + 4 + rand(160), h = 10 + rand(14)
		for (const dx of [0, -W, W]) pinheiro(z, x + dx, t, h, 4 + rand(3), [F[1], F[1], F[2], F[3]], false)
	}
	z.save('serras.png')
}
{
	// Bancos de névoa: elipses achatadas, miolo cheio e borda pontilhada (na cena, 35% de opacidade).
	const W = 640, H = 40, z = canvas(W, H); seed = 7031
	for (let k = 0; k < 9; k++) {
		const cx = rand(W), cy = 14 + rand(14), rx = 50 + rand(90), ry = 5 + rand(5)
		for (let y = cy - ry; y <= cy + ry; y++) for (let dx = -rx; dx <= rx; dx++) {
			const q = (dx / rx) ** 2 + ((y - cy) / ry) ** 2; if (q > 1 || y < 0 || y >= H) continue
			const x = ((cx + dx) % W + W) % W
			if (q < 0.55 || (x + y) % 2 === 0) z.px(q < 0.3 ? MA[4] : MA[3], x, y)
		}
	}
	z.save('nevoa.png')
}
{
	const W = 640, H = 170, z = canvas(W, H); seed = 7041
	for (let x = 0; x < W; x++) { const t = Math.round(110 + onda(x, [[6, 3, 0.3], [4, 7, 1.1]])); z.rect(FO[0], x, t, 1, H - t) }
	const arvores = []
	for (let i = 0; i < 46; i++) arvores.push([rand(W), 50 + rand(80), 6 + rand(7)])
	arvores.sort((a, b) => b[1] - a[1])
	for (const [x, h, l] of arvores) for (const dx of [0, -W, W]) pinheiro(z, x + dx, 140 + rand(6), h, l, [FO[0], FO[1], FO[1], FE[2]], true)
	z.save('pinhal.png')
}

// ------------------------------------------------------------------ chão
{
	const z = canvas(64, 18); seed = 7051
	z.rect(L[2], 0, 4, 64, 14); z.rect(L[3], 0, 4, 64, 1); z.rect(L[2], 0, 5, 64, 2)
	for (let i = 0; i < 26; i++) { const x = rand(64), y = 5 + rand(11), w = 2 + rand(3); z.rect([FE[2], FE[3], FE[1]][rand(3)], x, y, w, 2); z.px(FE[4], x, y) }
	for (let i = 0; i < 24; i++) z.px(L[1], rand(64), 7 + rand(11))
	for (const x of [9, 40]) tufo(z, x, 4, 3 + rand(2))
	z.save('trilha_topo.png')
}
{
	const z = canvas(64, 56)
	rocha(z, 0, 0, 64, 56, () => -100, 7061)
	// O corpo repete em x e y: escurece de leve e sem topo claro.
	const escuro = new Map([[FE[5], FE[2]], [FE[4], FE[2]], [FE[3], FE[1]], [FE[2], FE[1]], [FE[1], FE[0]]])
	for (let y = 0; y < 56; y++) for (let x = 0; x < 64; x++) { const c = z.get(x, y); if (escuro.has(c)) z.px(escuro.get(c), x, y) }
	z.save('rocha_corpo.png')
}

// ------------------------------------------------------------------ vegetação e rastros
{
	let z = canvas(64, 180); seed = 7071; pinheiro(z, 32, 179, 176, 28); z.selout(); z.save('pinheiro.png')
	z = canvas(44, 120); seed = 7072; pinheiro(z, 22, 119, 116, 19); z.selout(); z.save('pinheiro_b.png')
	// Árvore seca retorcida, com contraluz fria.
	z = canvas(60, 110); seed = 7073
	let x = 28
	for (let y = 109; y > 30; y--) { const w = Math.max(2, Math.round(2 + (y - 30) / 14)); z.rect(C[2], x, y, w, 1); z.px(FE[3], x, y); z.px(C[1], x + w - 1, y); if (y % 9 === 0) x += (y % 18 ? 1 : -1) }
	for (const [x0, y0, dx, dy, n] of [[30, 60, -1, -0.8, 22], [31, 48, 1, -0.9, 20], [29, 38, -0.6, -1, 16], [32, 74, 1, -0.5, 18], [27, 33, 0.7, -1, 12]]) {
		let xx = x0, yy = y0
		for (let k = 0; k < n; k++) { z.px(C[2], xx, yy); z.px(FE[3], xx, yy - 1); xx += dx; yy += dy; if (k % 5 === 4) xx += (k % 10 ? 1 : -1) }
	}
	z.selout(); z.save('arvore_seca.png')
	z = canvas(30, 16); seed = 7074
	copa(z, [[8, 11, 6], [16, 9, 8], [24, 11, 6]], [FO[0], FO[1], FO[2], FO[3], FE[3]], { global: 0.6 })
	z.selout(); z.save('zimbro.png')
	z = canvas(12, 8); seed = 7075; tufo(z, 3, 7, 6); tufo(z, 8, 7, 5); z.save('capim_ralo.png')
	z = canvas(20, 11); pedraFria(z, 1, 1, 18, 10); z.selout(); z.save('pedra_fria_a.png')
	z = canvas(30, 15); pedraFria(z, 1, 2, 22, 13); pedraFria(z, 16, 6, 13, 9); z.selout(); z.save('pedra_fria_b.png')
	// Pegadas na trilha, indo para leste (decalque de 4 px de altura, fica sobre o topo da trilha).
	z = canvas(64, 4)
	for (let k = 0; k < 6; k++) { const x = 3 + k * 10, y = k % 2 ? 0 : 2; z.rect(L[0], x, y, 5, 2); z.px(S[1], x + 4, y); z.px(L[1], x + 5, y + 1); z.px(L[3], x, y + 2); z.px(L[3], x + 1, y + 2) }
	z.save('pegadas.png')
	// Farrapo de pano vermelho preso num galho.
	z = canvas(14, 18)
	z.line(C[2], 0, 2, 13, 6); z.line(FE[3], 0, 1, 13, 5)
	for (let j = 0; j < 12; j++) { const w = Math.max(1, 6 - Math.floor(j / 2)); z.rect(j < 3 ? V[4] : V[3], 5 - (j % 3 === 0 ? 1 : 0), 4 + j, w, 1); z.px(V[2], 5 + w - 1, 4 + j) }
	z.px(V[5], 5, 4)
	z.selout(); z.save('farrapo.png')
}

// ------------------------------------------------------------------ M01
// Terraços: três patamares de rocha natural (topos nas linhas 64, 32 e 0), maciços até o chão.
{
	const W = 288, H = 100, z = canvas(W, H)
	rocha(z, 0, 0, W, H, x => x < 96 ? 64 + Math.round(2 * Math.sin(x / 9)) * 0 : x < 192 ? 32 : 0, 7111)
	// Quina de cada patamar: sombra do de cima.
	for (const [x, y] of [[96, 32], [192, 0]]) for (let j = 0; j < 30; j++) { z.px(FE[0], x - 1, y + 2 + j); z.px(FE[1], x - 2, y + 4 + j) }
	for (const x of [20, 70, 120, 170, 230, 270]) tufo(z, x, (x < 96 ? 64 : x < 192 ? 32 : 0), 4 + rand(3))
	z.selout(new Set([L[2], L[3], FO[2], FO[3]]))
	z.save('terracos.png')
}
// Rochedo: blocos empilhados (degraus de 32: topos 128, 96, 64, 32, 0 nas cinco primeiras colunas)
// e a laje saliente (x 160..416, topo 0) que afina para leste, com raízes pendendo por baixo.
{
	const W = 416, H = 164, z = canvas(W, H)
	const topo = x => x < 160 ? 128 - 32 * Math.floor(x / 32) : 0
	const fundoLaje = x => Math.round(40 - 16 * (x - 160) / 256)
	rocha(z, 0, 0, W, H - 4, x => topo(x), 7121)
	// Abre o vão debaixo da laje (a rota de baixo passa por ali).
	for (let x = 160; x < W; x++) { const b = fundoLaje(x) + (x > 176 ? 0 : Math.round((176 - x) * 2.2)); for (let y = b; y < H; y++) z.clear(x, y); z.px(FE[1], x, b - 1); z.px(FE[0], x, b - 2) }
	// Desbaste da ponta leste.
	seed = 7122
	for (let y = 0; y < 30; y++) { const n = Math.round(3 + 2 * Math.sin(y / 3) + rand(2)); for (let x = W - n; x < W; x++) z.clear(x, y) }
	// Juntas entre os blocos empilhados.
	for (let k = 1; k < 5; k++) { const x = k * 32; for (let y = topo(x); y < H - 4; y++) if (hash(x, y >> 2) < 0.7) z.px(FE[0], x, y) }
	// Raízes pendendo da laje.
	for (const x of [200, 236, 290, 340, 380]) { let xx = x; const b = fundoLaje(x); for (let j = 0; j < 6 + rand(12); j++) { z.px(C[2], xx, b + j); if (rand(4) === 0) xx += rand(3) - 1 } }
	for (const x of [16, 48, 80, 112, 144, 190, 260, 330, 390]) tufo(z, x, topo(x), 4 + rand(3))
	z.selout(new Set([L[2], L[3], FO[2], FO[3], C[2]]))
	z.save('rochedo.png')
}

// ------------------------------------------------------------------ M02
// Parede da garganta (lado de lá do desfiladeiro), repete em x. Fica ao longe: tons de névoa,
// contraste baixo, lajes em pé (penhasco, não calçada), topo recortado contra o céu, névoa no pé.
{
	const W = 640, H = 360, z = canvas(W, H)
	const topo = x => Math.round(40 + onda(x, [[28, 1, 0.9], [18, 3, 2.3], [8, 8, 0.4], [3, 21, 1.7]]))
	rocha(z, 0, 0, W, H, topo, 7211, [MA[1], MA[1], MA[2], MA[2], MA[3], MA[4]], { gx: 32, gy: 64, sx: 1, sy: 0.45 })
	seed = 7212
	// Ressaltos: saliências curtas com a borda clara e sombra embaixo, algumas com um arbusto.
	for (let k = 0; k < 10; k++) {
		const x = rand(W - 40), y = topo(x) + 40 + rand(H - 140), w = 14 + rand(22)
		z.rect(MA[3], x, y, w, 1); z.rect(MA[2], x + 1, y + 1, w - 2, 2); z.rect(MA[1], x + 2, y + 3, w - 4, 1)
		if (rand(3) === 0) copa(z, [[x + 6, y - 3, 4], [x + 11, y - 2, 3]], [F[1], F[2], F[2], MA[2]], { global: 0.5 })
	}
	for (let y = H - 80; y < H; y++) for (let x = 0; x < W; x++) if (z.get(x, y) >= 0 && (x + y) % 2 === 0 && hash(x >> 2, y >> 1) < (y - H + 80) / 100) z.px(MA[3], x, y)
	z.save('paredao.png')
}
// Escadaria talhada na rocha: degraus de 48 (topos nas linhas 96, 64, 32 e 0) e o patamar
// (x 144..288, topo 0). Pisos cortados retos, espelhos lisos, o resto rocha bruta.
{
	const W = 288, H = 132, z = canvas(W, H)
	const topo = x => x < 48 ? 96 : x < 96 ? 64 : x < 144 ? 32 : 0
	rocha(z, 0, 0, W, H - 4, topo, 7221)
	for (let x = 0; x < W; x++) {
		const t = topo(x)
		z.rect(FE[4], x, t, 1, 1); z.rect(FE[3], x, t + 1, 1, 4); z.px(FE[1], x, t + 5)            // piso talhado
		if ((x + 3) % 24 === 0) z.rect(FE[1], x, t + 1, 1, 4)
		const tv = topo(x - 1)
		if (x > 0 && tv !== t) { const a = Math.min(t, tv), b = Math.max(t, tv); z.rect(FE[2], x, a + 1, 6, b - a + 4); z.rect(FE[3], x, a + 1, 1, b - a + 4) }  // espelho
	}
	// Desgaste no meio de cada piso (pés de séculos).
	for (const [x0, x1, t] of [[8, 40, 96], [56, 88, 64], [104, 136, 32], [152, 184, 0]]) for (let x = x0 + 6; x < x1 - 6; x++) if (hash(x, t) < 0.6) z.px(FE[2], x, t + 1)
	for (const x of [30, 120, 200, 260]) tufo(z, x, H - 3, 4)
	z.selout(new Set([L[2], L[3], FO[2], FO[3]]))
	z.save('escadaria_rocha.png')
}
// Portal antigo na face do penhasco: ombreiras de pedras toscas (calcário, rampa pano, para ler como
// coisa construída), verga rachada com uma lasca faltando, escuridão com degraus que descem.
// Abertura nas colunas 28..92 (x 1056..1120 na sala), da linha 30 à soleira na linha 130.
{
	const W = 120, H = 262, z = canvas(W, H)                                  // a rocha desce até o chão da sala
	rocha(z, 0, 0, W, H - 4, x => Math.round(10 + 8 * Math.sin(x / 13)), 7231)
	const AX0 = 28, AX1 = 92, AT = 30, SOL = 130
	// Laterais da rocha irregulares, mais largas embaixo (lê como penhasco, não como pilar).
	for (let y = 0; y < H; y++) {
		const n = Math.max(0, Math.round(9 * (1 - y / H) + 2.5 * Math.sin(y / 7) + 2 * Math.sin(y / 3.1)))
		for (let i = 0; i < n; i++) { z.clear(i, y); z.clear(W - 1 - i, y) }
	}
	// Interior escuro, mais claro no fundo (degraus que descem).
	for (let y = AT; y < SOL; y++) for (let x = AX0; x < AX1; x++) z.px((y - AT) < 50 ? S[0] : S[1], x, y)
	for (let k = 0; k < 4; k++) { const y = SOL - 8 - k * 9, x0 = AX0 + 10 + k * 6; z.rect(S[2], x0, y, AX1 - AX0 - 20 - k * 12, 1); z.rect(S[3], x0, y, 6, 1) }
	// Ombreiras: blocos grandes empilhados.
	seed = 7232
	for (const [x0, w, lado] of [[AX0 - 18, 18, -1], [AX1, 18, 1]]) {
		let y = AT - 4
		while (y < SOL + 2) {
			const h = 16 + rand(18), hh = Math.min(h, SOL + 2 - y), ww = w + rand(7) - 2, xa = lado < 0 ? x0 + w - ww : x0
			for (let j = 0; j < hh; j++) {
				const enc = (j === 0 || j === hh - 1) ? 1 : 0                                   // cantos gastos
				for (let i = enc; i < ww - enc; i++) {
					let c = P[2]
					if (j === 0) c = P[3]
					else if (i < 2) c = P[3]
					else if (i > ww - 3 || j === hh - 1) c = P[1]
					if (hash(xa + i, y + j) < 0.1) c = P[1]
					z.px(c, xa + i, y + j)
				}
			}
			if (rand(2)) z.px(FO[3], xa + 2, y)
			y += hh
		}
	}
	// Verga: um bloco comprido, rachado, com a lasca de cima faltando à direita.
	for (let x = AX0 - 22; x < AX1 + 22; x++) {
		const top = AT - 16 + Math.round(1.5 * Math.sin(x / 5) + (x > AX1 ? (x - AX1) / 8 : 0)), bot = AT - 2 + Math.round(Math.sin(x / 7))
		for (let y = top; y < bot; y++) z.px(y < top + 2 ? P[3] : y > bot - 3 ? P[1] : (hash(x, y) < 0.1 ? P[1] : P[2]), x, y)
	}
	for (let x = AX0 - 20; x < AX1 + 10; x += 3) if (hash(x, 9) < 0.4) { z.px(FO[3], x, AT - 17); z.px(FO[2], x + 1, AT - 16) }
	for (let k = 0; k < 10; k++) for (let i = 0; i < 10 - k; i++) z.clear(AX1 + 10 + i + k, AT - 16 + k)
	{ let x = 62; for (let y = AT - 16; y < AT - 2; y++) { z.px(P[0], x, y); if (y % 3 === 0) x++ } }
	// Soleira gasta.
	z.rect(P[3], AX0 - 4, SOL, AX1 - AX0 + 8, 4); z.rect(P[4], AX0 - 4, SOL, AX1 - AX0 + 8, 1); z.rect(P[1], AX0 - 4, SOL + 4, AX1 - AX0 + 8, 1)
	for (const x of [8, 106]) tufo(z, x, H - 4, 5)
	z.selout(new Set([S[0], S[1], S[2], S[3], L[2], L[3], FO[2], FO[3]]))
	z.save('portal.png')
}
{
	let z = canvas(26, 15)                                                     // lanterna caída, ainda acesa
	z.rect(L[1], 2, 13, 22, 1); z.rect(M[4], 4, 13, 4, 1); z.px(M[5], 5, 13)  // sombra e o brilho no chão
	z.rect(FE[1], 6, 5, 14, 8); z.rect(FE[3], 6, 5, 14, 1); z.rect(FE[0], 6, 12, 14, 1)
	z.rect(FE[3], 6, 5, 1, 8); z.rect(FE[3], 12, 5, 1, 8)                     // armação
	z.rect(JAN, 8, 7, 4, 4); z.px(M[6], 9, 8); z.px(M[7], 9, 9)                // chama atrás do vidro
	z.rect(M[3], 14, 8, 4, 3); z.px(FE[4], 15, 8)                             // vidro rachado, escuro
	z.rect(FE[2], 20, 6, 3, 6); z.rect(FE[3], 20, 6, 3, 1)                    // tampa
	z.line(FE[3], 2, 12, 5, 8); z.line(FE[2], 1, 11, 2, 12)                   // alça solta
	z.selout(new Set([L[1], M[4], M[5]])); z.save('lanterna_caida.png')
	z = canvas(64, 30); seed = 7241                                           // pedregulhos caídos
	for (const [x, y, w, h] of [[0, 14, 22, 16], [16, 6, 26, 24], [36, 12, 20, 18], [50, 20, 14, 10], [26, 22, 12, 8]]) pedraFria(z, x, y, w, h)
	z.selout(); z.save('pedregulhos.png')
}
