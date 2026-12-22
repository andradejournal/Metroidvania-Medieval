// Gerador das peças da O01 (Portão urbano de Ócrida, Prólogo). Requer só Node.js.
// Mesmo padrão e mesmas cores de portao_p04.js e povoado_h.js (rampas do elenco e do cais
// V3, todas da paleta de raster.js; nenhuma cor nova). Ócrida se distingue de Dirráquio
// pelo aparelho: alvenaria mista bizantina (fiadas de pedra intercaladas com faixas de
// tijolo, rampa `casco`) e arcos com aduelas alternadas de pedra e tijolo.
// Sala de 1280x768, chão em y = 704; degraus do graybox em x 64..448 (y 672/640/608/576).
// Mesmo fim de tarde da H03 (céu e lago do ceu_mar ao fundo); luz de oeste.
//   muralha_o01.png    480x300  face de dentro da muralha (x 0..480, y 404..704): torre do
//                               portão a oeste com o arco da entrada (o jogador chega por
//                               ele), cortina com ameias, porta da escada da muralha na
//                               altura do patamar e a quina onde a muralha vira para trás
//   escadaria_o01.png  384x128  escadaria pública de quatro lances (x 64..448, y 576..704),
//                               atravessável por baixo no graybox: fica atrás do jogador
//   casario_o01.png    640x220  Ócrida na colina (parallax L4, repete em x; pé na linha 219):
//                               fortaleza no alto, casas em socalcos, igreja com cúpula a
//                               meia encosta; a leste as casas descem e deixam o lago à vista
//   fundo_ocrida.png   640x360  céu e lago de Ócrida para as salas O (no lugar do ceu_mar do cais,
//                               mesma altura do horizonte, linha 205): serra da Galičica na outra
//                               margem, sol baixo, reflexo no lago, barcos de pesca; repete em x
//   guarita.png         64x76   posto da guarda: telheiro de telha canal sobre esteios,
//                               banco, cavalete com lanças, escudo e lanterna
// Uso: node tools/sprites/elenco_v3/ocrida_o01.js
const fs = require('fs'), zip = require('zlib'), path = require('path')
const OUT = path.join(__dirname, '../../../assets/environment/ocrida_o01/')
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
	ceu: [0x343254, 0x544365, 0x764f6e, 0x9c5a70, 0xbd6970, 0xd77c70, 0xf19675, 0xffbb83],
	frio: [0x1e1c32, 0x2b2943, 0x393753, 0x4a4966, 0x626480, 0x8389a4],
	folha: [0x16172a, 0x1e2532, 0x283a36, 0x3a4f38, 0x56663b, 0x7c8044, 0xae9a55],
	mar: [0x281f36, 0x332a47, 0x473451, 0x645273, 0x866078],
	reflexo: [0xe07162, 0xffaf69],
	nuvem: [0x714362, 0xa95d70, 0xd47873, 0xe39179],
	sol: [0xffe2a0],
}
const RAMPA_DE = new Map()
for (const [nome, r] of Object.entries(RAMPAS)) r.forEach((c, i) => { if (!RAMPA_DE.has(c)) RAMPA_DE.set(c, [nome, i]) })
const M = RAMPAS.madeira, C = RAMPAS.casco, P = RAMPAS.pano, V = RAMPAS.vermelho, S = RAMPAS.sombra
const K = RAMPAS.cantaria, F = RAMPAS.longe, CE = RAMPAS.ceu, FE = RAMPAS.frio, FO = RAMPAS.folha
const JAN = RAMPAS.janela[0]

// ------------------------------------------------------------------ tela (igual à da P04)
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
const dome = (z, c, cx, cy, r) => { for (let y = -r; y <= 0; y++) { const w = Math.round(Math.sqrt(r * r - y * y)); z.rect(c, cx - w, cy + y, 2 * w + 1, 1) } }

// Pedra clara de Ócrida (calcário do lago, com fiadas de tijolo): tons de corpo da rampa `pano`, um degrau
// abaixo do pico para o personagem continuar sendo o ponto mais claro. ST[0] fica na junta escura.
const ST = [K[0], P[1], P[2], P[3], P[4], P[5]]

// Alvenaria mista: blocos de pedra em fiadas de 14 px (12 + junta) e, a cada `passo` px,
// uma faixa de três fiadas de tijolo (3 px + junta de 1). `escuro` desce um tom (planos de trás).
// `luz`: primeira linha de cada pedra mais clara (aresta de cima ao sol).
function mista(z, x0, y0, w, h, { escuro = 0, passo = 56, fase = 0 } = {}) {
	const pedra = [ST[3 - escuro], ST[2], ST[2 - escuro]], junta = K[0], luz = ST[4 - escuro]
	const tij = [C[3 - escuro], C[2], C[3 - escuro], C[4 - escuro]]
	z.rect(junta, x0, y0, w, h)
	let y = y0
	while (y < y0 + h) {
		if ((y - y0 + fase) % passo >= passo - 16) {
			// faixa de tijolo: 4 fiadas de 4 px (3 + junta), tijolos de 9..12 px desencontrados
			for (let k = 0; k < 4 && y < y0 + h; k++, y += 4) {
				let x = x0 - rand(12)
				while (x < x0 + w) {
					const bw = 9 + rand(4), a = Math.max(x, x0), b = Math.min(x + bw, x0 + w)
					if (b > a) z.rect(tij[rand(tij.length)], a, y, b - a, Math.min(3, y0 + h - y))
					x += bw + 1
				}
			}
			continue
		}
		let x = x0 - rand(20)
		while (x < x0 + w) {
			const bw = 14 + rand(16), a = Math.max(x, x0), b = Math.min(x + bw, x0 + w)
			if (b > a) { z.rect(pedra[rand(pedra.length)], a, y, b - a, Math.min(12, y0 + h - y)); z.rect(luz, a, y, b - a, 1) }
			x += bw + 2
		}
		y += 14
	}
}

// Arco de volta perfeita com aduelas alternadas de pedra clara e tijolo (o arco bizantino).
// (cx, ya) = centro da volta; r = raio do vão; e = espessura das aduelas.
function arco(z, cx, ya, r, e, escuro = 0) {
	for (let y = ya - r - e; y <= ya; y++) for (let x = cx - r - e; x <= cx + r + e; x++) {
		const d = Math.hypot(x - cx, y - ya)
		if (d < r || d > r + e) continue
		const ang = Math.atan2(ya - y, x - cx), k = Math.floor(ang / (Math.PI / 11))
		let c = k % 2 ? C[4 - escuro] : ST[4 - escuro]
		if (d > r + e - 1) c = K[0]
		else if (d < r + 1) c = k % 2 ? C[2] : ST[3 - escuro]
		z.px(c, x, y)
	}
}

// Ameias: merlões de `mw` com intervalos de `gap`, topo em y.
function ameias(z, x0, x1, y, mw = 14, gap = 8, escuro = 0) {
	for (let x = x0 + 2; x + mw <= x1; x += mw + gap) {
		z.rect(K[0], x, y, mw, 14); z.rect(ST[3 - escuro], x + 1, y + 1, mw - 2, 12)
		z.rect(ST[4 - escuro], x + 1, y + 1, mw - 2, 1); z.rect(ST[4 - escuro], x + 1, y + 1, 1, 12)
		z.rect(C[3], x + 1, y + 7, mw - 2, 2)                                   // tijolo no meio do merlão
	}
	z.rect(K[0], x0, y + 14, x1 - x0, 3); z.rect(ST[4 - escuro], x0, y + 14, x1 - x0, 1)   // cordão
}

// ------------------------------------------------------------------ muralha
// x 0..480, y 404..704 (linha 0 = y 404; chão na linha 300). Patamar da escadaria em
// y 576 = linha 172 (x 352..448). Torre do portão x 0..120, cortina 120..468, quina
// (muralha virando para trás, na sombra) 468..480.
{
	const W = 480, H = 300, z = canvas(W, H); seed = 1018
	const TT = 0, CT = 64                                                   // topos: torre e cortina
	// Cortina: um tom abaixo da torre (a torre avança).
	mista(z, 120, CT + 17, 348, H - CT - 17, { escuro: 1, fase: 20 })
	ameias(z, 120, 468, CT, 14, 8, 1)
	// Quina: a muralha vira para o fundo; face lateral na sombra, sem luz.
	for (let y = CT + 10; y < H; y++) for (let x = 468; x < W; x++) z.px((y + x) % 5 ? S[2] : S[1], x, y)
	z.rect(K[1], 468, CT + 10, 12, 4); z.rect(S[3], 468, CT + 10, 1, H - CT - 10)
	// Torre do portão.
	mista(z, 0, TT + 17, 120, H - TT - 17, { fase: 0 })
	ameias(z, 0, 120, TT, 16, 8, 0)
	for (let y = TT + 14; y < H; y++) { z.px(K[5], 0, y); z.px(K[4], 1, y); z.rect(K[1], 116, y, 4, 1); z.px(K[0], 119, y) }
	// Sombra que a torre faz na cortina (luz de oeste).
	for (let y = CT + 17; y < H; y++) for (let x = 120; x < 128; x++) if ((x + y) % 2 === 0 || x < 124) z.px(K[1], x, y)
	// Janela da torre em arco, acesa.
	z.rect(K[0], 50, 50, 20, 30); dome(z, K[0], 60, 50, 10)
	z.rect(S[1], 52, 50, 16, 28); dome(z, S[1], 60, 50, 8)
	z.rect(JAN, 54, 52, 12, 24); dome(z, JAN, 60, 52, 6); z.rect(M[6], 55, 53, 3, 10); z.rect(K[2], 59, 46, 2, 30)
	arco(z, 60, 50, 10, 4); z.rect(K[4], 48, 80, 24, 2); z.rect(K[5], 48, 80, 24, 1)
	// Seteiras na cortina.
	for (const x of [196, 300]) { z.rect(S[0], x, 120, 3, 20); z.rect(K[3], x - 1, 119, 5, 1); z.rect(K[0], x - 1, 140, 5, 1) }
	// Arco do portão (entrada vinda do povoado): vão de 56 px, volta em y 228, chão em 300.
	const GX = 34, GR = 23, GY = 236
	for (let y = GY - GR; y < H; y++) for (let x = GX - GR; x < GX + GR; x++) {
		if (y < GY && Math.hypot(x - GX + 0.5, y - GY) > GR) continue
		const dx = Math.abs(x - GX + 0.5)
		z.px(dx > GR - 4 ? S[2] : dx > GR - 10 ? S[1] : S[0], x, y)
	}
	// Fundo do túnel: a boca de fora, com o céu da tarde e a estrada.
	const BX = GX - 10, BW = 20, BY = GY - 8
	for (let y = BY; y < H; y++) for (let x = BX; x < BX + BW; x++) {
		if (y < BY + 10 && Math.hypot(x - GX + 0.5, y - BY - 10) > 10) continue
		z.px(y < BY + 10 ? CE[5] : y < BY + 22 ? CE[6] : y < BY + 30 ? CE[7] : y < H - 14 ? F[5] : RAMPAS.limo[3], x, y)
	}
	for (let x = BX; x < BX + BW; x++) z.px(F[3], x, H - 15 - (x % 3 === 0 ? 1 : 0))             // colinas lá fora
	z.rect(RAMPAS.limo[4], BX, H - 14, BW, 1)
	arco(z, GX, GY, GR, 6)
	for (let y = GY; y < H; y++) {                                                    // ombreiras
		z.rect(K[3], GX - GR - 6, y, 6, 1); z.px(K[4], GX - GR - 6, y); z.px(K[0], GX - GR - 1, y)
		z.rect(K[2], GX + GR, y, 6, 1); z.px(K[0], GX + GR + 5, y); z.px(K[3], GX + GR, y)
	}
	z.rect(K[4], GX - GR - 7, GY, 8, 2); z.rect(K[3], GX + GR - 1, GY, 8, 2)             // impostas
	// Ranhura da grade e cruz de tijolo sobre o arco.
	z.rect(S[0], GX - GR, GY - GR + 2, 2 * GR, 1)
	z.rect(C[4], GX - 1, GY - GR - 22, 3, 12); z.rect(C[4], GX - 5, GY - GR - 18, 11, 3)
	z.px(C[6], GX - 1, GY - GR - 22); z.px(C[6], GX - 5, GY - GR - 18)
	// Porta da escada da muralha, no patamar (x 352..448, linha 172).
	const DX = 392, DY = 172, DW = 26
	z.rect(K[0], DX - 3, DY - 40, DW + 6, 40); dome(z, K[0], DX + DW / 2, DY - 40, DW / 2 + 3)
	for (let x = DX; x < DX + DW; x += 6) { z.rect(M[1 + (x % 12 ? 1 : 0)], x, DY - 40, 6, 40); z.rect(M[0], x + 5, DY - 40, 1, 40) }
	dome(z, M[1], DX + DW / 2, DY - 40, DW / 2)
	for (const y of [DY - 32, DY - 12]) { z.rect(FE[1], DX, y, DW, 3); z.rect(FE[3], DX, y, DW, 1) }
	z.rect(FE[0], DX + 4, DY - 22, 4, 4); z.px(FE[4], DX + 4, DY - 22)
	arco(z, DX + DW / 2, DY - 40, DW / 2, 4, 1)
	z.save('muralha_o01.png')
}

// ------------------------------------------------------------------ escadaria
// x 64..448, y 576..704: quatro lances de 96, 32 de altura cada. Atrás do jogador: tons um
// degrau abaixo da torre. O espelho de cada lance leva uma faixa de tijolo (alvenaria mista).
{
	const W = 384, H = 128, z = canvas(W, H); seed = 1037
	for (let k = 0; k < 4; k++) {
		const x0 = k * 96, y0 = 96 - k * 32
		mista(z, x0, y0 + 4, 96, H - y0 - 4, { escuro: 1, passo: 32, fase: 14 + k * 9 })
		z.rect(K[5], x0, y0, 96, 1); z.rect(K[4], x0, y0 + 1, 96, 2); z.rect(K[0], x0, y0 + 3, 96, 1)
		z.rect(S[1], x0, y0 + 4, 96, 1)
		for (let x = x0; x < x0 + 96; x += 4 + rand(7)) z.px(K[3], x, y0 + 1)        // degrau gasto
		for (let y = y0; y < H; y++) { z.px(K[5], x0, y); z.px(K[4], x0 + 1, y) }
	}
	// Mureta no fim do patamar (leste), com capa de pedra.
	for (let y = 0; y < H; y++) { z.rect(K[2], W - 6, y, 6, 1); z.px(K[0], W - 1, y); z.px(K[3], W - 6, y) }
	z.save('escadaria_o01.png')
}

// ------------------------------------------------------------------ casario de Ócrida
// Parallax L4, repete em x (pontas na mesma altura). A colina sobe de oeste para a
// fortaleza no alto (x ≈ 150..300) e desce a leste até as casas baixas da beira do lago,
// onde o casario abre e o lago do ceu_mar aparece (horizonte do lago na linha ≈ 122).
// Tons de longe, um degrau mais claros que o casario da P03, janelas acesas.
{
	const W = 640, H = 220, z = canvas(W, H); seed = 1015
	const colina = x => {                                     // topo do morro (linha), periódico em 640
		const u = x / W
		return Math.round(150 - 118 * Math.exp(-(((u - 0.36) / 0.2) ** 2)) - 26 * Math.exp(-(((u - 0.08) / 0.1) ** 2))
			+ 3 * Math.sin(x / 13) + 2 * Math.sin(x / 5))
	}
	// Morro (atrás de tudo), com mato escuro.
	const LAGO0 = 436, LAGO1 = 604
	for (let x = 0; x < W; x++) {
		if (x >= LAGO0 && x < LAGO1) continue
		const t = colina(x)
		z.rect(F[3], x, t, 1, H - t); z.px(F[5], x, t)
		if (x % 7 < 3) z.px(F[4], x, t + 1)
	}
	for (let i = 0; i < 70; i++) { const x = rand(W), t = colina(x); if (t < 140) z.rect(FO[1], x, t + 3 + rand(30), 2 + rand(4), 2) }
	// Fortaleza no alto: muralha que acompanha a crista, torres quadradas, torre de menagem.
	const FX0 = 150, FX1 = 310
	for (let x = FX0; x < FX1; x++) {
		const t = colina(x) - 10
		z.rect(F[4], x, t, 1, 14); z.px(F[6], x, t)
		if ((x - FX0) % 6 < 3) z.px(F[4], x, t - 2), z.px(F[4], x, t - 1)
	}
	for (const [x, h, w] of [[150, 16, 12], [196, 22, 12], [238, 36, 18], [282, 20, 12], [306, 14, 10]]) {
		const t = colina(x + w / 2) - 10 - h
		z.rect(F[4], x, t, w, h + 12); z.rect(F[6], x, t, 1, h + 12)
		for (let k = 0; k < w; k += 3) z.rect(F[4], x + k, t - 2, 2, 2)
		if (h > 20) { z.rect(F[1], x + w / 2 - 1, t + 8, 3, 5); z.rect(JAN, x + w / 2, t + 9, 1, 3) }
	}
	// Casas em socalcos encosta abaixo; telhados de quatro águas de telha canal (tons de longe).
	// Reforma: fachadas com a face oeste acesa pelo sol baixo (rampa `pano`), reboco em dois tons,
	// telhado de telha canal terracota (rampa `casco`) com a água de oeste mais clara e beiral
	// em sombra; janelas acesas só nas casas mais fundas. Os tons ficam um degrau abaixo do
	// primeiro plano para o casario continuar sendo fundo (parallax).
	const casa = (x, w, topo, alt) => {
		z.rect(F[3], x, topo, w, alt)                                              // reboco na sombra
		z.rect(P[1], x, topo, Math.max(3, w >> 3), alt)                            // face oeste acesa
		z.rect(P[2], x, topo, 1, alt)
		z.rect(F[1], x + w - 2, topo, 2, alt)                                      // ombro leste, escuro
		z.rect(F[2], x, topo + 6, w, 1)                                            // linha de sombra do beiral
		for (let k = 0; k < 6; k++) {                                              // telhado de quatro águas
			const l = x - 2 + k, r = w + 4 - 2 * k
			z.rect(k < 2 ? C[4] : C[3], l, topo - 6 + k, r, 1)
			if (k % 2 === 0) for (let tx = l + (k % 4); tx < l + r; tx += 4) z.px(C[2], tx, topo - 6 + k)   // sulcos das telhas
		}
		z.rect(C[5], x - 2, topo - 6, w >> 1, 1)                                    // cumeeira acesa a oeste
		z.rect(C[0], x - 2, topo, w + 4, 1)                                         // sombra do beiral
		for (let wx = x + 4; wx < x + w - 4; wx += 8) if (rand(3)) {
			z.rect(F[0], wx, topo + 7, 3, 4)
			if (rand(2)) z.rect(JAN, wx + 1, topo + 8, 1, 2)
		}
	}
	// Igreja a meia encosta (a do monte de Plaošnik): nave, tambor e cúpula, abside para leste.
	{
		const x = 214, t = 110
		z.rect(F[4], x, t, 46, 40); z.rect(F[6], x, t, 1, 40)
		for (let wx = x + 6; wx < x + 42; wx += 9) { z.rect(F[1], wx, t + 8, 3, 7); dome(z, F[1], wx + 1, t + 8, 1) }
		for (let k = 0; k < 4; k++) z.rect(F[5], x - 1 + k, t - 4 + k, 48 - 2 * k, 1)
		z.rect(F[4], x + 14, t - 14, 18, 12); z.rect(F[6], x + 14, t - 14, 1, 12); dome(z, F[5], x + 23, t - 14, 9)
		z.px(F[7], x + 18, t - 20); z.px(F[7], x + 19, t - 21)
		z.rect(F[2], x + 22, t - 30, 2, 8); z.rect(F[2], x + 20, t - 28, 6, 2)
		for (let wx = x + 16; wx < x + 31; wx += 5) { z.rect(F[1], wx, t - 11, 2, 5); z.px(JAN, wx, t - 10) }
		z.rect(F[3], x + 46, t + 6, 8, 34); dome(z, F[3], x + 46, t + 10, 6)        // abside
	}
	// Faixas: cada fileira mais embaixo e na frente. (x, largura) por fileira.
	const fileiras = [
		[96, [[70, 26], [100, 22], [330, 24], [356, 30]]],
		[122, [[30, 28], [60, 24], [112, 30], [300, 26], [340, 28], [376, 24]]],
		[148, [[0, 24], [20, 30], [84, 26], [140, 34], [270, 30], [312, 24], [350, 30], [410, 26], [612, 28]]],
		[172, [[-6, 30], [40, 26], [72, 34], [120, 28], [166, 30], [214, 26], [250, 32], [296, 28], [338, 26],
			[380, 30], [430, 24], [596, 34]]],
		[188, [[452, 26], [486, 22], [530, 28], [566, 24]]],
	]
	for (const [linha, casas] of fileiras) for (const [x, w] of casas) {
		const topo = linha + rand(6)
		casa(x, w, topo, H - topo); if (x + w > W) casa(x - W, w, topo, H - topo); if (x < 0) casa(x + W, w, topo, H - topo)
	}
	// Ciprestes entre as casas.
	for (const [x, y, h] of [[58, 150, 22], [258, 142, 26], [404, 150, 20], [632, 168, 18]]) {
		for (let j = 0; j < h; j++) { const w = Math.max(1, Math.round(2.5 * Math.sin(Math.PI * (j + 2) / (h + 2)))); z.rect(FO[1], x - w, y - h + j, 2 * w + 1, 1) }
		z.px(FO[3], x - 1, y - h + 4)
	}
	z.save('casario_o01.png')
}

// ------------------------------------------------------------------ guarita
// Telheiro de telha canal sobre dois esteios, parede de fundo de pedra, banco de tábua,
// cavalete com duas lanças, escudo vermelho com cruz e uma lanterna. Luz de oeste.
{
	const W = 64, H = 76, z = canvas(W, H); seed = 1040
	// Parede de fundo (mista, escura).
	mista(z, 8, 20, 48, H - 20, { escuro: 1, passo: 30, fase: 4 })
	for (let y = 20; y < 26; y++) z.rect(S[1], 8, y, 48, 1)                            // sombra do beiral
	// Telhado: telha canal em perfil, de oeste para leste, caindo levemente.
	for (let x = 0; x < W; x++) {
		const t = 8 + Math.floor(x / 16)
		z.rect(C[3], x, t, 1, 8); z.px(C[5], x, t); if (x % 4 === 0) z.rect(C[2], x, t + 1, 1, 7)
		if (x % 4 === 1) z.px(C[6], x, t + 1)
		z.px(C[1], x, t + 8)
	}
	z.rect(M[2], 0, 14 + 3, W, 3); z.rect(M[4], 0, 17, W, 1)                           // frechal
	// Esteios.
	for (const x of [3, 57]) { z.rect(M[2], x, 18, 4, H - 18); z.rect(M[4], x, 18, 1, H - 18); z.rect(M[1], x + 3, 18, 1, H - 18) }
	// Banco.
	z.rect(M[3], 12, 58, 26, 3); z.rect(M[5], 12, 58, 26, 1); z.rect(M[1], 14, 61, 2, 15); z.rect(M[1], 34, 61, 2, 15)
	// Escudo pendurado: vermelho com a cruz de ouro e o umbo.
	{
		const cx = 25, cy = 40
		for (let y = -9; y <= 9; y++) for (let x = -8; x <= 8; x++) {
			const d = Math.hypot(x, y * 0.9)
			if (d > 8.5) continue
			z.px(d > 7.5 ? V[1] : (x < 0 && y < 0 ? V[4] : V[3]), cx + x, cy + y)
		}
		z.rect(M[6], cx - 1, cy - 7, 2, 15); z.rect(M[6], cx - 6, cy - 1, 13, 2); z.rect(FE[4], cx - 1, cy - 1, 2, 2)
		z.px(M[1], cx, cy - 10)
	}
	// Cavalete com duas lanças (pontas de ferro) a leste.
	z.rect(M[1], 44, 52, 10, 2); z.rect(M[1], 44, 70, 10, 2)
	for (const x of [46, 51]) { z.rect(M[3], x, 22, 1, H - 22); z.px(M[5], x, 30); z.rect(FE[3], x - 1, 16 + (x % 3), 3, 6); z.px(FE[5], x, 16 + (x % 3)) }
	// Lanterna pendurada do frechal.
	z.rect(FE[1], 37, 20, 1, 5); z.rect(FE[2], 35, 25, 5, 7); z.rect(JAN, 36, 26, 3, 5); z.px(M[7], 37, 27); z.rect(FE[2], 34, 32, 7, 1)
	z.selout(new Set([JAN, M[7]]))
	z.save('guarita.png')
}

// ------------------------------------------------------------------ fundo de Ócrida
// Substitui o ceu_mar do cais nas salas O, que trazia as cúpulas de Dirráquio. Mesmas faixas
// do céu (o topo é CE[0], a cor do ColorRect de cima) e horizonte na linha 205, para o
// casario e a montagem continuarem iguais. Repete em x (montes periódicos em 640).
{
	const W = 640, H = 360, HOR = 205, z = canvas(W, H); seed = 1064
	const MR = RAMPAS.mar, RF = RAMPAS.reflexo, NU = RAMPAS.nuvem, SOL = RAMPAS.sol[0]
	const faixas = [0, 34, 58, 82, 106, 130, 154, 178]                 // início de cada faixa do céu
	for (let y = 0; y < HOR; y++) {
		let i = 0
		while (i < 7 && y >= faixas[i + 1]) i++
		const d = (i < 7 ? faixas[i + 1] : 1e9) - y
		for (let x = 0; x < W; x++) {
			let c = CE[i]
			if (d <= 2 && (x + y) % 2 === 0) c = CE[i + 1]
			else if (d <= 5 && (x + 2 * y) % 4 === 0) c = CE[i + 1]
			z.px(c, x, y)
		}
	}
	for (let i = 0; i < 40; i++) z.px(CE[1], rand(W), rand(30))                           // primeiras estrelas
	for (let i = 0; i < 90; i++) z.rect(NU[rand(4)], rand(W), 60 + rand(120), 6 + rand(50), 1)   // fiapos de nuvem
	// Sol baixo a oeste, meio escondido atrás da serra.
	const SX = 322
	dome(z, CE[7], SX, HOR - 16, 30); dome(z, SOL, SX, HOR - 16, 21)
	const per = (x, a, b, c) => a * Math.sin(2 * Math.PI * x / W * b + c)           // senoides periódicas
	// Serra da Galičica (longe, alta) e os montes mais perto da outra margem.
	for (let x = 0; x < W; x++) {
		const h1 = Math.round(46 + per(x, 18, 1, 0.6) + per(x, 9, 3, 2) + per(x, 4, 7, 1) + rand(2))
		z.rect(F[7], x, HOR - h1, 1, h1)
		if (rand(3) === 0) z.px(CE[6], x, HOR - h1)                                    // crista acesa
		const h2 = Math.round(20 + per(x, 8, 2, 4) + per(x, 4, 5, 0.3) + rand(2))
		z.rect(F[6], x, HOR - h2, 1, h2)
		const h3 = Math.round(7 + per(x, 3, 4, 1.5) + per(x, 2, 11, 0))
		z.rect(F[5], x, HOR - h3, 1, h3)
	}
	// Mosteiro pequeno na margem de lá (só um ponto de luz e o telhado; sem cúpula grande).
	z.rect(F[3], 452, HOR - 12, 12, 8); for (let k = 0; k < 4; k++) z.rect(F[2], 451 + k, HOR - 12 - k, 14 - 2 * k, 1)
	z.rect(F[3], 466, HOR - 16, 4, 12); z.px(JAN, 456, HOR - 9); z.px(JAN, 459, HOR - 9)
	// Lago: faixas do mar do cais, traços de onda e o reflexo do sol.
	for (let y = HOR; y < H; y++) {
		const c = y < HOR + 3 ? MR[3] : y < 300 ? MR[1] : MR[0]
		z.rect(c, 0, y, W, 1)
		if (y >= 300 && y < 304) for (let x = (y % 2); x < W; x += 2) z.px(MR[1], x, y)     // transição pontilhada
	}
	for (let i = 0; i < 900; i++) {
		const y = HOR + 2 + rand(H - HOR - 2), x = rand(W), w = 3 + rand(y < 260 ? 14 : 26)
		z.rect(y < 300 ? [MR[2], MR[2], MR[3], MR[0]][rand(4)] : [MR[1], MR[2]][rand(2)], x, y, w, 1)
	}
	for (let i = 0; i < 160; i++) {                                                       // reflexo do sol
		const y = HOR + 2 + rand(80), larg = 8 + (y - HOR) * 0.5, x = SX - larg + rand(2 * larg)
		z.rect(rand(3) ? RF[0] : RF[1], x, y, 2 + rand(10), 1)
	}
	for (let x = 0; x < W; x++) if ((x * 7) % 5 < 2) z.px(MR[4], x, HOR + 1)                // brilho na linha d'água
	// Barcos de pesca (monóxilos) com um pescador, em silhueta.
	for (const [x, y] of [[300, 228], [520, 246], [80, 262]]) {
		z.rect(MR[0], x, y, 16, 2); z.rect(MR[0], x + 2, y + 2, 12, 1); z.px(MR[0], x - 1, y - 1)
		z.rect(MR[0], x + 8, y - 6, 2, 6); z.px(MR[0], x + 8, y - 7)
		z.line(MR[0], x + 10, y - 5, x + 19, y - 2)                                          // remo
	}
	z.save('fundo_ocrida.png')
}
