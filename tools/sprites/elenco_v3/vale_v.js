// Gerador do kit do Vale do Genuso (Prólogo, salas V01–V04). Requer só Node.js.
// Mesmo padrão de portao_p04.js: rampas do elenco e do cais V3 (fora de palette.py, exceção
// aceita pelo dono), mais a rampa nova `folha` (verde-oliva quente do fim de tarde, aprovada
// pelo dono em 2026-12-21). Nenhuma cor fora das rampas. Luz baixa de oeste (o sol já se pôs
// atrás das colinas, a oeste): contraluz nas faces de oeste, sombras puxando para o roxo.
// A V01 continua a saída da P04: mesma estrada de terra, mesmos ciprestes, mesmo céu.
// Sala V01: 1920x384, chão em y = 320; outeiro do graybox em 400..880 (24 px), tronco em
// 1280..1472 (24 px).
//   fundo_vale.png     640x384  céu do entardecer sem a cidade, serras da Candávia, vale
//   colinas.png        640x204  colinas com bosques distantes (parallax médio)
//   bosque.png         640x150  linha de copas atrás da estrada (BG_MID, repete em x)
//   estrada_topo.png    64x18   estrada de terra com sulcos de roda e tufos (topo na linha 4)
//   outeiro.png        480x42   rampa de subida, topo plano e descida (x 400..880 da V01)
//   tronco.png         200x34   tronco caído sobre o sólido 1280..1472 (topo na linha 6)
//   carvalho.png       150x190  árvore grande atrás do jogador
//   arvore_b.png       112x150  árvore menor (castanheiro)
//   cipreste.png        30x112  cipreste em tamanho de primeiro plano
//   arbusto_a/b.png, samambaia.png, tufo_a/b.png, flores.png, pedra_a/b/c.png
//   moita_frente.png    88x60   moita escura na frente do jogador (PROPS_FRONT)
//   cruz.png            24x46   cruz de madeira de beira de estrada, com telhadinho
// Uso: node tools/sprites/elenco_v3/vale_v.js
const fs = require('fs'), zip = require('zlib'), path = require('path')
const OUT = path.join(__dirname, '../../../assets/environment/vale_v/')
fs.mkdirSync(OUT, { recursive: true })

// ------------------------------------------------------------------ paleta
// Cada rampa vai do mais escuro ao mais claro. O contorno (selout) usa o tom 0 da rampa.
const RAMPAS = {
	madeira: [0x38212b, 0x503032, 0x714136, 0x95563b, 0xb67547, 0xde9653, 0xf9bb64, 0xffdb8e],
	casco: [0x2d1728, 0x38212b, 0x512c2b, 0x71372b, 0x91442c, 0xb4532e, 0xde7039],
	pano: [0x2b2739, 0x433645, 0x63505a, 0x876b6c, 0xb38b74, 0xd9b890, 0xf2d7a8],
	limo: [0x202028, 0x323032, 0x464036, 0x63553c, 0x827242, 0xac9659],
	vermelho: [0x2d1728, 0x4a1729, 0x67192c, 0x8c2031, 0xae2936, 0xd44232],
	sombra: [0x100c1c, 0x1c1325, 0x25192c, 0x362137],
	longe: [0x191930, 0x201f37, 0x31273e, 0x392944, 0x3a2b49, 0x533452, 0x753e53, 0x944d64],
	ceu: [0x343254, 0x544365, 0x764f6e, 0x9c5a70, 0xbd6970, 0xd77c70, 0xf19675, 0xffbb83],
	nuvem: [0x714362, 0xa95d70, 0xd47873, 0xe39179],
	// Nova: folhagem ao entardecer. Sombra azul-arroxeada (casa com `longe`), meios-tons
	// oliva, luz quente no topo (encosta no `limo` e no reflexo do céu).
	folha: [0x16172a, 0x1e2532, 0x283a36, 0x3a4f38, 0x56663b, 0x7c8044, 0xae9a55],
	flor: [0xd9b890, 0xe39179],
	// Água (mar e reflexo do cais V3, como na água da P01), para o rio da V03.
	mar: [0x281f36, 0x332a47, 0x473451, 0x645273, 0x866078],
	reflexo: [0xe07162, 0xffaf69],
}
const RAMPA_DE = new Map()
for (const [nome, r] of Object.entries(RAMPAS)) r.forEach((c, i) => { if (!RAMPA_DE.has(c)) RAMPA_DE.set(c, [nome, i]) })
const M = RAMPAS.madeira, C = RAMPAS.casco, P = RAMPAS.pano, L = RAMPAS.limo
const F = RAMPAS.longe, CE = RAMPAS.ceu, NU = RAMPAS.nuvem, FO = RAMPAS.folha, FL = RAMPAS.flor
const MA = RAMPAS.mar, RE = RAMPAS.reflexo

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

// Tufo de capim (3 a 5 folhas finas).
function tufo(z, x, y, alt, tons = [FO[2], FO[3], FO[4]]) {
	const n = 3 + rand(3)
	for (let k = 0; k < n; k++) {
		const dx = k - Math.floor(n / 2), h = alt - Math.abs(dx) - rand(2)
		for (let j = 0; j < h; j++) z.px(j < 1 ? tons[0] : (j > h - 2 && dx <= 0 ? tons[2] : tons[1]), x + dx + Math.round(dx * j / (h + 1) * 0.6), y - j)
	}
}

// Pedra natural (rampa pano), luz no alto e a oeste.
function pedra(z, x, y, w, h) {
	for (let j = 0; j < h; j++) {
		const t = j / h, ww = Math.round(w * Math.sqrt(1 - (1 - t) ** 2 * 0.7)), xx = x + Math.round((w - ww) / 2)
		for (let i = 0; i < ww; i++) {
			const u = i / ww
			let c = P[3]
			if (j < 2 || u < 0.25 && j < h - 2) c = P[4]
			if (j === 0 && u < 0.6) c = P[5]
			if (u > 0.7 || j > h - 3) c = P[2]
			if (hash(xx + i, y + j) < 0.08) c = P[2]
			z.px(c, xx + i, y + j)
		}
	}
	z.px(FO[4], x + Math.round(w * 0.6), y); z.px(FO[3], x + Math.round(w * 0.6) + 1, y)   // musgo
}

// ------------------------------------------------------------------ fundo
// Céu do fim da tarde (faixas do ceu_mar, como na P04), um passo depois do pôr do sol:
// sem o disco, com o brilho só no horizonte. Serras da Candávia e o vale. Periódico em 640.
{
	const W = 640, H = 384, z = canvas(W, H); seed = 5011
	const HOR = 262, B0 = HOR - 7 * 26
	const inicio = i => i === 0 ? 0 : B0 + (i - 1) * 26
	for (let y = 0; y < HOR + 30; y++) {
		let i = 0
		while (i < 7 && y >= inicio(i + 1)) i++
		const prox = i < 7 ? inicio(i + 1) : 1e9, d = prox - y
		for (let x = 0; x < W; x++) {
			let c = CE[i]
			if (d <= 2 && (x + y) % 2 === 0) c = CE[i + 1]
			else if (d <= 5 && (x + 2 * y) % 4 === 0) c = CE[i + 1]
			z.px(c, x, y)
		}
	}
	for (let i = 0; i < 70; i++) z.px(CE[1], rand(W), rand(70))                // primeiras estrelas
	for (let i = 0; i < 90; i++) z.rect(NU[rand(3)], rand(W - 60), 100 + rand(130), 5 + rand(54), 1 + rand(2))
	// Serras: duas cadeias, a de trás mais clara (ar), periódicas.
	for (let x = 0; x < W; x++) {
		const h1 = Math.round(70 + onda(x, [[22, 1, 0.3], [12, 3, 1.1], [6, 7, 2], [3, 17, 0.4]]))
		z.rect(F[7], x, HOR - h1, 1, H); if (hash(x, 1) < 0.5) z.px(CE[5], x, HOR - h1)
		const h2 = Math.round(38 + onda(x, [[14, 2, 2.2], [8, 5, 0.2], [4, 11, 1.4]]))
		z.rect(F[6], x, HOR - h2, 1, H); z.px(F[7], x, HOR - h2)
	}
	// Vale: planície até o pé da imagem, com campos em faixas.
	z.rect(F[5], 0, HOR, W, H - HOR)
	for (let i = 0; i < 200; i++) z.rect([F[4], F[6], F[3]][rand(3)], rand(W - 20), HOR + 2 + rand(H - HOR), 4 + rand(22), 1)
	z.save('fundo_vale.png')
}

// Colinas com bosques ao longe (L2). Cristas com contraluz quente.
{
	const W = 640, H = 204, z = canvas(W, H); seed = 5021
	const topo = x => Math.round(58 + onda(x, [[16, 1, 1.7], [10, 2, 0.4], [5, 5, 2.6], [2, 13, 1]]))
	for (let x = 0; x < W; x++) { const t = topo(x); z.rect(F[3], x, t, 1, H - t); z.px(F[5], x, t); if (hash(x, 3) < 0.4) z.px(F[4], x, t + 1) }
	// Segunda dobra, mais perto e mais escura.
	const topo2 = x => Math.round(118 + onda(x, [[12, 1, 3.9], [8, 3, 0.9], [3, 9, 2]]))
	for (let x = 0; x < W; x++) { const t = topo2(x); z.rect(F[2], x, t, 1, H - t); z.px(F[4], x, t) }
	// Bosquetes: tufos redondos e ciprestes pequenos sobre as cristas.
	for (let i = 0; i < 46; i++) {
		const x = rand(W), segunda = i % 2, t = (segunda ? topo2 : topo)(x)
		const r = 3 + rand(4), cy = t - r + 3
		copa(z, [[x, cy, r], [x + r, cy + 1, r - 1]], segunda ? [F[1], F[1], F[2], F[3]] : [F[2], F[2], F[3], F[4]], { borda: false, wrap: W })
	}
	for (let i = 0; i < 14; i++) {
		const x = rand(W), t = topo(x), h = 8 + rand(9)
		for (let j = 0; j < h; j++) { const w = Math.max(0, Math.round(2 * Math.sin(Math.PI * (j + 1) / (h + 1)))); z.rect(F[2], x - w, t - h + j + 2, 2 * w + 1, 1) }
	}
	z.save('colinas.png')
}

// Linha de copas atrás da estrada (BG_MID). Escura: a luz é só um fio nas copas a oeste.
{
	const W = 640, H = 150, z = canvas(W, H); seed = 5031
	// Massa de fundo contínua para não abrir buracos entre as árvores.
	for (let x = 0; x < W; x++) { const t = Math.round(72 + onda(x, [[8, 2, 0.7], [6, 5, 1.9], [3, 11, 0.2]])); z.rect(FO[0], x, t, 1, H - t) }
	const discos = []
	for (let i = 0; i < 34; i++) {
		const x = rand(W), r = 12 + rand(14), cy = 40 + rand(40) + r * 0.3
		discos.push([x, cy, r], [x - r * 0.7, cy + r * 0.5, r * 0.7], [x + r * 0.7, cy + r * 0.4, r * 0.75])
	}
	copa(z, discos, [FO[0], FO[1], FO[1], FO[2], FO[3]], { wrap: W, celula: 4 })
	// Troncos que aparecem por baixo das copas.
	for (let i = 0; i < 26; i++) { const x = rand(W), y = 96 + rand(20); z.rect(FO[0], x, y, 2 + rand(2), H - y); z.px(FO[1], x, y) }
	// Ciprestes escuros entre as copas.
	for (let i = 0; i < 7; i++) {
		const x = 20 + rand(W - 40), h = 70 + rand(30), b = 120
		for (let j = 0; j < h; j++) {
			const w = Math.max(1, Math.round(6 * Math.sin(Math.PI * (j + 3) / (h + 3)) ** 0.8))
			z.rect(FO[1], x - w, b - h + j, 2 * w + 1, 1); z.px(FO[2], x - w, b - h + j)
			if (hash(x, j) < 0.3) z.px(FO[3], x - w + 1, b - h + j)
		}
	}
	z.save('bosque.png')
}

// ------------------------------------------------------------------ chão
// Estrada de terra: igual à terra_topo da P04 (topo na linha 4), com sulcos de roda e capim.
{
	const z = canvas(64, 18); seed = 5041
	z.rect(L[2], 0, 4, 64, 14); z.rect(L[4], 0, 4, 64, 1); z.rect(L[3], 0, 5, 64, 2)
	for (let i = 0; i < 40; i++) z.px([L[3], L[1], L[4]][rand(3)], rand(64), 7 + rand(11))
	// Sulcos: duas trilhas escuras com a borda de baixo pegando luz.
	for (const y of [8, 12]) for (let x = 0; x < 64; x++) if (hash(x >> 2, y) > 0.15) { z.px(L[1], x, y); z.px(L[3], x, y + 1) }
	for (const x of [5, 22, 37, 51]) tufo(z, x, 4, 4 + rand(2))
	z.save('estrada_topo.png')
}

// Outeiro: rampa de 160 (sobe 24), topo de 160, rampa de 160 (desce). Imagem começa em y = f - 28
// (topo plano na linha 4, chão na linha 28) e desce até f + 14, onde a terra.png continua.
{
	const W = 480, H = 42, z = canvas(W, H); seed = 5051
	const sup = x => x < 160 ? 28 - 24 * x / 160 : x < 320 ? 4 : 4 + 24 * (x - 320) / 160
	for (let x = 0; x < W; x++) {
		const s = Math.round(sup(x))
		z.rect(L[2], x, s, 1, H - s)
		z.px(L[4], x, s); z.px(L[3], x, s + 1); z.px(L[3], x, s + 2)
		for (let y = s + 3; y < H; y++) if (hash(x, y) < 0.12) z.px([L[1], L[3]][(x + y) & 1], x, y)
	}
	// Pedras aflorando nas encostas e raízes penduradas.
	for (const [x, y, w, h] of [[60, 24, 16, 9], [104, 18, 22, 11], [132, 12, 12, 7], [196, 10, 18, 8], [348, 12, 20, 10], [392, 20, 14, 8], [430, 26, 18, 9]]) pedra(z, x, y, w, h)
	for (const x of [84, 150, 250, 300, 372, 410]) {
		const s = Math.round(sup(x)) + 2
		let xx = x
		for (let j = 0; j < 6 + rand(6); j++) { z.px(C[2], xx, s + j); if (j > 1 && hash(x, j) < 0.3) xx += (x & 1) ? 1 : -1 }
	}
	for (let x = 4; x < W - 4; x += 9 + rand(10)) tufo(z, x, Math.round(sup(x)), 3 + rand(4))
	for (const x of [214, 228, 276]) { z.px(FL[0], x, 1); z.px(FL[1], x + 3, 0); z.px(FO[3], x, 2); z.px(FO[3], x + 3, 2); z.px(FO[3], x + 3, 1) }
	z.save('outeiro.png')
}

// Tronco caído (obstáculo baixo do graybox: 192x24). Topo do tronco na linha 6 (= f - 24),
// chão na linha 30. Ponta oeste serrada (anéis), ponta leste quebrada com um galho erguido.
{
	const W = 200, H = 34, z = canvas(W, H); seed = 5061
	const X0 = 4, X1 = 196, T = 6, B = 30
	for (let x = X0; x < X1; x++) {
		const afina = x > 176 ? Math.round((x - 176) / 4) : 0
		for (let y = T + afina; y < B; y++) {
			const t = (y - T - afina) / (B - T - afina)
			let c = t < 0.1 ? M[3] : t < 0.28 ? C[3] : t < 0.7 ? C[2] : t < 0.88 ? C[1] : C[0]
			if (hash(x >> 1, y) < 0.12 && t > 0.15) c = t < 0.5 ? C[1] : C[0]                          // fendas da casca
			if ((x * 7 + y * 3) % 23 === 0 && t > 0.15 && t < 0.8) c = C[2]
			z.px(c, x, y)
		}
	}
	// Musgo por cima do tronco.
	for (let x = X0 + 14; x < X1 - 10; x++) if (hash(x >> 3, 9) < 0.45) { z.px(FO[4], x, T); if (hash(x, 9) < 0.5) z.px(FO[3], x, T + 1); if (hash(x, 8) < 0.3) z.px(FO[5], x, T - 1) }
	// Ponta serrada: elipse com anéis.
	for (let y = T; y < B; y++) for (let x = 0; x < 12; x++) {
		const nx = (x - 6) / 6, ny = (y - 18) / 12, d = Math.hypot(nx, ny)
		if (d > 1) continue
		const anel = Math.floor(d * 5)
		z.px(d > 0.85 ? C[2] : [M[2], M[4], M[3], M[4], M[3]][anel], X0 - 4 + x, y)
	}
	// Galho quebrado na ponta leste, para cima e para trás.
	for (let k = 0; k < 14; k++) { z.px(C[3], 170 + Math.round(k * 0.6), T + 2 - k); z.px(C[2], 171 + Math.round(k * 0.6), T + 2 - k) }
	z.px(M[4], 170, T + 2)
	// Capim que cresce rente ao tronco.
	for (const x of [10, 40, 77, 120, 158, 190]) tufo(z, x, B + 1, 4 + rand(3))
	z.rect(L[2], 0, B, W, 4); z.rect(L[4], 0, B, W, 1); z.rect(L[3], 0, B + 1, W, 1)
	for (let x = 0; x < W; x++) if (hash(x, 31) < 0.5) z.clear(x, H - 1)
	z.selout(new Set([L[2], L[3], L[4]]))
	z.save('tronco.png')
}

// ------------------------------------------------------------------ árvores
{
	const W = 150, H = 190, z = canvas(W, H); seed = 5071
	tronco(z, 72, H - 1, 70, 16)
	// Galhos que somem na copa.
	z.line(C[2], 70, 110, 40, 78); z.line(C[3], 69, 110, 39, 78); z.line(C[2], 76, 100, 108, 70); z.line(C[2], 72, 90, 80, 52)
	const discos = [[75, 52, 38], [40, 72, 28], [112, 70, 28], [58, 30, 26], [96, 34, 24], [24, 96, 18], [128, 96, 18], [76, 92, 26]]
	copa(z, discos, [FO[1], FO[1], FO[2], FO[2], FO[3], FO[4], FO[5]], { global: 0.7 })
	z.selout()
	z.save('carvalho.png')
}
{
	const W = 112, H = 150, z = canvas(W, H); seed = 5081
	tronco(z, 56, H - 1, 60, 12)
	z.line(C[2], 54, 92, 30, 66); z.line(C[2], 58, 84, 86, 60)
	const discos = [[56, 42, 30], [30, 60, 22], [84, 58, 22], [46, 22, 18], [70, 24, 18], [56, 76, 18]]
	copa(z, discos, [FO[1], FO[1], FO[2], FO[2], FO[3], FO[4], FO[5]], { global: 0.7 })
	z.selout()
	z.save('arvore_b.png')
}
{
	const W = 30, H = 112, z = canvas(W, H); seed = 5091
	z.rect(C[2], 14, H - 8, 3, 8); z.px(C[3], 14, H - 8)
	for (let j = 0; j < H - 6; j++) {
		const w = Math.max(1, Math.round(12 * Math.sin(Math.PI * (j + 4) / (H - 2)) ** 0.7))
		for (let i = -w; i <= w; i++) {
			const u = (i + w) / (2 * w + 1), cel = hash((15 + i) >> 1, j >> 1)
			if (Math.abs(i) >= w - 1 && cel < 0.35) continue
			let c = u < 0.18 ? FO[4] : u < 0.4 ? FO[3] : u < 0.75 ? FO[2] : FO[1]
			if (cel < 0.2) c = FO[Math.max(1, FO.indexOf(c) - 1)]
			if (u < 0.12 && cel > 0.7) c = FO[5]
			z.px(c, 15 + i, j)
		}
	}
	z.selout()
	z.save('cipreste.png')
}

// ------------------------------------------------------------------ vegetação baixa e pedras
function arbusto(nome, W, H, s) {
	const z = canvas(W, H); seed = s
	const discos = []
	for (let i = 0; i < 5; i++) { const r = H * 0.35 + rand(Math.round(H * 0.2)); discos.push([r + rand(W - 2 * r), H - r, r]) }
	copa(z, discos, [FO[1], FO[2], FO[2], FO[3], FO[4]], { global: 0.6 })
	z.selout()
	z.save(nome)
}
arbusto('arbusto_a.png', 40, 22, 5101)
arbusto('arbusto_b.png', 28, 18, 5111)
{
	const z = canvas(24, 14); seed = 5121                                     // samambaia
	for (const [a, l] of [[-2.5, 11], [-2.0, 12], [-1.4, 10], [-0.9, 9], [-0.5, 8]]) {
		for (let k = 0; k < l; k++) {
			const x = 12 + Math.cos(a) * k * (1 + (a < -1.5 ? 0 : 0)), y = 13 - Math.sin(-a) * k + k * k * 0.04
			z.px(FO[3], x, y); if (k % 2 === 0) { z.px(FO[4], x, y - 1); z.px(FO[2], x + 1, y + 1) }
			const xm = 24 - x; z.px(FO[2], xm, y); if (k % 2 === 1) z.px(FO[3], xm, y - 1)
		}
	}
	z.selout()
	z.save('samambaia.png')
}
{
	let z = canvas(12, 8); seed = 5131; tufo(z, 3, 7, 6); tufo(z, 8, 7, 5); z.save('tufo_a.png')
	z = canvas(8, 6); seed = 5141; tufo(z, 4, 5, 5); z.save('tufo_b.png')
	z = canvas(14, 9); seed = 5151
	for (const [x, c] of [[2, FL[0]], [6, FL[1]], [10, FL[0]]]) { z.line(FO[3], x, 8, x, 3); z.px(c, x, 2); z.px(c, x - 1, 3); z.px(c, x + 1, 3) }
	tufo(z, 7, 8, 4)
	z.save('flores.png')
}
{
	let z = canvas(18, 10); pedra(z, 1, 1, 16, 9); z.selout(); z.save('pedra_a.png')
	z = canvas(28, 14); pedra(z, 1, 1, 26, 13); pedra(z, 18, 6, 9, 7); z.selout(); z.save('pedra_b.png')
	z = canvas(12, 7); pedra(z, 1, 1, 10, 6); z.selout(); z.save('pedra_c.png')
}

// Moita da frente: capim alto e folhas largas em silhueta, presa à borda de baixo da tela;
// as pontas chegam perto da linha do chão sem cobrir o jogador.
{
	const W = 88, H = 60, z = canvas(W, H); seed = 5161
	copa(z, [[14, 50, 12], [34, 46, 15], [56, 48, 14], [76, 52, 11]], [FO[0], FO[0], FO[1], FO[1]], { celula: 4 })
	for (let i = 0; i < 30; i++) {
		const x = 2 + rand(W - 4), h = 14 + rand(30), incl = (rand(5) - 2) * 0.22
		for (let j = 0; j < h; j++) z.px(j > h - 4 && incl < 0 ? FO[2] : FO[0], x + Math.round(incl * j), H - 8 - j)
	}
	z.save('moita_frente.png')
}

// Cruz de madeira de beira de estrada, com telhadinho de duas águas (costume dos Bálcãs).
{
	const W = 24, H = 46, z = canvas(W, H)
	z.rect(M[2], 11, 6, 3, 40); z.rect(M[4], 11, 6, 1, 40)                 // haste
	z.rect(M[2], 5, 14, 15, 3); z.rect(M[4], 5, 14, 15, 1)                 // braço
	for (let k = 0; k < 6; k++) { z.rect(C[2], 12 - k - 3, 2 + k, 2, 1); z.rect(C[3], 12 + k, 2 + k, 2, 1) }  // telhado
	z.rect(C[3], 11, 1, 3, 1); z.px(M[5], 6, 14)
	z.rect(P[2], 9, 18, 7, 1); z.px(FL[1], 10, 19); z.px(FL[0], 13, 19)    // fita e flores secas
	z.rect(P[3], 8, 42, 9, 4); z.rect(P[4], 8, 42, 4, 1)                     // pedras do pé
	z.selout()
	z.save('cruz.png')
}

// ================================================================== ruínas (V02, V04)
// Pedra calcária antiga (rampa pano), mais clara que a cantaria bizantina de Dirráquio, gasta
// e com musgo. Luz de oeste: face de cima e borda oeste de cada bloco claras, leste e baixo
// escuras. Sala V02: 1280x768, chão em y = 704.
//   mureta.png       96x38   resto de mureta sobre o bloco do graybox (320..416, topo 672)
//   portico.png     512x132  entablamento sobre colunas = plataforma U (416..928, topo 576);
//                             uma coluna trocada por um pilar de pedras soltas (remendo antigo)
//   escadaria.png   288x100  três degraus largos (928..1216, topos 608/640/672) até o chão
//   muro_arco.png   336x100  muro em ruína sobre o pórtico: degraus 448/496/544 e o recesso
//                             (592..784, topo 480), com um arco aberto no meio
//   coluna_quebrada.png 26x74, tambor.png 32x18, capitel.png 30x18   decoração caída

// Alvenaria em fiadas de 13 px (12 de pedra + junta). `top` dá a linha de topo por x
// (undefined = sem pedra ali). Os cantos de fora perdem lascas; musgo pelas faces de cima.
function alvenaria(z, x0, y0, w, h, top = () => 0, s = 1) {
	seed = s
	const topo = x => top(x)
	// blocos por fiada
	for (let fy = 0; fy < h; fy += 13) {
		let bx = -rand(18)
		while (bx < w) {
			const bw = 16 + rand(18), a = Math.max(0, bx), b = Math.min(w, bx + bw)
			for (let x = a; x < b; x++) {
				const t = topo(x); if (t === undefined) continue
				for (let y = fy; y < Math.min(h, fy + 12); y++) {
					if (y < t) continue
					const u = (x - a) / Math.max(1, b - a), v = (y - fy) / 12
					// Tom do bloco varia um pouco (pedras de épocas e pedreiras diferentes).
					const tom = hash(x0 + a, y0 + fy) < 0.3 ? -1 : 0
					let c = P[3 + tom]
					if (y === t) c = P[5]
					else if (y === t + 1) c = P[4]
					else if (y === fy || (x === a && b - a > 3)) c = P[4 + tom]
					else if (x === b - 1 || y === fy + 11) c = P[2 + tom]
					else if (u < 0.15) c = P[4 + tom]
					if (hash(x0 + x, y0 + y) < 0.07) c = P[2 + tom]
					if (v > 0.6 && hash((x0 + x) >> 1, (y0 + y) >> 1) < 0.18) c = P[2 + tom]   // manchas de umidade
					z.px(c, x0 + x, y0 + y)
				}
			}
			for (let x = Math.max(0, bx + bw); x < Math.min(w, bx + bw + 1); x++)        // junta vertical
				for (let y = fy; y < Math.min(h, fy + 12); y++) if (topo(x) !== undefined && y >= topo(x)) z.px(P[1], x0 + x, y0 + y)
			bx += bw + 1
		}
		for (let x = 0; x < w; x++) if (fy + 12 < h && topo(x) !== undefined && fy + 12 >= topo(x)) z.px(P[1], x0 + x, y0 + fy + 12)
	}
	// Rachaduras.
	for (let k = 0; k < Math.round(w * h / 1500); k++) {
		let x = rand(w), y = rand(h)
		for (let j = 0; j < 4 + rand(8); j++) { if (topo(x) !== undefined && y >= topo(x)) z.px(P[1], x0 + x, y0 + y); y++; x += rand(3) - 1 }
	}
	// Musgo no topo e escorrendo um pouco.
	for (let x = 0; x < w; x++) {
		const t = topo(x); if (t === undefined) continue
		if (hash((x0 + x) >> 3, y0 + t) < 0.5) {
			z.px(FO[4], x0 + x, y0 + t); if (hash(x0 + x, 7) < 0.6) z.px(FO[3], x0 + x, y0 + t + 1)
			if (hash(x0 + x, 9) < 0.12) for (let j = 2; j < 4 + rand(5); j++) z.px(FO[2], x0 + x, y0 + t + j)
			if (hash(x0 + x, 11) < 0.25) z.px(FO[5], x0 + x, y0 + t - 1)
		}
	}
}
// Lascas nos cantos de fora (depois do desenho, antes do selout).
function lascas(z, n, s) {
	seed = s
	for (let k = 0; k < n; k++) {
		const x = rand(z.w), y = rand(z.h)
		if (z.get(x, y) < 0) continue
		const viz = [[1, 0], [-1, 0], [0, 1], [0, -1]].filter(([dx, dy]) => z.get(x + dx, y + dy) < 0).length
		if (viz >= 1) { z.clear(x, y); if (rand(2)) z.clear(x + (rand(3) - 1), y + (rand(3) - 1)) }
	}
}
// Coluna lisa: fuste com luz a oeste, capitel e base simples.
function coluna(z, cx, y0, y1, larg = 18, capitel = true, base = true) {
	for (let y = y0; y < y1; y++) {
		const x = cx - larg / 2
		for (let i = 0; i < larg; i++) {
			const u = i / larg
			z.px(u < 0.12 ? P[3] : u < 0.3 ? P[4] : u < 0.55 ? P[3] : u < 0.8 ? P[2] : P[1], x + i, y)
		}
		if ((y - y0) % 4 === 0) for (const i of [6, 11]) z.px(P[2], x + i, y)                 // caneluras
	}
	if (capitel) { z.rect(P[4], cx - larg / 2 - 4, y0, larg + 8, 3); z.rect(P[5], cx - larg / 2 - 4, y0, larg + 8, 1); z.rect(P[3], cx - larg / 2 - 2, y0 + 3, larg + 4, 3); z.rect(P[2], cx + larg / 2, y0 + 3, 2, 3) }
	if (base) { z.rect(P[3], cx - larg / 2 - 3, y1 - 6, larg + 6, 6); z.rect(P[4], cx - larg / 2 - 3, y1 - 6, larg + 6, 1); z.rect(P[2], cx - larg / 2 - 3, y1 - 2, larg + 6, 2) }
}

// Mureta: pedaço de muro baixo sobre o bloco do graybox (topo da pedra na linha 2).
{
	const z = canvas(96, 38)
	alvenaria(z, 0, 2, 96, 36, x => x < 3 || x > 92 ? 4 : 0, 6011)
	lascas(z, 40, 6012)
	for (const x of [8, 44, 80]) tufo(z, x, 37, 5)
	z.selout(new Set([FO[2], FO[3], FO[4], FO[5]]))
	z.save('mureta.png')
}

// Pórtico: entablamento de 32 sobre colunas a cada 128 até o chão (linha 128).
{
	const W = 512, H = 132, z = canvas(W, H)
	const COLS = [24, 152, 280, 408, 490]
	for (const cx of COLS) {
		if (cx === 280) {                                         // pilar de pedras soltas
			seed = 6021
			let y = 32
			while (y < 128) {
				const h = Math.min(128 - y, 5 + rand(9))
				let x = cx - 14 + rand(4)
				while (x < cx + 12) {
					const w = 5 + rand(10), xe = Math.min(cx + 14, x + w), tom = rand(3) ? 3 : 2
					z.rect(P[tom], x, y, xe - x, h); z.rect(P[tom + 1], x, y, xe - x, 1); z.rect(P[tom + 1], x, y, 1, h)
					z.rect(P[tom - 1], xe - 1, y, 1, h); z.rect(P[1], x, y + h - 1, xe - x, 1)
					x = xe + (rand(4) === 0 ? 1 : 0)
				}
				y += h
			}
		} else coluna(z, cx, 32, 128, 18)
	}
	// Entablamento: arquitrave em duas faixas, friso e cornija saliente no alto.
	alvenaria(z, 0, 0, W, 32, () => 0, 6022)
	z.rect(P[5], 0, 0, W, 1); z.rect(P[4], 0, 1, W, 2); z.rect(P[2], 0, 6, W, 1)              // cornija
	z.rect(P[2], 0, 30, W, 2); z.rect(P[3], 0, 24, W, 1)                                         // faces da arquitrave
	// Racha grande sobre o pilar remendado.
	{ let x = 284; for (let y = 2; y < 32; y++) { z.px(P[0], x, y); z.px(P[1], x + 1, y); if (y % 5 === 0) x += 1 } }
	// Base no chão (linha 128..131) com capim.
	for (const cx of COLS) tufo(z, cx + 14, 131, 5)
	lascas(z, 160, 6023)
	z.selout(new Set([FO[2], FO[3], FO[4], FO[5]]))
	z.save('portico.png')
}

// Escadaria: três degraus largos, maciços até o chão.
{
	const W = 288, H = 100, z = canvas(W, H)
	alvenaria(z, 0, 0, W, 97, x => x < 96 ? 0 : x < 192 ? 32 : 64, 6031)
	// Sombra da quina de cada degrau no espelho do de baixo.
	for (const [x, y] of [[96, 32], [192, 64]]) { z.rect(P[2], x, y + 2, 3, 30) }
	z.rect(P[2], 0, 96, W, 1)
	for (const x of [30, 120, 150, 230, 270]) tufo(z, x, 99, 5)
	lascas(z, 90, 6032)
	z.selout(new Set([FO[2], FO[3], FO[4], FO[5]]))
	z.save('escadaria.png')
}

// Muro em ruína sobre o pórtico: topo em degraus (0..48 linha 64, 48..96 linha 32, 96..336
// linha 0) e um arco aberto no meio (vê-se o bosque atrás).
{
	const W = 336, H = 100, z = canvas(W, H)
	alvenaria(z, 0, 0, W, H, x => x < 48 ? 64 : x < 96 ? 32 : 0, 6041)
	// Arco: vão de 96 com volta perfeita; aduelas em leque.
	const AX = 160, AW = 96, AR = AW / 2, AY = 52                    // centro do arco em y = AY
	for (let y = 0; y < H; y++) for (let x = AX - 8; x < AX + AW + 8; x++) {
		const dx = x - (AX + AR), dy = y - AY, d = Math.hypot(dx, Math.min(0, dy))
		const dentro = dy >= 0 ? Math.abs(dx) < AR : d < AR
		if (dentro) z.clear(x, y)
		else if ((dy < 0 && d < AR + 8) || (dy >= 0 && Math.abs(dx) < AR + 5 && Math.abs(dx) >= AR)) {
			const ang = Math.atan2(dy, dx), seg = Math.floor((ang + Math.PI) / (Math.PI / 9))
			let c = dy < 0 ? (seg % 2 ? P[4] : P[3]) : P[3]
			if (dy < 0 && d < AR + 1.2) c = P[2]
			if (dx < 0 && d > AR + 6) c = P[5]
			z.px(c, x, y)
		}
	}
	// Ponta leste quebrada (borda irregular), da linha 12 para baixo (o topo do recesso fica inteiro).
	seed = 6043
	for (let y = 12; y < H; y++) { const corte = Math.round(W - 3 - 5 * Math.abs(Math.sin(y / 7)) - rand(3)); for (let x = corte; x < W; x++) z.clear(x, y); z.px(P[2], corte - 1, y) }
	lascas(z, 140, 6042)
	z.selout(new Set([FO[2], FO[3], FO[4], FO[5]]))
	z.save('muro_arco.png')
}

// Decoração caída.
{
	let z = canvas(26, 74)
	coluna(z, 13, 0, 74, 18, false, true)
	seed = 6051; for (let x = 0; x < 26; x++) { const t = Math.round(6 + 5 * Math.sin(x * 1.3) + rand(4)); for (let y = 0; y < t; y++) z.clear(x, y); z.px(P[5], x, t) }
	for (let y = 10; y < 70; y += 9) if (hash(y, 3) < 0.5) { z.px(FO[4], 4, y); z.px(FO[3], 5, y + 1) }
	z.selout(); z.save('coluna_quebrada.png')

	z = canvas(32, 18)                                            // tambor de coluna deitado
	for (let y = 0; y < 18; y++) for (let x = 6; x < 32; x++) { const v = y / 18; z.px(v < 0.2 ? P[4] : v < 0.45 ? P[3] : v < 0.8 ? P[2] : P[1], x, y) }
	for (let y = 0; y < 18; y++) for (let x = 0; x < 12; x++) { const nx = (x - 6) / 6, ny = (y - 9) / 9; if (nx * nx + ny * ny <= 1) z.px(Math.hypot(nx, ny) > 0.8 ? P[2] : P[3], x, y) }
	z.selout(); z.save('tambor.png')

	z = canvas(30, 18)                                            // capitel caído (de lado)
	z.rect(P[3], 0, 0, 30, 5); z.rect(P[4], 0, 0, 30, 1); z.rect(P[1], 0, 4, 30, 1)          // ábaco
	for (let y = 5; y < 14; y++) { const w = 26 - (y - 5); z.rect(P[2], 15 - w / 2, y, w, 1); z.px(P[3], 15 - w / 2, y) }
	for (const cx of [4, 26]) { for (let y = 5; y < 11; y++) for (let x = -3; x <= 3; x++) if (Math.hypot(x, y - 8) <= 3) z.px(Math.hypot(x, y - 8) < 1.5 ? P[1] : P[3], cx + x, y) }  // volutas
	z.rect(P[2], 9, 14, 12, 4); z.rect(P[1], 9, 17, 12, 1)
	z.px(FO[4], 3, 0); z.px(FO[4], 4, 0); z.px(FO[3], 4, 1)
	z.selout(); z.save('capitel.png')
}

// ================================================================== vigia em ruína (V04)
// Sala V04: 1280x768, chão em y = 704. A subida do graybox vira um posto de vigia romano:
//   escada_sobe.png    288x100  degraus 64..352 (topos 672/640/608), maciços até o chão
//   muro_passagem.png  320x132  muro de 128 (352..672, topo 576) com dois arcos no pé
//   arco_ligacao.png    96x40   arco entre o muro e a torre (672..768, topo 544)
//   torre_vigia.png    224x238  torre (768..992); o topo em ruína é o mirante (linha 42 = 512),
//                               seteiras, hera, porta em arco no pé

// Vão em arco: limpa a abertura e põe as aduelas em volta (luz de oeste).
function vaoArco(z, cx, topo, larg, fundo) {
	const r = larg / 2, cy = topo + r
	for (let y = topo - 7; y < fundo; y++) for (let x = Math.floor(cx - r - 7); x <= cx + r + 7; x++) {
		const dx = x - cx, dy = y - cy, d = dy < 0 ? Math.hypot(dx, dy) : Math.abs(dx)
		if (d < r) z.clear(x, y)
		else if (d < r + 6 && z.get(x, y) >= 0) {
			const ang = Math.atan2(dy, dx), seg = Math.floor((ang + Math.PI) / (Math.PI / 8))
			let c = dy < 0 ? (seg % 2 ? P[3] : P[2]) : P[2]
			if (d < r + 1.2) c = P[1]
			if (dx < 0 && d > r + 4.5) c = P[4]
			z.px(c, x, y)
		}
	}
}

{
	const W = 288, H = 100, z = canvas(W, H)
	alvenaria(z, 0, 0, W, 97, x => x < 96 ? 64 : x < 192 ? 32 : 0, 6111)
	for (const [x, y] of [[96, 32], [192, 0]]) z.rect(P[1], x - 3, y + 2, 3, 30)        // sombra do degrau de cima
	z.rect(P[1], 0, 96, W, 1)
	for (const x of [14, 70, 160, 250]) tufo(z, x, 99, 5)
	lascas(z, 90, 6112)
	z.selout(new Set([FO[2], FO[3], FO[4], FO[5]]))
	z.save('escada_sobe.png')
}
{
	const W = 320, H = 132, z = canvas(W, H)
	alvenaria(z, 0, 0, W, 129, () => 0, 6121)
	z.rect(P[2], 0, 6, W, 1)                                                              // fiada saliente
	vaoArco(z, 96, 44, 76, 129); vaoArco(z, 232, 44, 76, 129)
	for (const x of [20, 160, 300]) tufo(z, x, 131, 5)
	lascas(z, 160, 6122)
	z.selout(new Set([FO[2], FO[3], FO[4], FO[5]]))
	z.save('muro_passagem.png')
}
{
	const W = 96, H = 40, z = canvas(W, H)
	alvenaria(z, 0, 0, W, H, () => 0, 6131)
	vaoArco(z, 48, 16, 72, H)
	lascas(z, 30, 6132)
	z.selout(new Set([FO[2], FO[3], FO[4], FO[5]]))
	z.save('arco_ligacao.png')
}
{
	const W = 224, H = 238, T = 42, z = canvas(W, H)
	// Topo plano em ruína (o mirante): todo ele é piso, então nada sobe acima da linha T.
	alvenaria(z, 0, 0, W, H - 4, () => T, 6141)
	// Seteiras e a porta em arco no pé.
	for (const [x, y] of [[60, 80], [160, 80], [110, 120]]) { z.rect(P[0], x, y, 3, 16); z.px(P[1], x - 1, y); z.rect(P[4], x - 1, y + 1, 1, 15) }
	vaoArco(z, 112, 150, 52, H - 4)
	// Rachadura grande e hera pelo canto oeste.
	{ let x = 30; for (let y = T + 4; y < 150; y++) { z.px(P[0], x, y); if (y % 6 === 0) x += (y % 12 ? 1 : -1) } }
	seed = 6143
	for (let k = 0; k < 9; k++) { let x = 2 + rand(26), y = T + rand(10); const n = 20 + rand(60); for (let j = 0; j < n; j++) { z.px(j % 3 ? FO[2] : FO[3], x, y + j); if (j % 4 === 0) z.px(FO[4], x + 1, y + j); if (rand(5) === 0) x += rand(3) - 1 } }
	z.rect(P[1], 0, H - 5, W, 1)
	for (const x of [10, 60, 170, 214]) tufo(z, x, H - 1, 5)
	lascas(z, 220, 6144)
	z.selout(new Set([FO[2], FO[3], FO[4], FO[5]]))
	z.save('torre_vigia.png')
}

// ================================================================== ponte do Genuso (V03, estado da ida)
// Sala V03: 1920x768, chão em y = 704 (o leito seco do rio, camada L). A estrada sobe por
// aterros de terra com degraus de pedra até o tabuleiro (512..1408, topo 576, sólido de 32).
// Ponte romana de dois arcos rebaixados, pilar central (832..1088) com talha-mar.
//   ponte.png          896x144  parapeito ao fundo, tabuleiro, dois arcos e o pilar (y0 = 564)
//   aterro_oeste.png   384x132  degraus 128..512 (topos 672/640/608/576) sobre aterro de terra
//   aterro_leste.png   384x132  degraus 1408..1792 (topos 576/608/640/672)
//   pedras_secas.png    96x36   pedras do leito sobre os sólidos 640..736 e 1184..1280 (topo 672)
//   cascalho_topo.png   64x18   leito de seixos sob a ponte (topo na linha 4, repete em x)
//   rio.png            256x40   o rio ao fundo, estreito na estação seca (4 quadros de 64x40)
//   juncos.png          40x30   juncos da margem

// Ponte: arcos com intradorso em meia elipse rebaixada (fecho na linha 48, nascença no chão).
{
	const W = 896, H = 144, z = canvas(W, H)
	const DECK = 12, BASE = 140
	const intr = (x, x0, x1) => { const c = (x0 + x1) / 2, hw = (x1 - x0) / 2, u = (x - c) / hw; return Math.abs(u) >= 1 ? BASE : BASE - 92 * Math.sqrt(1 - u * u) }
	const ARCOS = [[0, 320], [576, 896]]
	alvenaria(z, 0, 0, W, H - 3, () => 0, 6211)
	// Parapeito do lado de lá (atrás do jogador): um tom abaixo e com falhas.
	const um = new Map([[P[5], P[3]], [P[4], P[2]], [P[3], P[2]], [P[2], P[1]], [P[1], P[0]]])
	for (let y = 0; y < DECK; y++) for (let x = 0; x < W; x++) { const c = z.get(x, y); if (um.has(c)) z.px(um.get(c), x, y) }
	seed = 6212
	for (let k = 0; k < 7; k++) { const x = rand(W - 40), w = 16 + rand(28); for (let y = 0; y < 4 + rand(7); y++) for (let i = 0; i < w - y; i++) z.clear(x + i + Math.floor(y / 2), y) }
	// Cornija do tabuleiro.
	z.rect(P[5], 0, DECK, W, 1); z.rect(P[4], 0, DECK + 1, W, 2); z.rect(P[1], 0, DECK + 5, W, 1); z.rect(P[2], 0, DECK + 31, W, 1)
	// Arcos: vão aberto, aduelas em leque com a chave.
	for (const [x0, x1] of ARCOS) {
		const c = (x0 + x1) / 2
		for (let x = x0; x < x1; x++) {
			const yi = intr(x, x0, x1)
			for (let y = Math.ceil(yi); y < H; y++) z.clear(x, y)
			for (let y = Math.max(DECK + 32, Math.floor(yi - 11)); y < yi; y++) {
				const seg = Math.floor((x - x0) / 14)
				let cor = seg % 2 ? P[3] : P[4]
				if (y >= yi - 1.5) cor = P[1]
				if (y < yi - 10) cor = P[2]
				if (Math.abs(x - c) < 7) cor = P[5]
				z.px(cor, x, y)
			}
		}
	}
	// Pilar: talha-mar visto de frente (faixa clara com o chapéu em pirâmide) e manchas de cheia.
	const PX = 320, PW = 256, TX = PX + 100, TW = 56
	for (let y = 84; y < BASE; y++) for (let x = TX; x < TX + TW; x++) {
		const u = (x - TX) / TW
		let c = u < 0.5 ? (u < 0.06 ? P[4] : P[3]) : (u > 0.92 ? P[1] : P[2])
		if ((y - 84) % 13 === 12) c = P[1]                                                    // fiadas
		else if (hash(x >> 2, (y - 84) / 13 | 0) < 0.25) c = u < 0.5 ? P[2] : P[3]
		z.px(c, x, y)
	}
	for (let k = 0; k < 20; k++) { const y = 84 - Math.round(k * 0.7); z.rect(P[3], TX + k, y, TW / 2 - k, 1); z.rect(P[2], TX + TW / 2, y, Math.max(0, TW / 2 - k), 1); z.px(P[5], TX + k, y) }
	for (let y = 112; y < BASE; y++) for (let x = 0; x < W; x++) { const c = z.get(x, y); if (c >= 0 && hash(x >> 1, y >> 2) < 0.55 && um.has(c)) z.px(um.get(c), x, y) }
	for (let x = 0; x < W; x++) if (z.get(x, 111) >= 0 && hash(x, 111) < 0.5) z.px(FO[3], x, 111)   // linha da cheia com limo
	// Pé no leito.
	for (const x of [PX + 10, PX + 60, PX + 200, PX + 240]) tufo(z, x, H - 1, 4)
	lascas(z, 260, 6213)
	z.selout(new Set([FO[2], FO[3], FO[4], FO[5]]))
	z.save('ponte.png')
}

// Aterro: terra com degraus de pedra (meio-fio de 6 px em cada piso) e a cabeceira de cantaria
// junto à ponte. `topo` dá a linha de cada piso.
function aterro(nome, topo, cabeceira) {
	const W = 384, H = 132, z = canvas(W, H); seed = nome.length * 97
	for (let x = 0; x < W; x++) {
		const t = topo(x)
		z.rect(L[2], x, t, 1, H - t)
		for (let y = t + 6; y < H; y++) {
			const fundo = (y - t) / 60
			if (fundo > 0.5 && hash(x, y) < Math.min(0.85, fundo - 0.4) && (x + y) % 2 === 0) z.px(L[1], x, y)   // escurece para baixo
			else if (hash(x, y) < 0.12) z.px([L[1], L[3]][(x + y) & 1], x, y)
		}
		// Capim pendendo do meio-fio e manchas de grama no talude.
		const franja = 2 + Math.floor(hash(x >> 1, t) * 5)
		for (let j = 0; j < franja; j++) z.px(j < franja - 1 ? FO[2] : FO[1], x, t + 7 + j)
		if (hash(x >> 1, 3) < 0.25) z.px(FO[3], x, t + 7)
	}
	for (let k = 0; k < 22; k++) {
		const x = rand(W), t = topo(x), y = t + 14 + rand(Math.max(1, H - t - 24)), r = 3 + rand(5)
		for (let j = -r; j <= r; j++) for (let i = -r * 2; i <= r * 2; i++) if (i * i / 4 + j * j <= r * r && hash(x + i, y + j) < 0.7) z.px(j < 0 ? FO[3] : FO[2], x + i, y + j)
	}
	// Meio-fio de pedra em cada piso e o espelho de pedra do degrau.
	for (let x = 0; x < W; x++) {
		const t = topo(x)
		const bloco = Math.floor((x + 5) / 24), tom = hash(bloco, t) < 0.3 ? P[2] : P[3]
		z.rect(tom, x, t, 1, 6); z.px(P[5], x, t); z.px(P[4], x, t + 1); z.px(P[1], x, t + 6)
		if ((x + 5) % 24 === 0) z.rect(P[1], x, t + 1, 1, 5)
		const tv = topo(x - 1)
		if (tv !== undefined && tv !== t) { const a = Math.min(t, tv), b = Math.max(t, tv); z.rect(P[2], x, a, 2, b - a + 6); z.rect(P[4], x, a, 1, b - a) }
	}
	// Pedras soltas e capim no talude.
	for (const [x, y] of [[20, 118], [70, 112], [150, 96], [200, 120], [250, 112], [300, 70], [330, 100], [110, 124]]) pedra(z, x, Math.max(topo(x) + 14, y), 10 + rand(12), 6 + rand(4))
	for (let x = 6; x < W - 6; x += 8 + rand(10)) tufo(z, x, topo(x) - 1, 4 + rand(4))
	// Cabeceira de cantaria junto à ponte.
	const cx = cabeceira
	alvenaria(z, cx, 0, 16, H - 4, () => 0, 6221)
	z.rect(P[1], cx + (cx ? 0 : 15), 0, 1, H - 4)
	z.selout(new Set([L[2], L[1], L[3], FO[2], FO[3], FO[4], FO[5]]))
	z.save(nome)
}
aterro('aterro_oeste.png', x => x < 96 ? 96 : x < 192 ? 64 : x < 288 ? 32 : 0, 368)
aterro('aterro_leste.png', x => x < 96 ? 0 : x < 192 ? 32 : x < 288 ? 64 : 96, 0)

{
	const z = canvas(96, 36); seed = 6231
	pedra(z, 4, 4, 56, 32); pedra(z, 44, 6, 48, 30); pedra(z, 76, 16, 18, 20); pedra(z, 0, 22, 14, 14)
	for (const x of [30, 62]) tufo(z, x, 35, 4)
	z.selout(new Set([FO[2], FO[3], FO[4], FO[5]]))
	z.save('pedras_secas.png')
}
{
	const z = canvas(64, 18); seed = 6241
	z.rect(L[2], 0, 4, 64, 14); z.rect(L[3], 0, 4, 64, 1)
	for (let i = 0; i < 46; i++) { const x = rand(64), y = 4 + rand(12), w = 2 + rand(3); z.rect([P[2], P[3], P[1]][rand(3)], x, y, w, 2); z.px(P[4], x, y) }
	for (let i = 0; i < 30; i++) z.px(L[1], rand(64), 6 + rand(12))
	z.save('cascalho_topo.png')
}
// Rio ao fundo: faixa de água entre a margem de lá e o leito; brilhos do céu que correm.
{
	const W = 64, H = 40, z = canvas(W * 4, H)
	for (let q = 0; q < 4; q++) {
		const ox = q * W
		z.rect(L[2], ox, 0, W, 6); z.rect(FO[2], ox, 0, W, 2)                         // margem de lá
		for (let x = 0; x < W; x++) { if (hash(x, 1) < 0.5) z.px(FO[3], ox + x, 0) }
		for (let y = 6; y < H; y++) {
			const v = (y - 6) / (H - 6)
			for (let x = 0; x < W; x++) {
				let c = v < 0.15 ? MA[1] : v < 0.5 ? MA[2] : v < 0.85 ? MA[3] : MA[2]
				const fase = (x + q * 16) % W
				if ((y % 5 === 2) && hash(fase >> 2, y) < 0.25) c = v < 0.5 ? MA[3] : MA[4]
				if ((y % 7 === 4) && hash(fase >> 3, y) < 0.12) c = RE[0]
				if ((y % 9 === 1) && hash(fase >> 3, y + 1) < 0.06 && v > 0.4) c = RE[1]
				z.px(c, ox + x, y)
			}
		}
		z.rect(P[2], ox, 6, W, 1)                                                      // sombra da margem na água
	}
	z.save('rio.png')
}
{
	const z = canvas(40, 30); seed = 6251
	for (let i = 0; i < 16; i++) {
		const x = 3 + rand(34), h = 12 + rand(17), incl = (rand(5) - 2) * 0.15
		for (let j = 0; j < h; j++) z.px(j > h - 5 ? (incl < 0 ? FO[4] : FO[3]) : FO[2], x + Math.round(incl * j), 29 - j)
		if (rand(3) === 0) { z.rect(C[3], x + Math.round(incl * h) - 1, 29 - h, 2, 4); z.px(C[4], x + Math.round(incl * h) - 1, 29 - h) }  // taboa
	}
	z.selout(new Set([FO[2], FO[3], FO[4]]))
	z.save('juncos.png')
}
