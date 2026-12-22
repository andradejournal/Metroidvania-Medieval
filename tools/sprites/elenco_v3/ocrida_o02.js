// Gerador das peças da O02 (Pátio de Santa Sofia, Ócrida, Prólogo). Requer só Node.js.
// Mesmas cores e ferramentas de ocrida_o01.js (rampas do cais V3, alvenaria mista, arcos de
// aduelas alternadas), mais `azul` e `pele` (também de raster.js) para o mosaico do portal.
// Sala de 1280x384, chão em y = 320; bloco do graybox em x 448..576, y 288..320 (a fonte).
//   fachada_o02.png  400x280  flanco sul da catedral (x 880..1280, y 40..320): nave com
//                             arcadas cegas de tijolo em dois registros, janelas das
//                             galerias, telhados de telha canal, tambor baixo com a cúpula
//                             de chumbo e, a leste, o nártex com o portal aberto (luz de
//                             velas lá dentro) e o tímpano com a Virgem em mosaico
//   fiale_o02.png    128x136  fonte de ablução (phiale): bacia de mármore no bloco do
//                             graybox (as 32 linhas de baixo), quatro colunas e cupulim
// Uso: node tools/sprites/elenco_v3/ocrida_o02.js
const fs = require('fs'), zip = require('zlib'), path = require('path')
const OUT = path.join(__dirname, '../../../assets/environment/ocrida_o02/')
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
	azul: [0x26344c, 0x354865, 0x4b6381, 0x6588a0],
	pele: [0x4b2b3c, 0x66394a, 0x80505b, 0xac7471, 0xdd9b81, 0xffc48c, 0xffe7b5],
}
const RAMPA_DE = new Map()
for (const [nome, r] of Object.entries(RAMPAS)) r.forEach((c, i) => { if (!RAMPA_DE.has(c)) RAMPA_DE.set(c, [nome, i]) })
const M = RAMPAS.madeira, C = RAMPAS.casco, P = RAMPAS.pano, V = RAMPAS.vermelho, S = RAMPAS.sombra
const K = RAMPAS.cantaria, F = RAMPAS.longe, CE = RAMPAS.ceu, FE = RAMPAS.frio, FO = RAMPAS.folha
const JAN = RAMPAS.janela[0], AZ = RAMPAS.azul, PE = RAMPAS.pele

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

// Pedra clara de Ócrida (mesma de ocrida_o01.js): tons de corpo da rampa `pano`; K[0] e K[1] ficam como junta e sombra.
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


// ------------------------------------------------------------------ fachada da catedral
// Linha 0 = y 40; chão na linha 280. Nave de x 0..300 (topo do muro na linha 120), nártex
// mais baixo de x 300..400 (topo na linha 150) com o portal. Tambor e cúpula sobre a nave,
// no centro (x ≈ 150). Luz de oeste: arestas oeste claras.
{
	const W = 400, H = 280, z = canvas(W, H); seed = 1037
	const NT = 120, XT = 150, NX = 300, NXT = 150
	// Tambor e cúpula (atrás do telhado da nave).
	const DX = 150, DR = 34, DT = 50                                    // topo do tambor
	mista(z, DX - DR, DT, 2 * DR, NT - DT, { passo: 28, fase: 6 })
	for (let y = DT; y < NT; y++) { z.px(K[5], DX - DR, y); z.px(ST[4], DX - DR + 1, y); z.rect(K[1], DX + DR - 4, y, 4, 1) }
	for (let k = 0; k < 6; k++) {                                         // janelas do tambor entre pilastras
		const x = DX - DR + 5 + k * 11
		z.rect(K[0], x, DT + 12, 7, 22); dome(z, K[0], x + 3, DT + 12, 3)
		z.rect(k < 2 ? S[1] : S[0], x + 1, DT + 13, 5, 20); dome(z, S[1], x + 3, DT + 13, 2)
		z.rect(C[4], x - 1, DT + 9, 9, 1)
	}
	z.rect(C[3], DX - DR - 2, DT - 3, 2 * DR + 4, 3); z.rect(C[5], DX - DR - 2, DT - 3, 2 * DR + 4, 1)  // cornija em dentes de serra
	for (let x = DX - DR - 2; x < DX + DR + 2; x += 3) z.px(C[1], x, DT - 1)
	for (let y = -DR; y <= 0; y++) {                                      // cúpula de chumbo
		const w = Math.round(Math.sqrt(DR * DR - y * y) * 0.94)
		for (let x = -w; x <= w; x++) {
			const u = (x + w) / (2 * w + 1)
			z.px(u < 0.18 ? FE[5] : u < 0.45 ? FE[4] : u < 0.8 ? FE[3] : FE[2], DX + x, DT - 3 + y * 0.8)
		}
	}
	for (let k = -3; k <= 3; k++) z.line(FE[2], DX + k * 9, DT - 4, DX + k * 3, DT - 3 - DR * 0.78)    // nervuras das folhas de chumbo
	z.rect(M[6], DX - 1, DT - 3 - DR * 0.8 - 12, 2, 12); z.rect(M[6], DX - 4, DT - 3 - DR * 0.8 - 9, 8, 2)   // cruz
	// Muro da nave: alvenaria mista com dois registros de arcadas cegas.
	mista(z, 0, NT, NX, H - NT, { fase: 10 })
	const cega = (x, y, w, h, escuro = false) => {                     // nicho cego em arco, recuado
		z.rect(K[0], x - 1, y, w + 2, h); dome(z, K[0], x + w / 2, y, w / 2 + 1)
		for (let j = 0; j < h; j++) z.rect(j % 4 === 3 ? K[1] : (escuro ? K[1] : ST[2]), x, y + j, w, 1)
		dome(z, K[1], x + w / 2, y, w / 2)
		arco(z, x + w / 2, y, w / 2, 3)
		z.rect(K[1], x, y, 2, h)                                            // sombra do recuo (luz de oeste)
	}
	// Registro de cima: janelas da galeria (bíforas) dentro de arcos cegos.
	for (let k = 0; k < 5; k++) {
		const x = 14 + k * 56
		cega(x, NT + 26, 34, 46)
		z.rect(S[0], x + 7, NT + 34, 8, 26); dome(z, S[0], x + 11, NT + 34, 4)
		z.rect(S[0], x + 19, NT + 34, 8, 26); dome(z, S[0], x + 23, NT + 34, 4)
		z.rect(ST[4], x + 16, NT + 30, 2, 32)                                 // colunelo
		if (k % 2) { z.rect(JAN, x + 8, NT + 40, 6, 18); z.rect(JAN, x + 20, NT + 40, 6, 18) }
	}
	z.rect(C[3], 0, NT + 80, NX, 3); z.rect(C[5], 0, NT + 80, NX, 1)          // friso de tijolo
	for (let x = 0; x < NX; x += 3) z.px(C[1], x, NT + 82)
	// Registro de baixo: arcos cegos altos (até perto do chão).
	for (let k = 0; k < 5; k++) cega(14 + k * 56, NT + 104, 34, H - NT - 112, true)
	z.rect(ST[3], 0, H - 8, NX, 8); z.rect(ST[4], 0, H - 8, NX, 1)             // embasamento
	for (let y = NT; y < H; y++) { z.px(K[5], 0, y); z.px(ST[4], 1, y) }
	// Telhado da nave (perfil): telha canal, beiral sobre cornija de tijolo.
	for (let x = -2; x < NX + 4; x++) {
		const t = NT - 14 + Math.round(Math.abs(x - XT) / XT * 6)
		z.rect(C[3], x, t, 1, NT - t); z.px(C[5], x, t); if (x % 4 === 0) z.rect(C[2], x, t + 1, 1, NT - t - 1)
		if (x % 4 === 1) z.px(C[6], x, t + 1)
	}
	z.rect(C[1], -2, NT, NX + 6, 2); z.rect(C[4], -2, NT + 2, NX + 6, 2)
	for (let x = 0; x < NX; x += 3) z.px(C[1], x, NT + 3)
	// Nártex: mais baixo, avança um pouco (tom mais claro), portal em arco com a porta aberta.
	mista(z, NX, NXT, W - NX, H - NXT, { passo: 56, fase: 30 })
	for (let y = NXT; y < H; y++) { z.px(K[5], NX, y); z.px(ST[4], NX + 1, y) }
	for (let y = NT; y < NXT; y++) for (let x = NX; x < W; x++) z.clear(x, y)   // céu acima do nártex
	for (let x = NX - 2; x < W; x++) {
		const t = NXT - 10 + Math.round((x - NX) / (W - NX) * 3)
		z.rect(C[3], x, t, 1, NXT - t); z.px(C[5], x, t); if (x % 4 === 0) z.rect(C[2], x, t + 1, 1, NXT - t - 1)
	}
	z.rect(C[1], NX - 2, NXT, W - NX + 2, 2); z.rect(C[4], NX - 2, NXT + 2, W - NX + 2, 2)
	// Portal: vão de 40 px, volta na linha 210, até o chão. Dentro, a nave escura com velas.
	const PX = 350, PR = 20, PY = 214
	for (let y = PY - PR; y < H; y++) for (let x = PX - PR; x < PX + PR; x++) {
		if (y < PY && Math.hypot(x - PX + 0.5, y - PY) > PR) continue
		const dx = Math.abs(x - PX + 0.5)
		z.px(dx > PR - 3 ? S[2] : dx > PR - 8 ? S[1] : S[0], x, y)
	}
	for (const [x, y] of [[342, 236], [350, 230], [358, 236], [346, 248], [354, 248]]) {   // candelabro e velas lá dentro
		z.px(JAN, x, y); z.px(M[7], x, y - 1); z.px(M[5], x, y + 1)
	}
	z.rect(M[3], 347, 252, 7, 1); z.rect(M[2], 350, 253, 1, 20); z.rect(M[3], 346, 273, 9, 2)
	// Folhas da porta abertas para dentro, vistas de quina nas ombreiras.
	for (const x of [PX - PR, PX + PR - 6]) { z.rect(M[2], x, PY - 4, 6, H - PY + 4); z.rect(M[4], x, PY - 4, 1, H - PY + 4); z.rect(FE[2], x, PY + 12, 6, 2); z.rect(FE[2], x, PY + 44, 6, 2) }
	arco(z, PX, PY, PR, 6)
	for (let y = PY; y < H; y++) { z.rect(ST[4], PX - PR - 6, y, 6, 1); z.px(K[5], PX - PR - 6, y); z.rect(ST[3], PX + PR, y, 6, 1); z.px(K[0], PX + PR + 5, y) }
	z.rect(ST[4], PX - PR - 7, PY, PR * 2 + 14, 2); z.rect(K[5], PX - PR - 7, PY, PR * 2 + 14, 1)   // lintel sob o tímpano
	// Tímpano: a Virgem com o Menino em mosaico, fundo de ouro.
	for (let y = PY - PR + 1; y < PY; y++) for (let x = PX - PR + 1; x < PX + PR; x++) {
		if (Math.hypot(x - PX + 0.5, y - PY) > PR - 1) continue
		z.px((x + y) % 3 ? M[6] : M[5], x, y)
	}
	dome(z, M[7], PX, PY - 8, 6)                                                   // nimbo
	z.rect(AZ[1], PX - 6, PY - 10, 12, 10); dome(z, AZ[1], PX, PY - 10, 5)           // maphorion azul
	z.rect(AZ[2], PX - 5, PY - 9, 2, 9); z.rect(V[3], PX - 2, PY - 6, 4, 6)         // Menino de vermelho
	z.rect(PE[4], PX - 1, PY - 13, 3, 3); z.px(PE[5], PX - 1, PY - 13); z.rect(PE[4], PX - 1, PY - 7, 2, 2)
	z.px(V[4], PX - 3, PY - 12); z.px(V[4], PX + 3, PY - 12)                        // estrelas do véu
	// Inscrição MP ΘY: dois pontinhos de cada lado.
	z.rect(V[2], PX - 15, PY - 8, 3, 1); z.rect(V[2], PX + 12, PY - 8, 3, 1)
	// Cruz de tijolo no nártex e janela pequena.
	z.rect(C[4], 318, 166, 3, 14); z.rect(C[4], 313, 171, 13, 3)
	z.rect(K[0], 382, 172, 8, 16); dome(z, K[0], 386, 172, 4); z.rect(S[0], 383, 173, 6, 14)
	z.save('fachada_o02.png')
}

// ------------------------------------------------------------------ arcada de Ócrida
// Pórtico do pátio (fundo da camada jogável, sem colisão), no lugar da arcada da P03 nas salas
// O01 e O02. Mesmas medidas (vão 96x152, pilar 14, arco de raio 41 com centro em y 72), mas na
// família de Ócrida: coluna de mármore com capitel, arco de aduelas alternadas de pedra e
// tijolo, parede do fundo em alvenaria mista na sombra, telhado de telha canal terracota.
const AH = 152, AYI = 72, AR = 41, PW = 14
function telhadoO(z, x0, x1) {
	for (let x = x0; x < x1; x++) {
		const tel = x % 6
		for (let y = 0; y < 8; y++) {
			let c = tel < 2 ? C[4] : tel < 4 ? C[3] : C[2]
			if (y === 0) c = tel < 3 ? C[6] : C[5]
			if (y >= 6) c = tel < 3 ? C[2] : C[1]
			if (y === 7) c = C[0]
			z.px(c, x, y)
		}
	}
	z.rect(P[5], x0, 8, x1 - x0, 1); z.rect(P[4], x0, 9, x1 - x0, 3); z.rect(P[2], x0, 12, x1 - x0, 1)
	for (let x = x0; x < x1; x += 3) { z.rect(P[3], x, 13, 2, 2); z.rect(K[0], x + 2, 13, 1, 2) }   // dentículos
	z.rect(K[0], x0, 15, x1 - x0, 1)
}
function colunaO(z, x0) {
	const cx0 = x0 + 2                                                            // fuste de 10 px
	for (let y = AYI; y < AH - 8; y++) {
		z.rect(P[4], cx0, y, 10, 1); z.px(P[5], cx0 + 1, y); z.px(P[6], cx0 + 2, y)
		z.rect(P[3], cx0 + 6, y, 3, 1); z.px(P[1], cx0 + 9, y)
		if ((y * 5 + 3) % 17 === 0) z.rect(P[3], cx0 + 3, y, 3, 1)               // veio do mármore
	}
	z.rect(K[0], x0, AYI - 8, PW, 9)                                              // capitel coríntio
	z.rect(P[4], x0 + 1, AYI - 7, PW - 2, 6); z.rect(P[5], x0 + 1, AYI - 7, PW - 2, 1); z.rect(P[2], x0 + PW - 4, AYI - 6, 3, 5)
	z.rect(P[6], x0 + 3, AYI - 4, 2, 2); z.rect(P[3], x0 + 7, AYI - 4, 3, 1)      // acantos
	z.rect(P[3], x0 + 2, AYI - 1, 10, 2)
	z.rect(K[0], x0, AH - 8, PW, 8)                                               // base
	z.rect(P[4], x0 + 1, AH - 7, PW - 2, 6); z.rect(P[5], x0 + 1, AH - 7, PW - 2, 1); z.rect(P[2], x0 + PW - 4, AH - 6, 3, 5)
}
{
	const W = 96, z = canvas(W, AH); seed = 3204
	const cx = PW + AR
	const dentro = (x, y) => y > 15 && ((y >= AYI && x >= PW) || ((x + 0.5 - cx) ** 2 + (y + 0.5 - AYI) ** 2 < AR * AR))
	const frente = canvas(W, AH), fundo = canvas(W, AH)
	mista(frente, 0, 16, W, AH - 16, { passo: 42, fase: 6 })
	mista(fundo, 0, 16, W, AH - 16, { escuro: 2, passo: 42, fase: 20 })
	for (let y = 0; y < AH; y++) for (let x = 0; x < W; x++) {
		if (dentro(x, y)) {
			let c = fundo.get(x, y)
			// A sombra do pilar cai para leste e o alto do vão fica no escuro.
			const sombra = (x < PW + 8 ? 1 : 0) + (y < AYI - 8 ? 1 : 0)
			if (c >= 0 && sombra >= 1) c = sombra >= 2 ? S[2] : S[3]
			if (y >= AH - 5) c = y === AH - 5 ? P[3] : P[2]                       // lajes ao pé
			if (c >= 0) z.px(c, x, y)
		} else {
			const c = frente.get(x, y)
			if (c >= 0) z.px(c, x, y)
		}
	}
	telhadoO(z, 0, W)
	arco(z, cx, AYI, AR, 8)
	colunaO(z, 0)
	z.save('arcada_vao_o02.png')
}
{
	const z = canvas(PW, AH); seed = 3205
	const frente = canvas(PW, AH)
	mista(frente, 0, 16, PW, AYI - 8 - 16, { passo: 42, fase: 6 })
	for (let y = 0; y < AH; y++) for (let x = 0; x < PW; x++) { const c = frente.get(x, y); if (c >= 0) z.px(c, x, y) }
	telhadoO(z, 0, PW)
	colunaO(z, 0)
	z.rect(K[0], PW - 1, 0, 1, AH)
	z.save('arcada_fim_o02.png')
}

// ------------------------------------------------------------------ fiale (fonte)
// 128x136, pé na linha 135. As 32 linhas de baixo (104..135) são o bloco do graybox: a
// bacia de mármore em que o jogador pisa (topo na linha 104). Em cima, quatro colunas
// (duas na frente, duas atrás, mais escuras) e o cupulim de chumbo; o bico de bronze no meio.
{
	const W = 128, H = 136, z = canvas(W, H); seed = 1050
	const B = 104, mar = [P[2], P[3], P[4], P[5]]                       // mármore: tons claros do pano
	// Colunas de trás.
	for (const x of [26, 96]) { z.rect(P[2], x, 34, 6, B - 34); z.rect(P[3], x, 34, 1, B - 34); z.rect(P[2], x - 2, 30, 10, 4) }
	// Bico de bronze e água.
	z.rect(M[2], 61, 70, 6, B - 70); z.rect(M[4], 61, 70, 1, B - 70); z.rect(M[3], 57, 66, 14, 4); z.rect(M[5], 57, 66, 14, 1)
	for (const k of [1, -1]) for (let t = 0; t < 40; t++) {                                  // dois jorros em parábola
		const y = Math.round(64 - t * (14 - t) / 7)
		if (y >= B - 1) break
		const x = 64 + k * t
		z.px(AZ[3], x, y); if (t % 3 === 0) z.px(P[6], x, y)
	}
	// Bacia: borda com moldura, face com almofadas e cruzes (pluteus), base.
	z.rect(mar[1], 0, B, W, H - B)
	z.rect(mar[3], 0, B, W, 2); z.rect(mar[2], 0, B + 2, W, 2); z.rect(P[2], 0, B + 4, W, 1)
	for (let k = 0; k < 4; k++) {
		const x = 6 + k * 30
		z.rect(P[2], x, B + 8, 26, 18); z.rect(mar[0], x + 1, B + 9, 24, 16); z.rect(mar[2], x + 1, B + 9, 24, 1)
		z.rect(mar[2], x + 12, B + 11, 2, 12); z.rect(mar[2], x + 7, B + 15, 12, 2)            // cruz em relevo
		z.px(mar[3], x + 12, B + 11); z.px(mar[3], x + 7, B + 15)
	}
	z.rect(P[2], 0, H - 4, W, 4); z.rect(mar[1], 0, H - 4, W, 1)
	for (let y = B; y < H; y++) { z.px(mar[3], 0, y); z.px(P[1], W - 1, y) }
	// Colunas da frente, capitéis e o arquitrave.
	for (const x of [8, 112]) {
		z.rect(mar[1], x, 34, 8, B - 34); z.rect(mar[3], x + 1, 34, 2, B - 34); z.rect(P[2], x + 6, 34, 2, B - 34)
		z.rect(mar[2], x - 2, 28, 12, 6); z.rect(mar[3], x - 2, 28, 12, 1); z.rect(P[2], x - 1, 33, 10, 1)
		z.rect(mar[1], x - 1, B - 4, 10, 4)
	}
	z.rect(mar[2], 4, 22, 120, 6); z.rect(mar[3], 4, 22, 120, 1); z.rect(P[2], 4, 27, 120, 1)
	// Arco de tijolo e cupulim de chumbo.
	for (let x = 6; x < 122; x++) { const t = 22 - Math.round(Math.sqrt(Math.max(0, 58 * 58 - (x - 64) ** 2)) / 58 * 6); z.rect(C[3], x, t, 1, 22 - t); z.px(C[5], x, t) }
	for (let y = -14; y <= 0; y++) {
		const w = Math.round(Math.sqrt(14 * 14 - y * y) * 3)
		for (let x = -w; x <= w; x++) { const u = (x + w) / (2 * w + 1); z.px(u < 0.2 ? FE[5] : u < 0.5 ? FE[4] : u < 0.85 ? FE[3] : FE[2], 64 + x, 20 + y) }
	}
	z.rect(M[6], 63, 0, 2, 7); z.rect(M[6], 61, 2, 6, 1)
	z.selout(new Set([AZ[3], P[6]]))
	z.save('fiale_o02.png')
}
