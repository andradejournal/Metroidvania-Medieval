// Gerador das peças da O03 (Santa Sofia de Ócrida por dentro, Prólogo). Requer só Node.js.
// Kit A07 (religioso), o de maior acabamento do Prólogo. Mesmas cores e ferramentas de
// ocrida_o01/o02.js (rampas do cais V3 e do elenco, todas de raster.js). Releitura autoral do
// programa de afrescos do arcebispo Leão (1037–1056), novo em 1064: afresco, não mosaico, com
// fundos azuis, molduras de ocre e vermelho, santos bispos de branco com cruzes pretas.
// Pesquisa em contexto/arte/ARTE_OCRIDA.md. Sala de 1280x768, chão em y = 704; escadas de 32 px nas
// duas pontas (x 32..192 sobe, 1088..1248 desce), galerias em y 544 (192..416 e 864..1088).
// A câmera mostra quase só y 360..768: o detalhe fica nessa faixa.
//   nave_o03.png       1280x768  a igreja inteira atrás do jogador: chão de opus sectile,
//                                naves laterais com colunas sob as galerias, escadas, galerias
//                                com parapeito, pilares da nave, e a abside no centro (Virgem
//                                entronizada com o Menino no medalhão, Comunhão dos Apóstolos,
//                                fila de santos bispos), arcanjos dos lados, a Hospitalidade de
//                                Abraão e os Três Jovens na fornalha nas paredes das galerias
//   templon_o03.png     352x104  barreira do santuário: placas de mármore com cruzes, colunelos,
//                                epistílio com ícones redondos e a porta do meio aberta (em 1064
//                                ainda não é a iconóstase alta)
//   polykandelon.png   4x 44x30  lustre de bronze com lamparinas de vidro (4 quadros de chama)
//   corrente_o03.png      3x8    corrente do lustre (repete em y)
//   candelabro.png        14x58  candelabro de chão com vela acesa
//   proskynetarion.png    26x52  suporte com ícone para veneração e lamparina
//   feixe_o03.png        120x340 feixe de luz da cúpula (usado com alfa baixo)
//   tapete_o03.png        64x6   passadeira vermelha do chão (repete em x)
// Uso: node tools/sprites/elenco_v3/ocrida_o03.js
const fs = require('fs'), zip = require('zlib'), path = require('path')
const OUT = path.join(__dirname, '../../../assets/environment/ocrida_o03/')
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

// Alvenaria mista: blocos de pedra em fiadas de 14 px (12 + junta) e, a cada `passo` px,
// uma faixa de três fiadas de tijolo (3 px + junta de 1). `escuro` desce um tom (planos de trás).
// `luz`: primeira linha de cada pedra mais clara (aresta de cima ao sol).
function mista(z, x0, y0, w, h, { escuro = 0, passo = 56, fase = 0 } = {}) {
	const pedra = [K[3 - escuro], K[2], K[2 - escuro]], junta = K[0], luz = K[4 - escuro]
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
		let c = k % 2 ? C[4 - escuro] : K[4 - escuro]
		if (d > r + e - 1) c = K[0]
		else if (d < r + 1) c = k % 2 ? C[2] : K[3 - escuro]
		z.px(c, x, y)
	}
}

// Ameias: merlões de `mw` com intervalos de `gap`, topo em y.
function ameias(z, x0, x1, y, mw = 14, gap = 8, escuro = 0) {
	for (let x = x0 + 2; x + mw <= x1; x += mw + gap) {
		z.rect(K[0], x, y, mw, 14); z.rect(K[3 - escuro], x + 1, y + 1, mw - 2, 12)
		z.rect(K[4 - escuro], x + 1, y + 1, mw - 2, 1); z.rect(K[4 - escuro], x + 1, y + 1, 1, 12)
		z.rect(C[3], x + 1, y + 7, mw - 2, 2)                                   // tijolo no meio do merlão
	}
	z.rect(K[0], x0, y + 14, x1 - x0, 3); z.rect(K[4 - escuro], x0, y + 14, x1 - x0, 1)   // cordão
}


// ------------------------------------------------------------------ figuras de afresco
const disc = (z, c, cx, cy, r) => { for (let y = -r; y <= r; y++) { const w = Math.round(Math.sqrt(r * r - y * y)); z.rect(c, cx - w, cy + y, 2 * w + 1, 1) } }
const cruzinha = (z, c, x, y) => { z.px(c, x, y - 1); z.rect(c, x - 1, y, 3, 1); z.px(c, x, y + 1) }

// Painel de afresco: fundo azul, moldura vermelha por fora e filete de ocre por dentro.
function painel(z, x, y, w, h, fundo = AZ[1]) {
	z.rect(V[2], x, y, w, h); z.rect(M[4], x + 2, y + 2, w - 4, h - 4); z.rect(fundo, x + 3, y + 3, w - 6, h - 6)
	z.rect(V[3], x, y, w, 1)
}

// Figura de pé, de frente (afresco). (x, pe) = centro dos pés; h = altura total.
// o.manto / o.tunica: cores; o.bispo: felônio branco com omofório de cruzes; o.asas: arcanjo;
// o.livro: Evangeliário no peito; o.orans: braços erguidos; o.vira: cabeça desviada (−1/1);
// o.loros: faixa de ouro cruzada (arcanjo de corte).
function figura(z, x, pe, h, o = {}) {
	const k = h / 24, cab = Math.max(2, Math.round(2.2 * k)), hy = pe - h + cab + Math.round(2 * k)
	const hx = x + (o.vira || 0) * Math.max(1, Math.round(k))
	if (o.asas) for (const s of [-1, 1]) for (let j = 0; j < Math.round(14 * k); j++) {
		const w = Math.round((7 - j * 0.35 / k) * k), y = hy + Math.round(2 * k) + j
		if (w <= 0) continue
		z.rect(j < 2 ? M[5] : (j % 3 ? M[3] : M[2]), s < 0 ? x - Math.round(3 * k) - w : x + Math.round(3 * k), y, w, 1)
	}
	if (o.halo !== false) { disc(z, M[4], hx, hy, cab + Math.round(2.2 * k)); disc(z, M[6], hx, hy, cab + Math.round(1.6 * k)) }
	// Corpo: de ombro a pé, alargando.
	const y0 = hy + cab + 1
	for (let y = y0; y <= pe; y++) {
		const t = (y - y0) / Math.max(1, pe - y0), w = Math.round((3 + 1.8 * t) * k)
		const base = o.bispo ? P[6] : (o.tunica || P[4])
		z.rect(base, x - w, y, 2 * w + 1, 1)
		z.px(o.bispo ? P[4] : RAMPA_DE.get(base) && RAMPAS[RAMPA_DE.get(base)[0]][Math.max(0, RAMPA_DE.get(base)[1] - 1)], x + w, y)
		if (!o.bispo && o.manto && y < pe - 2 * k) {                     // manto do ombro esquerdo caindo em diagonal
			const m = Math.round(w * (1 - t * 0.6))
			z.rect(o.manto, x - w, y, m, 1)
		}
	}
	if (o.bispo) {                                                       // omofório: faixa com cruzes
		const oy = y0 + Math.round(2 * k)
		z.rect(P[5], x - Math.round(3 * k), oy, Math.round(6 * k) + 1, Math.max(1, Math.round(k)))
		z.rect(P[5], x - Math.max(1, Math.round(0.6 * k)), oy, Math.max(2, Math.round(1.4 * k)), Math.round(14 * k))
		for (let j = 0; j < 3; j++) cruzinha(z, S[0], x, oy + Math.round((3 + j * 4.5) * k))
		if (k >= 1.2) { cruzinha(z, S[0], x - Math.round(2.4 * k), oy + 1); cruzinha(z, S[0], x + Math.round(2.4 * k), oy + 1) }
	}
	if (o.loros) {                                                       // loros de ouro com pedras
		const ly = y0 + Math.round(1 * k)
		for (let j = 0; j < Math.round(16 * k); j++) { z.px(M[6], x - Math.round(2 * k) + Math.round(j / 4), ly + j); z.px(M[5], x - Math.round(2 * k) + Math.round(j / 4) + 1, ly + j) }
		z.rect(M[6], x - Math.round(3.2 * k), ly, Math.round(6.4 * k) + 1, Math.max(1, Math.round(1.2 * k)))
		for (let j = 2; j < 16 * k; j += 4) z.px(V[5], x - Math.round(2 * k) + Math.round(j / 4), ly + j)
	}
	if (o.livro) { z.rect(M[6], x - Math.round(1.5 * k), y0 + Math.round(4 * k), Math.round(3 * k) + 1, Math.round(4 * k)); z.px(V[4], x, y0 + Math.round(5.5 * k)) }
	if (o.cetro) { z.line(M[6], x + Math.round(4 * k), y0 + Math.round(2 * k), x + Math.round(4 * k), pe - Math.round(2 * k)); z.px(M[7], x + Math.round(4 * k), y0 + Math.round(1 * k)) }
	if (o.orans) for (const s of [-1, 1]) { z.line(PE[4], x + s * Math.round(3 * k), y0 + Math.round(2 * k), x + s * Math.round(5 * k), y0 - Math.round(3 * k)); z.px(PE[5], x + s * Math.round(5 * k), y0 - Math.round(3 * k)) }
	// Cabeça: rosto, cabelo/barba e o perfil dos olhos.
	disc(z, PE[4], hx, hy, cab)
	const cor = o.cabelo || C[2]
	if (cab >= 4) {
		dome(z, cor, hx, hy - Math.round(cab * 0.35), cab)                                 // cabelo: calota e mechas dos lados
		z.rect(PE[4], hx - cab + 2, hy - Math.round(cab * 0.35) + 1, 2 * cab - 3, Math.round(cab * 0.4))
		z.rect(cor, hx - cab, hy - Math.round(cab * 0.3), 2, Math.round(cab * 1.2)); z.rect(cor, hx + cab - 1, hy - Math.round(cab * 0.3), 2, Math.round(cab * 1.2))
		const ex = Math.max(1, Math.round(cab * 0.4))
		z.rect(C[1], hx - ex - 1, hy - 1, 2, 1); z.rect(C[1], hx + ex, hy - 1, 2, 1)         // sobrancelhas
		z.px(S[0], hx - ex, hy); z.px(S[0], hx + ex, hy)                                     // olhos
		z.rect(PE[3], hx, hy, 1, Math.max(2, Math.round(cab * 0.4)))                        // nariz
		if (o.barba) { const by = hy + Math.round(cab * 0.45); for (let j = 0; j <= cab - Math.round(cab * 0.45) + 2; j++) { const w = Math.max(1, cab - Math.round(j / 2) - 1); z.rect(o.barba, hx - w, by + j, 2 * w + 1, 1) } z.rect(PE[3], hx - 1, by + 1, 3, 1) }
		else z.rect(PE[3], hx - 1, hy + Math.round(cab * 0.6), 3, 1)                         // boca
		z.rect(PE[3], hx + cab - 2, hy - 1, 1, cab)                                          // sombra do rosto
	} else {
		z.rect(cor, hx - cab, hy - cab, 2 * cab + 1, Math.max(1, Math.round(cab * 0.6)))
		if (o.barba) z.rect(o.barba, hx - cab + 1, hy + Math.round(cab * 0.5), 2 * cab - 1, Math.max(1, Math.round(cab * 0.7)))
		if (cab >= 3) { z.px(S[1], hx - 1, hy); z.px(S[1], hx + 1, hy) }
		z.px(PE[5], hx - Math.round(cab / 2), hy - 1)
	}
}

// Reboco envelhecido (fundo das paredes): tom base com manchas; `escuro` desce um tom.
function reboco(z, x0, y0, w, h, escuro = 0) {
	z.rect(K[2 - escuro], x0, y0, w, h)
	for (let i = 0; i < w * h / 40; i++) z.px([K[1], K[3 - escuro], K[1]][rand(3)], x0 + rand(w), y0 + rand(h))
}

// Barrado de mármore pintado (véu) na base das paredes.
function barrado(z, x0, y0, w, h) {
	z.rect(P[2], x0, y0, w, h); z.rect(V[2], x0, y0, w, 2); z.rect(M[4], x0, y0 + 2, w, 1)
	for (let x = x0; x < x0 + w; x += 24) {
		z.rect(P[3], x + 2, y0 + 5, 20, h - 8)
		for (let j = 0; j < h - 10; j += 3) z.px(P[1], x + 4 + ((j * 5) % 16), y0 + 6 + j)      // veios
	}
}

// ------------------------------------------------------------------ nave
{
	const W = 1280, H = 768, F0 = 704, G = 544, z = canvas(W, H); seed = 1056
	// Paredes: reboco, mais escuro no alto (a luz vem das janelas e das lamparinas).
	reboco(z, 0, 0, W, F0)
	for (let y = 0; y < 380; y++) for (let x = (y % 2); x < W; x += 2) if (y < 300 || (x + y) % 4 === 0) z.px(K[1], x, y)
	// --- Arco triunfal sobre a nave, com medalhões de santos na faixa.
	const AC = 640, AY = 410, AR = 200
	for (let y = AY - AR - 18; y <= AY; y++) for (let x = AC - AR - 18; x <= AC + AR + 18; x++) {
		const d = Math.hypot(x - AC, y - AY)
		if (d < AR) { if (y > AY - AR + 6) z.px(y < 300 ? AZ[0] : AZ[1], x, y) }                    // tímpano azul dentro do arco
		else if (d <= AR + 18) z.px(d < AR + 2 || d > AR + 16 ? V[2] : d < AR + 3 || d > AR + 15 ? M[4] : AZ[2], x, y)
	}
	for (let k = 0; k <= 12; k++) {
		const a = Math.PI * k / 12, x = Math.round(AC - Math.cos(a) * (AR + 9)), y = Math.round(AY - Math.sin(a) * (AR + 9))
		disc(z, M[4], x, y, 6); disc(z, AZ[1], x, y, 5); figura(z, x, y + 5, 10, { bispo: k % 2 === 0, tunica: V[3], barba: P[5] })
	}
	// Cúpula vista de baixo, no alto do arco: anel com janelas e a luz (quase sempre fora da tela).
	for (let k = 0; k < 9; k++) { const x = 520 + k * 30; z.rect(K[0], x, 250, 12, 30); dome(z, K[0], x + 6, 250, 6); z.rect(CE[6], x + 2, 252, 8, 26); dome(z, CE[6], x + 6, 252, 4); z.rect(CE[7], x + 3, 254, 3, 18) }
	// Ascensão, de leve, no tímpano: Cristo na mandorla.
	disc(z, M[5], 640, 330, 22); disc(z, AZ[2], 640, 330, 19); figura(z, 640, 346, 30, { tunica: M[6], manto: M[5], barba: C[2] })
	// --- Pilares da nave (x 416..440 e 840..864): revestimento de mármore embaixo, impostas.
	for (const px of [416, 840]) {
		reboco(z, px, 0, 24, F0, 0)
		z.rect(P[3], px, 600, 24, F0 - 600); for (let y = 604; y < F0; y += 5) z.px(P[1], px + 3 + (y % 17), y)
		z.rect(P[2], px, 598, 24, 2); z.rect(P[5], px, 596, 24, 2)
		z.rect(K[4], px - 4, 404, 32, 6); z.rect(K[5], px - 4, 404, 32, 1); z.rect(K[1], px - 2, 410, 28, 2)    // imposta
		for (let y = 0; y < F0; y++) { z.px(K[4], px, y); z.px(K[0], px + 23, y) }
		// santo de pé no pilar, acima do mármore
		painel(z, px + 1, 440, 22, 150, AZ[1]); figura(z, px + 12, 584, 48, { bispo: true, livro: true, barba: P[5], cabelo: P[4] })
	}
	// --- Naves laterais (0..416 e 864..1280).
	const lado = (x0, x1, esquerda) => {
		const gx0 = esquerda ? 192 : 864, gx1 = esquerda ? 416 : 1088
		// Parede do fundo da nave lateral, sob a galeria: mais escura, santos apagados.
		reboco(z, x0, G + 32, x1 - x0, F0 - G - 32, 1)
		for (let k = 0; k < 4; k++) {
			const cx = gx0 + 26 + k * 56
			painel(z, cx - 18, 600, 36, 64, AZ[0]); figura(z, cx, 660, 40, { tunica: [V[2], FO[2], C[3], AZ[2]][k], manto: P[3], barba: P[4] })
		}
		barrado(z, x0, 668, x1 - x0, 36)
		// Galeria: arcos e colunas sob a laje, a laje com cornija.
		for (let k = 0; k <= 4; k++) {
			const cx = gx0 + 4 + k * 54
			if (cx > gx1) break
			z.rect(P[3], cx - 3, 598, 7, F0 - 598); z.rect(P[5], cx - 2, 598, 2, F0 - 598); z.rect(P[1], cx + 3, 598, 1, F0 - 598)
			z.rect(P[4], cx - 5, 592, 11, 6); z.rect(P[5], cx - 5, 592, 11, 1); z.rect(P[2], cx - 4, 597, 9, 1)   // capitel
			z.rect(P[2], cx - 5, F0 - 4, 11, 4)                                                                // base
			if (k < 4 && cx + 54 <= gx1 + 4) arco(z, cx + 27, 600, 22, 4, 1)
		}
		z.rect(P[2], gx0, G, gx1 - gx0, 32); z.rect(P[5], gx0, G, gx1 - gx0, 2); z.rect(P[4], gx0, G + 2, gx1 - gx0, 3)
		z.rect(K[0], gx0, G + 5, gx1 - gx0, 1)
		for (let x = gx0; x < gx1; x += 8) z.rect(V[2], x + 2, G + 12, 4, 4)                              // friso de mármore e pórfiro
		z.rect(K[0], gx0, G + 30, gx1 - gx0, 2)
		// Parede da galeria: janelas no alto e o painel grande.
		reboco(z, gx0, 380, gx1 - gx0, G - 380, 0)
		for (const wx of [gx0 + 40, gx1 - 52]) {
			z.rect(K[0], wx - 1, 386, 14, 34); dome(z, K[0], wx + 6, 386, 7)
			z.rect(CE[5], wx, 388, 12, 30); dome(z, CE[5], wx + 6, 388, 6); z.rect(CE[7], wx + 2, 392, 4, 22); z.rect(K[0], wx + 5, 388, 2, 30)
			arco(z, wx + 6, 388, 6, 3, 1)
		}
		painel(z, gx0 + 12, 428, gx1 - gx0 - 24, 92)
		// Parapeito (pluteus) ao fundo da galeria.
		for (let x = gx0; x < gx1; x += 32) {
			z.rect(P[2], x, 522, 32, 22); z.rect(P[4], x + 2, 524, 28, 18); z.rect(P[5], x + 2, 524, 28, 1)
			disc(z, P[3], x + 16, 533, 6); disc(z, P[4], x + 16, 533, 4); z.rect(P[2], x + 15, 528, 2, 11); z.rect(P[2], x + 11, 532, 10, 2)
		}
		z.rect(P[5], gx0, 520, gx1 - gx0, 2); z.rect(P[3], gx0, 522, gx1 - gx0, 1)
		// Acima da escada: dois santos guerreiros em painel alto.
		const sx0 = esquerda ? 36 : 1092
		painel(z, sx0, 396, 152, esquerda ? 130 : 130)
		for (const [dx, cor] of [[44, V[3]], [108, FO[3]]]) {
			const x = sx0 + dx
			figura(z, x, 516, 96, { tunica: cor, manto: V[4], cabelo: C[3], barba: esquerda && dx === 44 ? C[2] : null })
			z.line(FE[4], x + 10, 444, x + 10, 516); z.rect(FE[5], x + 9, 438, 3, 6)                               // lança
			disc(z, V[2], x - 10, 488, 9); disc(z, V[4], x - 10, 488, 7); z.rect(M[6], x - 11, 482, 2, 13); z.rect(M[6], x - 16, 487, 12, 2)  // escudo
		}
		// Escada: degraus de 32 encostados na parede de fora.
		for (let k = 0; k < 5; k++) {
			const x = esquerda ? 32 + k * 32 : 1088 + k * 32, top = esquerda ? 672 - k * 32 : 544 + k * 32
			mista(z, x, top + 4, 32, F0 - top - 4, { escuro: 1, passo: 28, fase: k * 7 })
			z.rect(K[5], x, top, 32, 1); z.rect(K[4], x, top + 1, 32, 2); z.rect(K[0], x, top + 3, 32, 1)
			for (let y = top; y < F0; y++) z.px(esquerda ? K[4] : K[0], esquerda ? x : x + 31, y)
		}
	}
	lado(0, 416, true); lado(864, 1280, false)
	// Hospitalidade de Abraão (galeria norte/oeste): três anjos à mesa sob o carvalho de Mambré.
	{
		const x0 = 204, y0 = 428
		z.rect(FO[2], x0 + 24, y0 + 10, 10, 30); disc(z, FO[3], x0 + 29, y0 + 10, 12); disc(z, FO[4], x0 + 26, y0 + 7, 6)   // carvalho
		z.rect(M[3], x0 + 50, y0 + 56, 104, 6); z.rect(M[5], x0 + 50, y0 + 56, 104, 1)                                    // mesa
		for (const lx of [x0 + 56, x0 + 146]) z.rect(M[2], lx, y0 + 62, 3, 20)
		z.rect(P[6], x0 + 90, y0 + 53, 24, 3); disc(z, M[6], x0 + 102, y0 + 52, 3)                                        // cálice
		for (const [dx, cor] of [[70, AZ[3]], [102, V[4]], [134, FO[4]]]) figura(z, x0 + dx, y0 + 82, 40, { asas: true, tunica: cor, manto: P[4], cetro: true })
		figura(z, x0 + 30, y0 + 84, 30, { tunica: C[4], manto: P[3], barba: P[5], cabelo: P[5] })                         // Abraão
		figura(z, x0 + 176, y0 + 84, 30, { tunica: V[3], manto: C[3], halo: false })                                      // Sara
	}
	// Três Jovens na fornalha (galeria sul/leste): orantes nas chamas, anjo acima.
	{
		const x0 = 876, y0 = 428
		z.rect(C[2], x0 + 40, y0 + 46, 120, 40); for (let x = x0 + 40; x < x0 + 160; x += 10) z.rect(C[1], x, y0 + 46, 1, 40)  // fornalha de tijolo
		for (let i = 0; i < 70; i++) { const x = x0 + 44 + rand(112), h = 6 + rand(22); z.rect([V[4], V[5], RAMPAS.madeira[6]][rand(3)], x, y0 + 50 - h + 18, 2, h) }
		for (const [dx, cor] of [[70, AZ[3]], [100, V[4]], [130, FO[4]]]) figura(z, x0 + dx, y0 + 80, 40, { orans: true, tunica: cor, manto: P[5], halo: true })
		figura(z, x0 + 100, y0 + 40, 26, { asas: true, tunica: P[6], manto: AZ[2] })
	}
	// --- Dos lados da abside: São Basílio e São João Crisóstomo, autores das liturgias
	// (a Missa de São Basílio está junto à abside no programa de Leão).
	for (const [x, vira, barba] of [[465, 1, C[2]], [815, -1, P[4]]]) {
		painel(z, x - 24, 426, 48, 272)
		figura(z, x, 690, 104, { bispo: true, livro: true, vira, barba, cabelo: barba === C[2] ? C[2] : P[4] })
	}
	// --- Abside: arco (r 140 + faixa), concha azul com a Virgem, Comunhão, bispos, sintrono.
	const BX = 640, BY = 540, BR = 136
	for (let y = BY - BR - 14; y < F0; y++) for (let x = BX - BR - 14; x <= BX + BR + 14; x++) {
		const d = y < BY ? Math.hypot(x - BX, y - BY) : Math.abs(x - BX)
		if (d > BR + 14) continue
		if (d > BR) z.px(d > BR + 12 || d < BR + 2 ? V[2] : (Math.floor((y < BY ? Math.atan2(BY - y, x - BX) * 40 : y / 4)) % 2 ? M[5] : M[3]), x, y)
		else z.px(y < BY ? AZ[1] : AZ[1], x, y)
	}
	// Concha: sombreado nas bordas (a abside é côncava).
	for (let y = BY - BR; y < BY; y++) for (let x = BX - BR; x <= BX + BR; x++) {
		const d = Math.hypot(x - BX, y - BY)
		if (d < BR && d > BR - 10 && (x + y) % 2) z.px(AZ[0], x, y)
	}
	// Trono, escabelo e a Virgem com o Menino no medalhão (Nikopoia).
	z.rect(M[3], BX - 30, BY - 62, 60, 58); z.rect(M[5], BX - 30, BY - 62, 60, 2); z.rect(M[2], BX - 30, BY - 6, 60, 3)
	for (const tx of [BX - 30, BX + 26]) { z.rect(M[5], tx, BY - 76, 4, 70); disc(z, M[6], tx + 2, BY - 78, 3) }
	for (let x = BX - 28; x < BX + 28; x += 6) z.px(V[5], x, BY - 58)
	z.rect(V[3], BX - 26, BY - 30, 52, 8); z.rect(V[4], BX - 26, BY - 30, 52, 1)                    // almofada
	z.rect(M[4], BX - 18, BY - 2, 36, 4); z.rect(M[6], BX - 18, BY - 2, 36, 1)                       // escabelo
	disc(z, M[4], BX, BY - 92, 16); disc(z, M[6], BX, BY - 92, 14)                                   // nimbo
	for (let y = BY - 100; y < BY - 2; y++) {                                                        // maphorion púrpura
		const t = (y - (BY - 100)) / 98, w = Math.round(9 + 16 * Math.min(1, t * 1.6))
		z.rect(C[2], BX - w, y, 2 * w + 1, 1); z.px(C[3], BX - w + 1, y); z.px(C[1], BX + w, y)
		if (y > BY - 40) z.rect(AZ[2], BX - Math.round(w * 0.5), y, Math.round(w), 1)               // túnica azul nos joelhos
	}
	z.rect(C[4], BX - 12, BY - 100, 24, 2)                                                          // orla dourada do véu
	disc(z, PE[4], BX, BY - 92, 6); z.rect(AZ[2], BX - 6, BY - 98, 13, 3); z.px(S[1], BX - 2, BY - 92); z.px(S[1], BX + 2, BY - 92)
	z.rect(PE[3], BX - 1, BY - 89, 3, 1)
	for (const sx of [BX - 7, BX + 7]) cruzinha(z, M[6], sx, BY - 82)                                // estrelas do véu
	disc(z, M[4], BX, BY - 56, 14); disc(z, M[6], BX, BY - 56, 12); disc(z, AZ[2], BX, BY - 56, 10)  // medalhão
	figura(z, BX, BY - 46, 18, { tunica: M[5], manto: M[6], cabelo: C[3] })                          // Menino
	for (const sx of [-1, 1]) { z.rect(PE[4], BX + sx * 16, BY - 58, 4, 4) }                         // mãos segurando o medalhão
	// Faixa de separação.
	z.rect(V[2], BX - BR, BY, 2 * BR + 1, 4); z.rect(M[5], BX - BR, BY + 1, 2 * BR + 1, 1)
	// Comunhão dos Apóstolos: Cristo duas vezes junto ao altar sob o cibório; seis apóstolos de cada lado.
	const CY = BY + 4, CF = CY + 72
	z.rect(AZ[1], BX - BR, CY, 2 * BR + 1, 72)
	z.rect(P[5], BX - 12, CF - 22, 24, 16); z.rect(V[3], BX - 12, CF - 22, 24, 3)                    // altar com toalha
	for (const cx of [BX - 14, BX + 12]) z.rect(P[4], cx, CF - 52, 3, 46)                             // colunas do cibório
	dome(z, P[5], BX, CF - 52, 15); z.rect(P[3], BX - 16, CF - 53, 33, 2); cruzinha(z, M[6], BX, CF - 70)
	figura(z, BX - 24, CF - 2, 40, { tunica: M[6], manto: AZ[2], barba: C[2], vira: -1 })
	figura(z, BX + 24, CF - 2, 40, { tunica: M[6], manto: AZ[2], barba: C[2], vira: 1 })
	z.rect(P[6], BX - 32, CF - 26, 4, 3); disc(z, M[6], BX + 32, CF - 26, 2)                         // pão e cálice
	const cores = [P[5], V[3], FO[3], AZ[3], C[4], P[4]]
	for (let k = 0; k < 6; k++) for (const s of [-1, 1]) {
		const x = BX + s * (46 + k * 16)
		figura(z, x, CF - 2, 34 - (k % 2), { tunica: cores[(k + (s > 0 ? 3 : 0)) % 6], manto: cores[(k + 2) % 6], vira: -s, barba: [C[2], P[5], C[3]][k % 3], cabelo: [C[2], P[5], C[3]][(k + 1) % 3] })
	}
	z.rect(V[2], BX - BR, CF, 2 * BR + 1, 4); z.rect(M[5], BX - BR, CF + 1, 2 * BR + 1, 1)
	// Santos bispos (o registro de baixo, sob o programa do arcebispo Leão).
	const HY = CF + 4
	z.rect(AZ[2], BX - BR, HY, 2 * BR + 1, F0 - 18 - HY)
	for (let k = 0; k < 9; k++) figura(z, BX - BR + 16 + k * 30.5, F0 - 20, 46, { bispo: true, livro: true, barba: k % 3 ? P[5] : C[2], cabelo: k % 3 ? P[4] : C[2] })
	// Sintrono: bancos de pedra em degraus no fundo da abside.
	for (let j = 0; j < 3; j++) { z.rect(K[3 - (j % 2)], BX - BR + j * 6, F0 - 18 + j * 6, 2 * BR + 1 - j * 12, 6); z.rect(K[4], BX - BR + j * 6, F0 - 18 + j * 6, 2 * BR + 1 - j * 12, 1) }
	// Barrados de mármore entre os pilares e a abside, sob os arcanjos.
	for (const [x0, x1] of [[440, 496], [784, 840]]) barrado(z, x0, F0 - 6, x1 - x0, 6)
	// Porta oeste (vinda do nártex), na borda esquerda: arco escuro com a luz do pátio.
	for (let y = 616; y < F0; y++) for (let x = 0; x < 30; x++) {
		if (y < 632 && Math.hypot(x - 8, y - 632) > 22) continue
		z.px(x < 3 ? S[1] : y > 690 ? P[2] : CE[5 + (y > 660 ? 1 : 0)], x, y)
	}
	arco(z, 8, 632, 22, 4)
	// Chão: opus sectile em cima (pórfiro, serpentina, mármore), pedra embaixo.
	z.rect(P[3], 0, F0, W, 14); z.rect(P[5], 0, F0, W, 1)
	for (let x = 0; x < W; x += 32) {
		disc(z, V[3], x + 16, F0 + 7, 5); disc(z, V[4], x + 15, F0 + 6, 2)
		z.rect(FO[3], x + 2, F0 + 3, 6, 6); z.rect(FO[3], x + 24, F0 + 3, 6, 6); z.px(FO[4], x + 2, F0 + 3); z.px(FO[4], x + 24, F0 + 3)
		z.rect(K[0], x, F0 + 1, 1, 13)
	}
	z.rect(K[0], 0, F0 + 13, W, 1)
	mista(z, 0, F0 + 14, W, H - F0 - 14, { escuro: 1, passo: 200, fase: 0 })
	z.save('nave_o03.png')
}

// ------------------------------------------------------------------ templon
// 300x104, pé na linha 103 (fica de x 490 a 790, na largura da abside). Placas de mármore com
// cruzes em roseta (linhas 64..103), colunelos até o epistílio (0..12) com ícones redondos;
// a porta do meio (130..170) aberta. Atrás dos personagens.
{
	const W = 300, H = 104, z = canvas(W, H); seed = 1054
	const placas = [[0, 43], [43, 86], [86, 130], [170, 213], [213, 256], [256, 300]]
	for (const [x0, x1] of placas) {
		const pw = x1 - x0, cx = x0 + Math.round(pw / 2)
		z.rect(P[3], x0, 64, pw, 40); z.rect(P[5], x0, 64, pw, 2); z.rect(P[2], x0 + 2, 68, pw - 4, 32); z.rect(P[4], x0 + 3, 69, pw - 6, 30)
		disc(z, P[2], cx, 84, 10); disc(z, P[4], cx, 84, 8); z.rect(P[2], cx - 1, 77, 3, 15); z.rect(P[2], cx - 7, 83, 15, 3)
		for (const [dx, dy] of [[-5, -5], [5, -5], [-5, 5], [5, 5]]) z.px(P[2], cx + dx, 84 + dy)
	}
	for (const x of [0, 40, 83, 126, 168, 211, 254, 294]) {
		z.rect(P[4], x, 12, 6, 52); z.rect(P[6], x + 1, 12, 1, 52); z.rect(P[2], x + 5, 12, 1, 52)
		z.rect(P[5], x - 1, 10, 8, 3); z.rect(P[3], x - 1, 61, 8, 3)
	}
	z.rect(P[3], 0, 0, W, 10); z.rect(P[5], 0, 0, W, 1); z.rect(P[2], 0, 9, W, 1)                    // epistílio
	for (const x of [22, 64, 106, 194, 236, 278]) { disc(z, M[4], x, 5, 4); disc(z, AZ[1], x, 5, 3); z.px(PE[4], x, 4); disc(z, M[6], x, 3, 1) }
	z.rect(M[6], 149, 0, 3, 9); z.rect(M[6], 146, 2, 9, 2)                                             // cruz sobre a porta
	z.selout(new Set([M[6], PE[4]]))
	z.save('templon_o03.png')
}

// ------------------------------------------------------------------ polykandelon (4 quadros)
{
	const FW = 44, FH = 30, z = canvas(FW * 4, FH); seed = 1061
	for (let f = 0; f < 4; f++) {
		const o = f * FW
		for (const dx of [6, 22, 38]) z.line(M[2], o + 22, 0, o + dx, 16)                          // correntinhas
		z.px(M[4], o + 22, 0)
		for (let x = 2; x < FW - 2; x++) { z.px(M[3], o + x, 17); z.px(M[2], o + x, 19); z.px(M[4], o + x, 18) }   // aro de bronze
		const cores = [V[4], FO[4], AZ[3], V[4], FO[4]]
		for (let k = 0; k < 5; k++) {
			const x = o + 6 + k * 8
			z.rect(cores[k], x - 1, 19, 3, 4); z.px(P[6], x - 1, 19); z.px(M[2], x, 23)                // copo de vidro
			const h = 2 + ((f + k * 3) % 4 === 0 ? 2 : (f + k) % 2)
			z.rect(JAN, x, 18 - h, 1, h); z.px(M[7], x, 18 - h)
			if ((f + k) % 3 === 0) z.px(JAN, x + 1, 17 - h)
		}
		z.rect(M[3], o + 20, 20, 5, 6); z.px(M[5], o + 21, 25); z.px(M[4], o + 22, 28)             // pingente
	}
	z.save('polykandelon.png')
}
{
	const z = canvas(3, 8); z.rect(M[2], 1, 0, 1, 8); z.rect(M[3], 0, 1, 3, 2); z.rect(M[3], 0, 5, 3, 2); z.px(M[4], 0, 1); z.px(M[4], 0, 5)
	z.save('corrente_o03.png')
}

// ------------------------------------------------------------------ candelabro e proskynetarion
{
	const z = canvas(14, 58)
	z.rect(M[2], 6, 14, 2, 38); z.rect(M[4], 6, 14, 1, 38)
	for (const y of [20, 32, 44]) { z.rect(M[3], 5, y, 4, 2); z.px(M[5], 5, y) }
	z.line(M[3], 6, 52, 1, 57); z.line(M[3], 7, 52, 12, 57); z.rect(M[3], 6, 52, 2, 6)
	z.rect(M[4], 2, 12, 10, 2); z.rect(M[5], 2, 12, 10, 1)
	z.rect(P[6], 5, 4, 4, 8); z.px(P[5], 8, 6); z.px(S[0], 6, 3); z.rect(JAN, 6, 0, 2, 3); z.px(M[7], 6, 1)
	z.selout(new Set([JAN, M[7]]))
	z.save('candelabro.png')
}
{
	const z = canvas(26, 52)
	z.rect(M[2], 11, 20, 4, 30); z.rect(M[4], 11, 20, 1, 30); z.rect(M[2], 4, 48, 18, 4); z.rect(M[4], 4, 48, 18, 1)
	for (let x = 1; x < 25; x++) { const y = 16 + Math.round((x - 1) * 0.15); z.rect(M[3], x, y, 1, 5); z.px(M[5], x, y) }   // tampo inclinado
	z.rect(M[1], 4, 2, 18, 15); z.rect(M[6], 5, 3, 16, 13); z.rect(V[2], 5, 3, 16, 1)                    // ícone, fundo de ouro
	disc(z, M[7], 13, 7, 3); disc(z, PE[4], 13, 7, 2); z.rect(V[3], 10, 10, 7, 6); z.rect(AZ[2], 10, 10, 2, 6)
	z.rect(M[2], 19, 0, 1, 3); z.rect(V[4], 18, 3, 3, 3); z.px(JAN, 19, 2)                                   // lamparina
	z.selout(new Set([JAN]))
	z.save('proskynetarion.png')
}

// ------------------------------------------------------------------ feixe e tapete
// Feixe da cúpula: desce para leste (luz do poente entra pelas janelas de oeste). Usado com alfa baixo.
{
	const W = 120, H = 340, z = canvas(W, H)
	for (let y = 0; y < H; y++) {
		const x0 = Math.round(y * 0.18), w = 40 + Math.round(y * 0.12)
		for (let x = x0; x < Math.min(W, x0 + w); x++) {
			const borda = x < x0 + 4 || x > x0 + w - 5
			if (borda && (x + y) % 2) continue
			z.px(M[7], x, y)
		}
	}
	z.save('feixe_o03.png')
}
{
	const z = canvas(64, 6)
	z.rect(V[3], 0, 0, 64, 6); z.rect(M[5], 0, 0, 64, 1); z.rect(V[1], 0, 5, 64, 1)
	for (let x = 0; x < 64; x += 8) { z.px(M[5], x + 3, 2); z.px(M[5], x + 4, 3); z.px(M[5], x + 2, 3) }
	z.save('tapete_o03.png')
}
