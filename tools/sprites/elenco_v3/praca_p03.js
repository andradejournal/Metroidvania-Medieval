// Gerador das peças da P03 (Praça de Dirráquio, Prólogo). Requer só Node.js.
// Mesmo padrão e mesmas cores de cais_p01.js (rampas do elenco e do cais V3, todas da
// paleta de raster.js), fora de palette.py: exceção aceita pelo dono para o porto.
//   lajes_topo.png      64x14   lajeado da praça (topo do chão), repete em x; o corpo
//                               do chão continua com cantaria.png do cais jogável
//   portal_oeste.png   120x144  muro do armazém com o portal da saída oeste (para a P02),
//                               portas de madeira abertas; quina leste na sombra
//   muro_oeste.png     120x56   o mesmo muro acima do portal (repete em y, fiadas de 14)
//   arcada_vao.png      96x152  um vão da arcada (pilar a oeste + arco pleno), repete em x;
//                               telhado de telhas e cornija no alto, sem colisão
//   arcada_fim.png      14x152  pilar que fecha a arcada a leste
//   nicho.png           28x44   nicho na parede do fundo da arcada: ícone e duas velas
//   estandarte.png     112x42   estandarte discreto pendurado, 8 quadros de 14 (8 FPS)
//   banco.png           40x10   banco de pedra
//   patamar.png        128x32   patamar baixo de cantaria (o sólido do graybox, 448..576)
//   bau.png             30x20   baú de viagem com cintas de ferro (bagagem das delegações)
//   fardos.png          36x16   fardos de dormir enrolados e um alforje de couro
//   marco.png           16x44   marco miliário da Via Egnatia, na saída leste
//   fachadas.png       640x144  casario da cidade (parallax L4, repete em x), com uma
//                               abertura para o porto: mastros atrás de um parapeito
// Uso: node tools/sprites/elenco_v3/praca_p03.js
const fs = require('fs'), zip = require('zlib'), path = require('path')
const OUT = path.join(__dirname, '../../../assets/environment/praca_p03/')
fs.mkdirSync(OUT, { recursive: true })

// ------------------------------------------------------------------ paleta (rampas V3)
// Iguais às de cais_p01.js, mais `frio` e `azul` (também da paleta de raster.js).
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
}
const RAMPA_DE = new Map()
for (const [nome, r] of Object.entries(RAMPAS)) r.forEach((c, i) => { if (!RAMPA_DE.has(c)) RAMPA_DE.set(c, [nome, i]) })
const M = RAMPAS.madeira, C = RAMPAS.casco, P = RAMPAS.pano, V = RAMPAS.vermelho, S = RAMPAS.sombra
const K = RAMPAS.cantaria, F = RAMPAS.longe, JAN = RAMPAS.janela[0], FR = RAMPAS.frio, AZ = RAMPAS.azul, PE = RAMPAS.pele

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

// Muro em fiadas de 14 px (12 de pedra + 2 de junta), como cantaria.png e arco_leste.png.
function muro(z, x0, x1, y0, y1, tons = [K[3], K[2], K[2]]) {
	z.rect(K[0], x0, y0, x1 - x0, y1 - y0)
	for (let y = y0; y < y1; y += 14) {
		let x = x0 - rand(20)
		while (x < x1) {
			const w = 14 + rand(14), a = Math.max(x, x0), b = Math.min(x + w, x1)
			if (b - a > 0) { z.rect(tons[rand(tons.length)], a, y, b - a, Math.min(12, y1 - y)); z.rect(K[4], a, y, b - a, 1) }
			x += w + 2
		}
	}
}

// Aduelas de um arco pleno (anel de `esp` px a partir do raio r), como o arco_leste da P01:
// cortadas a cada 15 graus, tons alternados, sol de oeste no intradorso.
function aduelas(z, cx, yi, r, esp = 10) {
	for (let y = 0; y <= yi; y++) for (let x = 0; x < z.w; x++) {
		const dx = x + 0.5 - cx, dy = y + 0.5 - yi, d = Math.hypot(dx, dy)
		if (d < r || d >= r + esp) continue
		const ang = Math.atan2(-dy, dx) * 180 / Math.PI, seg = Math.floor((ang + 7.5) / 15)
		const junta = Math.abs((ang + 7.5) % 15) < 15 / (d * 0.9)
		let c = seg === 6 ? K[4] : seg % 2 ? K[3] : K[4]
		if (d < r + 1) c = K[1]
		else if (d >= r + esp - 1) c = K[0]
		else if (junta) c = K[0]
		else if (d < r + 2 && ang > 100) c = K[5]
		z.px(c, x, y)
	}
	// Chave do arco.
	z.rect(K[0], cx - 5, yi - r - esp - 3, 11, esp + 4); z.rect(K[4], cx - 4, yi - r - esp - 2, 9, esp + 2); z.rect(K[5], cx - 4, yi - r - esp - 2, 9, 2)
}

// ------------------------------------------------------------------ lajeado da praça
// Topo do chão visto de lado: borda das lajes (topo claro onde se pisa, faces de 6 px com
// juntas desencontradas), sombra e uma fiada de pedra miúda de assentamento. Junta em
// x = 0 para repetir sem emenda. Abaixo dele vem a cantaria.png do cais.
{
	const W = 64, H = 14, z = canvas(W, H); seed = 3101
	z.rect(K[0], 0, 0, W, H)
	z.rect(K[5], 0, 0, W, 1)
	let x = 1
	for (const w of [13, 9, 17, 11, 9]) {
		z.rect(K[4], x, 1, w, 1); z.rect([K[3], K[3], K[2]][rand(3)], x, 2, w, 5)
		z.px(K[5], x, 1)                                                     // canto gasto ao sol
		if (rand(2)) z.rect(K[2], x + 2 + rand(w - 4), 4, 2, 1)             // desgaste
		x += w + 1
	}
	z.rect(K[1], 0, 7, W, 1)
	x = -3
	while (x < W) {
		const w = 4 + rand(5), a = Math.max(x, 0), b = Math.min(x + w, W)
		if (b > a) { z.rect([K[2], K[1], K[2]][rand(3)], a, 8, b - a, 5); z.rect(K[3], a, 8, b - a, 1) }
		x += w + 1
	}
	z.rect(K[0], 0, 0, 1, 7)                                                 // junta da emenda
	z.save('lajes_topo.png')
}

// ------------------------------------------------------------------ portal do armazém (oeste)
// Muro do armazém da P02 com um arco largo; no vão, as portas de madeira abertas para
// dentro e o interior escuro com caixas empilhadas e uma lanterna. A quina leste do muro
// (x 108..119) fica na sombra: o sol vem do oeste.
function quinaLeste(z, x0, y0, y1) {
	z.rect(K[0], x0, y0, 12, y1 - y0)
	for (let y = y0, r = 0; y < y1; y += 14, r++) {
		const w = r % 2 ? 6 : 10
		z.rect(K[2], x0, y, w, Math.min(12, y1 - y)); z.rect(K[3], x0, y, w, 1)
		z.rect(K[1], x0 + w - 2, y + 1, 2, Math.min(11, y1 - y - 1))
	}
}
{
	const W = 120, H = 144, z = canvas(W, H); seed = 3102
	const cx = 54, r = 34, yi = 74                                           // vão de 68 x 104
	muro(z, 0, 108, 0, H)
	quinaLeste(z, 108, 0, H)
	const dentro = (x, y) => (y >= yi && Math.abs(x + 0.5 - cx) < r) || ((x + 0.5 - cx) ** 2 + (y + 0.5 - yi) ** 2 < r * r)
	for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) if (dentro(x, y)) {
		const d = Math.min(x - (cx - r), cx + r - 1 - x, y < yi ? r - Math.hypot(x + 0.5 - cx, y + 0.5 - yi) : 99)
		z.px(d < 3 ? S[3] : d < 8 ? S[2] : d < 14 ? S[1] : S[0], x, y)
	}
	// Interior: caixas empilhadas, viga do telhado, lanterna acesa e o chão de tábuas.
	z.rect(S[2], cx - 30, yi - 10, 60, 2)
	for (const [x, y, w, h] of [[cx - 22, H - 30, 16, 14], [cx - 20, H - 44, 13, 14], [cx + 4, H - 24, 18, 12], [cx - 6, H - 22, 10, 10]]) {
		z.rect(S[2], x, y, w, h); z.rect(S[3], x, y, w, 1); z.rect(S[1], x + Math.floor(w / 2), y + 1, 1, h - 1)
	}
	z.rect(S[3], cx + 12, yi - 8, 1, 12); z.rect(M[2], cx + 10, yi + 4, 5, 6); z.rect(M[6], cx + 11, yi + 5, 3, 4); z.px(M[7], cx + 12, yi + 6)
	for (let k = 1; k < 4; k++) { z.px(M[1], cx + 12 - k * 3, yi + 7); z.px(M[1], cx + 12 + k * 3, yi + 7) }   // brilho fraco na parede
	z.rect(S[3], cx - r + 2, H - 6, 2 * r - 4, 6); z.rect(M[1], cx - r + 6, H - 6, 2 * r - 12, 1)
	// Portas abertas para dentro: folhas de tábuas vistas de quina, junto aos batentes.
	for (const [x0, lado] of [[cx - r, 1], [cx + r - 9, -1]]) {
		for (let y = yi - 6; y < H - 2; y++) {
			const w = 9
			for (let k = 0; k < w; k++) {
				const c = k === (lado > 0 ? 0 : w - 1) ? M[3] : k % 3 === 2 ? M[0] : (lado > 0 ? M[2] : M[1])
				z.px(c, x0 + k, y)
			}
		}
		z.rect(FR[3], x0, yi + 6, 9, 2); z.rect(FR[3], x0, H - 22, 9, 2)   // ferragens
	}
	aduelas(z, cx, yi, r, 10)
	for (const x0 of [cx - r - 6, cx + r - 4]) { z.rect(K[0], x0, yi - 5, 10, 6); z.rect(K[4], x0, yi - 5, 10, 4); z.rect(K[5], x0, yi - 5, 10, 1) }
	for (let y = yi + 1; y < H; y++) { z.px(K[4], cx - r - 1, y); z.px(K[1], cx + r, y) }
	z.rect(S[1], 0, H - 1, 108, 1)
	z.save('portal_oeste.png')
}
{
	const W = 120, H = 56, z = canvas(W, H); seed = 3103
	muro(z, 0, 108, 0, H)
	quinaLeste(z, 108, 0, H)
	z.save('muro_oeste.png')
}

// ------------------------------------------------------------------ arcada
// Pórtico da praça (fundo da camada jogável, sem colisão): telhado de telhas, cornija com
// dentículos, arcos plenos em pilares quadrados com capitel e base. No vão, a parede do
// fundo na sombra, mais escura junto ao pilar (a sombra dele cai para leste) e no alto.
const AH = 152, AYI = 72, AR = 41, PW = 14
function telhado(z, x0, x1) {
	for (let x = x0; x < x1; x++) {
		const tel = x % 6
		for (let y = 0; y < 8; y++) {
			let c = tel < 2 ? C[4] : tel < 4 ? C[3] : C[2]
			if (y === 0) c = tel < 3 ? C[5] : C[4]
			if (y >= 6) c = tel < 3 ? C[2] : C[1]
			if (y === 7) c = C[0]
			z.px(c, x, y)
		}
	}
	z.rect(K[5], x0, 8, x1 - x0, 1); z.rect(K[4], x0, 9, x1 - x0, 3); z.rect(K[1], x0, 12, x1 - x0, 1)
	for (let x = x0; x < x1; x += 3) { z.rect(K[3], x, 13, 2, 2); z.rect(K[0], x + 2, 13, 1, 2) }
	z.rect(K[0], x0, 15, x1 - x0, 1)
}
function pilar(z, x0, sombraLeste) {
	for (let y = AYI; y < AH; y++) {
		z.rect(K[3], x0, y, PW, 1); z.px(K[5], x0, y); z.px(K[4], x0 + 1, y)
		z.rect(K[2], x0 + PW - 4, y, 4, 1); z.px(sombraLeste ? K[0] : K[1], x0 + PW - 1, y)
	}
	for (let y = AYI + 16; y < AH - 8; y += 16) z.rect(K[1], x0 + 1, y, PW - 2, 1)   // juntas do fuste
	z.rect(K[0], x0, AYI - 6, PW, 7); z.rect(K[4], x0, AYI - 6, PW, 4); z.rect(K[5], x0, AYI - 6, PW, 1)   // capitel
	z.rect(K[3], x0 + 1, AYI - 2, PW - 2, 2)
	z.rect(K[0], x0, AH - 7, PW, 7); z.rect(K[3], x0, AH - 6, PW, 5); z.rect(K[4], x0, AH - 6, PW, 1); z.px(K[5], x0, AH - 6)   // base
}
{
	const W = 96, z = canvas(W, AH); seed = 3104
	const cx = PW + AR, dentro = (x, y) => y > 15 && ((y >= AYI && x >= PW) || ((x + 0.5 - cx) ** 2 + (y + 0.5 - AYI) ** 2 < AR * AR))
	muro(z, 0, W, 16, AH)
	for (let y = 0; y < AH; y++) for (let x = 0; x < W; x++) if (dentro(x, y)) {
		// Parede do fundo em fiadas escuras, com chão de lajes ao pé.
		const fi = (y - 16) % 14, alto = y < AYI - 10 ? 2 : y < AYI + 6 ? 1 : 0, junto = x < PW + 7 ? 1 : 0
		let c = fi >= 12 ? K[0] : ((Math.floor((y - 16) / 14) * 7 + x) % 23 === 0 ? K[0] : K[2])
		if (alto + junto >= 2) c = fi >= 12 ? S[1] : S[3]
		else if (alto + junto === 1) c = fi >= 12 ? K[0] : K[1]
		if (y >= AH - 5) c = y === AH - 5 ? K[3] : K[2]
		z.px(c, x, y)
	}
	telhado(z, 0, W)
	aduelas(z, cx, AYI, AR, 8)
	pilar(z, 0, false)
	z.save('arcada_vao.png')
}
{
	const z = canvas(PW, AH); seed = 3105
	muro(z, 0, PW, 16, AYI - 6)
	telhado(z, 0, PW)
	pilar(z, 0, true)
	z.rect(K[1], PW - 2, 16, 2, AYI - 22); z.rect(K[0], PW - 1, 0, 1, AH)
	z.save('arcada_fim.png')
}

// ------------------------------------------------------------------ nicho com ícone
// Recesso de topo redondo na parede do fundo da arcada: moldura de pedra com sol de
// oeste, ícone pequeno (fundo de ouro, Theotokos de manto azul e auréola) e duas velas
// no peitoril. Ícone original e simples, sem copiar composição.
{
	const W = 28, H = 44, z = canvas(W, H)
	const cx = 14, yt = 13, r = 12
	const dentro = (x, y, rr) => (y >= yt && Math.abs(x + 0.5 - cx) < rr) || ((x + 0.5 - cx) ** 2 + (y + 0.5 - yt) ** 2 < rr * rr)
	for (let y = 0; y < 38; y++) for (let x = 0; x < W; x++) {
		if (dentro(x, y, r + 2)) z.px(x < cx - r + 1 ? K[5] : x < cx ? K[4] : K[3], x, y)
		if (dentro(x, y, r)) z.px(x < cx - r + 3 || y < 6 ? S[1] : S[2], x, y)
	}
	// Ícone: tábua de ouro, borda escura, figura de manto azul com auréola.
	z.rect(M[1], 8, 8, 13, 19); z.rect(M[5], 9, 9, 11, 17); z.rect(M[6], 9, 9, 4, 17)
	z.rect(M[7], 12, 11, 5, 5); z.rect(PE[4], 13, 12, 3, 3); z.px(PE[3], 15, 14)
	for (let y = 15; y < 25; y++) { const m = Math.min(4, 1 + Math.floor((y - 15) / 2)); z.rect(AZ[1], 14 - m, y, 2 * m + 1, 1) }
	z.rect(AZ[2], 12, 16, 2, 8); z.rect(AZ[0], 17, 18, 1, 7); z.rect(V[3], 13, 15, 3, 1)
	// Peitoril e velas acesas.
	z.rect(K[0], 1, 37, 26, 7); z.rect(K[4], 1, 37, 26, 4); z.rect(K[5], 1, 37, 26, 1); z.rect(K[2], 2, 41, 24, 2)
	for (const x of [7, 20]) {
		z.rect(P[5], x, 32, 2, 5); z.px(P[6], x, 32); z.px(P[3], x + 1, 35); z.px(S[1], x, 31)
		z.px(V[5], x, 30); z.px(M[7], x, 29); z.px(M[6], x, 28); z.px(K[4], x + 1, 29); z.px(K[4], x - 1, 29)   // chama e brilho
	}
	z.rect(S[3], 7, 25, 1, 2); z.rect(S[3], 20, 25, 1, 2)                       // fuligem
	z.save('nicho.png')
}

// ------------------------------------------------------------------ estandarte
// Pano vermelho gasto com cruz de ouro, pendurado de uma haste curta; ponta em cauda de
// andorinha. 8 quadros: a parte de baixo balança até 2 px (cada quadro é desenhado, não
// deformado a partir de outro). Contraluz quente na borda oeste.
{
	const QW = 14, H = 42, NQ = 8, z = canvas(QW * NQ, H)
	const balanco = [0, 0.5, 1, 1.5, 2, 1.5, 1, 0.5]
	for (let q = 0; q < NQ; q++) {
		const ox = q * QW, dx = y => Math.round(balanco[q] * ((y - 3) / 36) ** 2)
		z.rect(M[2], ox, 1, QW, 2); z.rect(M[4], ox, 1, QW, 1); z.px(M[6], ox, 1); z.rect(M[1], ox + QW - 1, 0, 1, 4)
		for (let y = 3; y < H; y++) {
			const d = dx(y), cauda = y > 34 ? y - 34 : 0
			for (let x = 2; x < 12; x++) {
				if (cauda && Math.abs(x + 0.5 - 7) < cauda * 0.8) continue    // corte da cauda
				let c = x === 2 ? V[5] : x < 5 ? V[4] : x > 9 ? V[2] : V[3]
				if (y === 3) c = V[2]
				if ((y - 3) % 11 === 10 && x > 3) c = V[2]                     // dobras horizontais
				z.px(c, ox + x + d, y)
			}
		}
		// Cruz de ouro e friso.
		const d0 = dx(16)
		z.rect(M[5], ox + 6 + d0, 9, 2, 14); z.rect(M[5], ox + 4 + d0, 13, 6, 2); z.rect(M[6], ox + 6 + d0, 9, 1, 14)
		for (let x = 3; x < 11; x++) z.px(M[4], ox + x + dx(6), 6)
	}
	z.selout(new Set([...M]))
	z.save('estandarte.png')
}

// ------------------------------------------------------------------ banco de pedra
{
	const W = 40, H = 10, z = canvas(W, H)
	z.rect(K[3], 0, 0, W, 5); z.rect(K[5], 1, 0, W - 2, 1); z.rect(K[4], 1, 1, W - 2, 2); z.rect(K[2], 1, 3, W - 2, 1); z.rect(K[1], 1, 4, W - 2, 1)
	for (const x of [2, W - 11]) { z.rect(K[2], x, 5, 9, 5); z.rect(K[4], x, 5, 1, 5); z.rect(K[1], x + 6, 5, 3, 5) }
	z.rect(S[2], 11, 5, W - 22, 1)                                            // sombra sob o assento
	z.selout(new Set([S[2]]))
	z.save('banco.png')
}

// ------------------------------------------------------------------ patamar
// Patamar baixo (128 x 32, o sólido do graybox): coroamento de pedra clara, duas fiadas de
// cantaria e uma placa rebaixada com a cruz no meio. Ponta oeste ao sol, leste na sombra.
{
	const W = 128, H = 32, z = canvas(W, H); seed = 3106
	z.rect(K[0], 0, 0, W, H)
	z.rect(K[5], 0, 0, W, 1); z.rect(K[4], 0, 1, W, 2); z.rect(K[3], 0, 3, W, 1); z.rect(K[1], 0, 4, W, 1)
	for (const [y, h, off] of [[5, 12, 0], [19, 12, -11]]) {
		let x = off
		while (x < W) {
			const w = 18 + rand(16), a = Math.max(x, 1), b = Math.min(x + w, W - 1)
			if (b > a) { z.rect([K[3], K[2]][rand(2)], a, y, b - a, h); z.rect(K[4], a, y, b - a, 1) }
			x += w + 2
		}
	}
	// Placa com a cruz.
	z.rect(K[0], 50, 8, 28, 21); z.rect(K[1], 51, 9, 26, 19); z.rect(K[4], 51, 9, 1, 19); z.rect(K[2], 52, 27, 25, 1)
	z.rect(K[3], 63, 11, 3, 15); z.rect(K[3], 57, 15, 15, 3); z.rect(K[5], 63, 11, 1, 15); z.rect(K[5], 57, 15, 6, 1)
	z.rect(K[5], 0, 0, 1, 31); z.rect(K[4], 1, 5, 1, 26)                     // quina ao sol
	z.rect(K[1], W - 3, 5, 2, 26); z.rect(K[0], W - 1, 0, 1, H)               // quina na sombra
	z.rect(S[1], 0, H - 1, W, 1)
	z.save('patamar.png')
}

// ------------------------------------------------------------------ bagagens
{
	const W = 30, H = 20, z = canvas(W, H)
	// Baú: tampa abaulada, corpo de tábuas, cintas de ferro e fechadura.
	z.rect(M[3], 1, 6, 28, 14); z.rect(M[4], 1, 6, 2, 14); z.rect(M[2], 25, 6, 4, 14)
	for (let y = 10; y < 20; y += 4) z.rect(M[2], 3, y, 22, 1)
	for (let x = 2; x < 28; x++) { const t = Math.round(2 * Math.sin(Math.PI * (x - 1) / 27)); z.rect(M[4], x, 4 - t, 1, 2 + t); z.px(M[5], x, 4 - t) }
	z.rect(M[1], 1, 6, 28, 1)
	for (const x of [6, 22]) { z.rect(FR[3], x, 2, 2, 18); z.px(FR[5], x, 3); z.px(FR[5], x, 12) }
	z.rect(FR[2], 13, 7, 4, 4); z.rect(M[6], 14, 8, 2, 2)
	z.selout(new Set([...FR]))
	z.save('bau.png')
}
{
	const W = 36, H = 16, z = canvas(W, H)
	// Dois rolos de manta amarrados, um sobre o outro, e um alforje de couro.
	const rolo = (x, y, w, r, tons) => {
		// Corpo: luz por cima, sombra por baixo. Ponta leste: elipse com a espiral da manta.
		for (let j = -r; j <= r; j++) z.rect(j < -r / 2 ? tons[3] : j < r / 3 ? tons[2] : tons[1], x, y + j, w, 1)
		const a = Math.ceil(r * 0.6)
		for (let j = -r; j <= r; j++) {
			const k = Math.round(a * Math.sqrt(1 - (j / (r + 0.5)) ** 2))
			z.rect(tons[2], x + w - k, y + j, 2 * k + 1, 1); z.px(tons[1], x + w + k, y + j)
		}
		z.px(tons[0], x + w, y); z.px(tons[0], x + w + 1, y - 1); z.px(tons[1], x + w - 1, y + 1)
		for (const s of [Math.floor(w / 4), Math.floor(2 * w / 3)]) z.rect(M[1], x + s, y - r, 2, 2 * r + 1)
	}
	rolo(1, 11, 17, 4, [P[1], P[3], P[4], P[5]])
	rolo(3, 4, 13, 3, [AZ[0], AZ[1], AZ[2], AZ[3]])
	z.rect(C[3], 25, 6, 10, 10); z.rect(C[4], 25, 6, 2, 10); z.rect(C[1], 33, 6, 2, 10)
	for (let x = 25; x < 35; x++) z.rect(C[2], x, 5, 1, 5 + (x > 27 && x < 33 ? 1 : 0))   // aba
	z.rect(C[5], 26, 5, 7, 1); z.rect(M[6], 29, 10, 2, 1); z.line(M[2], 26, 6, 31, 1); z.line(M[2], 31, 1, 34, 6)   // fivela e alça
	z.selout(new Set([M[1]]))
	z.save('fardos.png')
}

// ------------------------------------------------------------------ marco miliário
// Coluna curta de pedra sobre base quadrada, com linhas de inscrição gastas: o começo da
// Via Egnatia em Dirráquio. Sol de oeste: lado esquerdo claro, direito na sombra.
{
	const W = 16, H = 44, z = canvas(W, H)
	z.rect(K[3], 0, 36, 16, 8); z.rect(K[5], 0, 36, 16, 1); z.rect(K[4], 0, 37, 1, 7); z.rect(K[2], 12, 37, 4, 7)
	const tons = [K[5], K[4], K[4], K[4], K[3], K[3], K[3], K[3], K[2], K[2], K[2], K[1]]
	for (let y = 4; y < 36; y++) tons.forEach((c, i) => z.px(c, 2 + i, y))
	for (const y of [10, 14, 18, 22]) for (let x = 4; x < 12; x++) if ((x * 7 + y) % 5 !== 0) z.px(K[1], x, y)
	z.rect(K[4], 1, 1, 14, 3); z.rect(K[5], 1, 1, 14, 1); z.rect(K[2], 11, 2, 4, 2)
	z.rect(K[2], 3, 0, 10, 1)
	z.selout()
	z.save('marco.png')
}

// ------------------------------------------------------------------ fachadas da cidade
// Camada L4 (parallax): casario de Dirráquio, um degrau mais claro e frio que a camada
// jogável, sem os extremos de valor dos personagens. Paredes de reboco nos tons de pano e
// da cidade distante, telhados de telha de pouca inclinação, janelas pequenas (algumas
// acesas), um balcão de madeira e uma torre sineira românica. Entre x 236 e 318 a rua se
// abre para o porto: parapeito baixo e mastros. Pé na linha 143; repete em x.
{
	const W = 640, H = 144, z = canvas(W, H); seed = 3107
	const BASE = H - 1
	const paredes = [[P[3], P[4], P[2]], [F[6], F[7], F[5]], [P[2], P[3], P[1]], [F[7], P[4], F[6]]]
	const janela = (x, y, w, h, acesa) => {
		z.rect(F[2], x - 1, y - 1, w + 2, h + 2)
		z.rect(acesa ? JAN : F[1], x, y, w, h)
		if (w >= 4) { z.px(F[2], x, y); z.px(F[2], x + w - 1, y) }             // topo em arco
		z.rect(F[3], x - 1, y + h + 1, w + 2, 1)
	}
	const casa = (x0, w, h, tipo, comBalcao) => {
		const [base, luz, somb] = paredes[tipo], top = BASE - h
		z.rect(base, x0, top, w, h + 1)
		z.rect(luz, x0, top, 2, h + 1)                                        // quina ao sol (oeste)
		z.rect(somb, x0 + w - 2, top, 2, h + 1)
		z.rect(somb, x0, top, w, 3)                                           // sombra do beiral
		// Telhado de telhas, baixo: borda com dentes a cada 3 px; alguns com empena.
		const empena = rand(3) === 0
		if (empena) {
			const meio = x0 + w / 2, alt = Math.round(w / 5)
			for (let x = x0 - 2; x < x0 + w + 2; x++) {
				const yy = top - Math.round(alt * (1 - Math.abs(x + 0.5 - meio) / (w / 2 + 2)))
				for (let y = yy; y < top; y++) z.px(x < meio ? C[4] : C[3], x, y)
				z.px(x < meio ? C[5] : C[4], x, yy)
			}
		} else {
			z.rect(C[3], x0 - 2, top - 4, w + 4, 4); z.rect(C[4], x0 - 2, top - 4, w + 4, 1)
			for (let x = x0 - 2; x < x0 + w + 2; x += 3) z.px(C[2], x, top - 2)
		}
		z.rect(C[1], x0 - 2, top, w + 4, 1)
		// Janelas em andares de 26 px; porta em arco no térreo.
		for (let y = top + 9; y < BASE - 28; y += 26) {
			for (let x = x0 + 6; x + 5 < x0 + w - 4; x += 14) if (rand(4)) janela(x, y, 4, 7, rand(5) === 0)
		}
		const px = x0 + 4 + rand(Math.max(1, w - 16))
		z.rect(F[2], px - 1, BASE - 15, 10, 16); z.rect(F[1], px, BASE - 14, 8, 15); z.rect(M[1], px + 1, BASE - 12, 6, 13)
		z.px(F[2], px, BASE - 14); z.px(F[2], px + 7, BASE - 14)
		if (comBalcao) {
			const by = top + 34
			z.rect(M[2], x0 + 4, by, w - 8, 2); z.rect(M[3], x0 + 4, by, w - 8, 1)
			for (let x = x0 + 5; x < x0 + w - 4; x += 3) z.rect(M[1], x, by - 6, 1, 6)
			z.rect(M[2], x0 + 4, by - 7, w - 8, 1)
			for (let x = x0 + 8; x < x0 + w - 6; x += 10) z.line(M[1], x, by + 2, x - 3, by + 6)
		}
	}
	// Abertura para o porto: parapeito do cais e mastros de navios atracados.
	const GX0 = 236, GX1 = 318
	for (const [x, h, verga] of [[252, 92, 54], [281, 110, 74], [304, 84, 46]]) {
		z.rect(F[3], x, BASE - 22 - h, 2, h); z.rect(F[4], x, BASE - 22 - h, 1, h)
		z.line(F[3], x - 18, BASE - 22 - verga + 10, x + 16, BASE - 22 - verga - 6)
		z.line(F[2], x + 1, BASE - 22 - h, x + 22, BASE - 26)
	}
	z.rect(F[5], GX0, BASE - 22, GX1 - GX0, 23)
	for (let y = BASE - 17; y < BASE; y += 5) z.rect(F[4], GX0, y, GX1 - GX0, 1)
	z.rect(F[6], GX0, BASE - 23, GX1 - GX0, 1)
	for (let x = GX0 + 2; x < GX1; x += 6) z.rect(F[5], x, BASE - 26, 3, 3)
	// Casas: [x, largura, altura, tipo, balcão]. Torre sineira em 470.
	const casas = [[0, 58, 96, 0, false], [58, 46, 74, 1, true], [104, 70, 108, 2, false], [174, 62, 84, 3, false],
		[318, 54, 90, 1, false], [372, 66, 112, 0, true], [438, 30, 70, 2, false], [496, 58, 100, 3, false], [554, 48, 78, 0, false], [602, 38, 92, 2, true]]
	for (const [x, w, h, t, b] of casas) casa(x, w, h, t, b)
	// Torre sineira: fuste alto, dois andares de janelas geminadas, telhado de pirâmide baixa.
	{
		const x0 = 468, w = 26, top = BASE - 138
		z.rect(F[6], x0, top, w, 139); z.rect(F[7], x0, top, 2, 139); z.rect(F[5], x0 + w - 3, top, 3, 139)
		for (let y = top + 34; y < BASE; y += 34) z.rect(F[5], x0, y, w, 2)          // cornijas
		for (const y of [top + 12, top + 46]) for (const x of [x0 + 6, x0 + 15]) {
			z.rect(F[1], x, y, 5, 12); z.px(F[6], x, y); z.px(F[6], x + 4, y)
		}
		z.rect(F[7], x0 + 12, top + 12, 2, 12)                                     // colunelo
		z.rect(F[3], x0 + 7, top + 16, 3, 4); z.rect(JAN, x0 + 8, top + 50, 2, 3)  // sino, luz
		for (let k = 0; k < 9; k++) z.rect(k < 2 ? C[5] : C[3], x0 - 2 + k, top - k, w + 4 - 2 * k, 1)
		z.rect(F[3], x0 + 12, top - 15, 2, 6); z.rect(F[3], x0 + 10, top - 13, 6, 2)   // cruz
	}
	z.save('fachadas.png')
}
