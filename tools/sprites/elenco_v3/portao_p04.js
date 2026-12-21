// Gerador das peças da P04 (Portão de Dirráquio, Prólogo). Requer só Node.js.
// Mesmo padrão e mesmas cores de cais_p01.js (rampas do elenco e do cais V3, fora de
// palette.py: exceção aceita pelo dono para o porto); acrescenta as cores do céu do
// ceu_mar (cais_jogavel.js) e o ferro (rampa azul-cinza da paleta do elenco).
// Sala de 640x768, chão em y = 704. A muralha é vista em corte: o túnel do portão passa
// por baixo do adarve (plataforma do graybox em 384..576, y 576) e a escada de pedra
// (degraus do graybox em 96..384) sobe até ele, encostada na face de dentro.
//   fundo.png           640x768  céu do fim da tarde, sol baixo a oeste atrás da cidade,
//                                telhados e cúpula de Dirráquio a oeste, serras da Candávia
//                                a leste, colina com ciprestes fora do portão
//   torre.png           176x232  torre do portão atrás do adarve, ameias e estandarte
//   muralha_portao.png  192x160  corte da muralha: parapeito, adarve, túnel com a grade
//                                levadiça erguida (x 384..576, y 544..704)
//   escada.png          288x96   escada de cantaria de três lances (x 96..384, y 608..704)
//   calcada_topo.png     64x14   calçamento da rua e do túnel (repete em x)
//   terra_topo.png       64x18   estrada de terra fora da muralha, com tufos (repete em x;
//                                topo do chão na linha 4)
//   terra.png            64x56   corpo do chão de terra (repete em x e y)
//   portao_aberto.png    56x92   folha do portão aberta, encostada no túnel (de frente)
//   portao_fechado.png   18x96   folha fechada vista de lado, atravessando o túnel (reserva)
//   carroca.png         104x58   carroça de duas rodas carregada (comboio do EV03)
//   marco.png            14x30   marco miliário da Via Egnatia, fora do portão
// Uso: node tools/sprites/elenco_v3/portao_p04.js
const fs = require('fs'), zip = require('zlib'), path = require('path')
const OUT = path.join(__dirname, '../../../assets/environment/portao_p04/')
fs.mkdirSync(OUT, { recursive: true })

// ------------------------------------------------------------------ paleta (rampas V3)
// Cada rampa vai do mais escuro ao mais claro. O contorno (selout) usa o tom 0 da rampa.
const RAMPAS = {
	madeira: [0x38212b, 0x503032, 0x714136, 0x95563b, 0xb67547, 0xde9653, 0xf9bb64, 0xffdb8e],
	casco: [0x2d1728, 0x38212b, 0x512c2b, 0x71372b, 0x91442c, 0xb4532e, 0xde7039],
	pano: [0x2b2739, 0x433645, 0x63505a, 0x876b6c, 0xb38b74, 0xd9b890, 0xf2d7a8],
	limo: [0x202028, 0x323032, 0x464036, 0x63553c, 0x827242, 0xac9659],
	vermelho: [0x2d1728, 0x4a1729, 0x67192c, 0x8c2031, 0xae2936, 0xd44232],
	sombra: [0x100c1c, 0x1c1325, 0x25192c, 0x362137],
	pele: [0x4b2b3c, 0x66394a, 0x80505b, 0xac7471, 0xdd9b81, 0xffc48c, 0xffe7b5],
	// Cores do cais jogável (cais_jogavel.js): pedra da cantaria e mar do ceu_mar.
	cantaria: [0x171525, 0x282236, 0x302539, 0x39293b, 0x553749, 0xf1ad74],
	mar: [0x281f36, 0x332a47, 0x473451, 0x645273, 0x866078],
	reflexo: [0xe07162, 0xffaf69],
	// Silhuetas distantes do ceu_mar (cidade, igrejas, colinas) e a luz das janelas.
	longe: [0x191930, 0x201f37, 0x31273e, 0x392944, 0x3a2b49, 0x533452, 0x753e53, 0x944d64],
	janela: [0xf9a25d],
	// Céu do ceu_mar (faixas de cima para baixo), nuvens e sol.
	ceu: [0x343254, 0x544365, 0x764f6e, 0x9c5a70, 0xbd6970, 0xd77c70, 0xf19675, 0xffbb83],
	nuvem: [0x714362, 0xa95d70, 0xd47873, 0xe39179],
	sol: [0xffe2a0],
	ferro: [0x1e1c32, 0x2b2943, 0x393753, 0x4a4966, 0x626480, 0x8389a4],
}
const RAMPA_DE = new Map()
for (const [nome, r] of Object.entries(RAMPAS)) r.forEach((c, i) => { if (!RAMPA_DE.has(c)) RAMPA_DE.set(c, [nome, i]) })
const M = RAMPAS.madeira, C = RAMPAS.casco, P = RAMPAS.pano, L = RAMPAS.limo, V = RAMPAS.vermelho, S = RAMPAS.sombra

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
// Meio disco acima de cy (cúpulas, sol).
const dome = (z, c, cx, cy, r) => { for (let y = -r; y <= 0; y++) { const w = Math.round(Math.sqrt(r * r - y * y)); z.rect(c, cx - w, cy + y, 2 * w + 1, 1) } }
const K = RAMPAS.cantaria, F = RAMPAS.longe, CE = RAMPAS.ceu, NU = RAMPAS.nuvem, FE = RAMPAS.ferro
const JAN = RAMPAS.janela[0], SOL = RAMPAS.sol[0]

// Alvenaria em fiadas de 14 px (12 de pedra + junta), como cantaria.png.
function fiadas(z, x0, y0, w, h, tons = [K[3], K[2], K[2]], junta = K[0], luz = K[4]) {
	z.rect(junta, x0, y0, w, h)
	for (let y = y0; y < y0 + h; y += 14) {
		let x = x0 - rand(20)
		while (x < x0 + w) {
			const bw = 14 + rand(16), a = Math.max(x, x0), b = Math.min(x + bw, x0 + w)
			if (b > a) { z.rect(tons[rand(tons.length)], a, y, b - a, Math.min(12, y0 + h - y)); if (luz >= 0) z.rect(luz, a, y, b - a, 1) }
			x += bw + 2
		}
	}
}

// ------------------------------------------------------------------ fundo
// Fim da tarde (as carroças partem "antes de escurecer"). Faixas do ceu_mar com bordas
// pontilhadas, nuvens em fiapos e o sol baixo a oeste, atrás da cidade. Horizonte em
// y = 640: o chão da sala (704) fica 64 px abaixo, como no cais (205 de 288 ≈ mesma altura
// na tela). Serras da Candávia a leste, a estrada sai pela colina fora do portão.
{
	const W = 640, H = 768, z = canvas(W, H); seed = 4041
	const HOR = 640, B0 = 444                                             // fim da faixa 0
	const inicio = i => i === 0 ? 0 : B0 + (i - 1) * 26
	for (let y = 0; y < HOR; y++) {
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
	for (let i = 0; i < 60; i++) z.px(CE[1], rand(W), rand(380))         // primeiras estrelas
	for (let i = 0; i < 110; i++) z.rect(NU[rand(4)], rand(W), 470 + rand(140), 5 + rand(58), 1 + rand(2))
	// Sol baixo atrás da cidade, com halo.
	dome(z, CE[7], 118, 640, 34); dome(z, SOL, 118, 640, 24)
	// Serras distantes: sobem para leste (a Via Egnatia vai para as montanhas).
	for (let x = 0; x < W; x++) {
		const u = x / W, h = Math.round(18 + 84 * u ** 1.4 + 9 * Math.sin(x / 31) + 5 * Math.sin(x / 11 + 2) + rand(2))
		z.rect(F[7], x, HOR - h, 1, h)
		const h2 = Math.round(8 + 40 * u ** 1.2 + 12 * Math.sin(x / 57 + 1) + 4 * Math.sin(x / 17) + rand(2))
		z.rect(F[6], x, HOR - Math.max(2, h2), 1, Math.max(2, h2))
	}
	// Planície e campos até o pé da imagem.
	z.rect(F[5], 0, HOR, W, H - HOR)
	for (let i = 0; i < 260; i++) z.rect([F[4], F[6], F[3]][rand(3)], rand(W), HOR + 2 + rand(H - HOR), 4 + rand(26), 1)
	// Colina perto, fora do portão, com ciprestes.
	for (let x = 470; x < W; x++) { const t = (x - 470) / 170, top = Math.round(706 - 92 * Math.sin(t * Math.PI / 2) + 3 * Math.sin(x / 9)); z.rect(F[4], x, top, 1, H - top); z.px(F[6], x, top) }
	for (const [x, y, h] of [[596, 660, 26], [612, 646, 20], [631, 632, 30], [548, 690, 18]]) {
		for (let j = 0; j < h; j++) { const w = Math.max(1, Math.round(3 * Math.sin(Math.PI * (j + 2) / (h + 2)))); z.rect(F[1], x - w, y - h + j, 2 * w + 1, 1) }
		z.px(F[3], x - 1, y - h + 4); z.px(F[3], x - 2, y - h + 9)
	}
	// Dirráquio a oeste: casas, uma cúpula e uma torre sineira, janelas acesas.
	const casa = (x, w, topo, telhado) => {
		z.rect(F[3], x, topo, w, H - topo); z.rect(F[6], x, topo, 1, H - topo)  // fachada, quina ao sol
		for (let k = 0; k < telhado; k++) z.rect(F[2], x - 2 + k, topo - k, w + 4 - 2 * k, 1)
		z.rect(F[6], x - 2, topo, Math.round(w / 2), 1)
		for (let wx = x + 4; wx < x + w - 5; wx += 11) if (rand(3)) { z.rect(F[1], wx, topo + 8, 4, 6); if (rand(2)) z.rect(JAN, wx + 1, topo + 9, 2, 4) }
	}
	casa(-6, 40, 618, 10); casa(30, 34, 630, 9); casa(150, 46, 612, 12); casa(196, 30, 626, 8)
	casa(300, 44, 620, 11); casa(340, 40, 634, 9)
	// Igreja com cúpula sobre tambor (como as do ceu_mar).
	z.rect(F[4], 76, 600, 64, H - 600); z.rect(F[6], 76, 600, 2, H - 600)
	z.rect(F[3], 92, 584, 32, 18); dome(z, F[3], 108, 584, 16); z.rect(F[6], 92, 584, 1, 16)
	z.rect(F[2], 107, 558, 3, 12); z.rect(F[2], 103, 562, 11, 2)
	for (let wx = 82; wx < 136; wx += 9) { z.rect(F[0], wx, 612, 5, 14); dome(z, F[0], wx + 2, 612, 2); z.rect(JAN, wx, 614, 2, 10) }
	// Torre sineira.
	z.rect(F[4], 254, 566, 22, H - 566); z.rect(F[6], 254, 566, 1, H - 566)
	for (let k = 0; k < 9; k++) z.rect(F[2], 252 + k, 566 - k, 26 - 2 * k, 1)
	z.rect(F[0], 260, 578, 10, 12); dome(z, F[0], 265, 578, 5); z.rect(RAMPAS.madeira[3], 263, 581, 4, 5)
	z.save('fundo.png')
}

// ------------------------------------------------------------------ torre do portão
// Atrás do adarve: o pé dela some atrás da laje (topo do adarve em 576 = linha 224).
// Mais escura que a muralha da frente (um tom abaixo), contraluz a oeste, seteiras e
// uma janela acesa da guarda; estandarte vermelho no mastro.
{
	const W = 176, H = 232, z = canvas(W, H); seed = 1453
	const T = 34                                                          // topo das ameias
	fiadas(z, 0, T + 14, W, H - T - 14, [K[2], K[1], K[2]], K[0], K[3])
	// Ameias: sete merlões.
	for (let k = 0; k < 7; k++) {
		const x = 2 + k * 25
		z.rect(K[0], x, T, 18, 14); z.rect(K[2], x + 1, T + 1, 16, 12); z.rect(K[4], x + 1, T + 1, 16, 1); z.rect(K[3], x + 1, T + 1, 1, 12)
	}
	z.rect(K[0], 0, T + 14, W, 3); z.rect(K[3], 0, T + 14, W, 1)              // cordão sob as ameias
	// Contraluz a oeste e sombra a leste.
	for (let y = T + 14; y < H; y++) { z.px(K[5], 0, y); z.px(K[4], 1, y); z.rect(K[0], W - 5, y, 5, 1) }
	// Seteiras em cruz.
	for (const [x, y] of [[34, 84], [138, 84], [34, 156], [138, 156]]) {
		z.rect(S[0], x, y, 3, 18); z.rect(S[0], x - 3, y + 6, 9, 2); z.rect(K[3], x - 1, y - 1, 5, 1)
	}
	// Janela da guarda, em arco, com luz.
	z.rect(K[0], 79, 112, 18, 26); dome(z, K[0], 88, 112, 9)
	z.rect(S[1], 81, 112, 14, 24); dome(z, S[1], 88, 112, 7)
	z.rect(JAN, 83, 114, 10, 20); dome(z, JAN, 88, 114, 5); z.rect(M[6], 84, 115, 3, 8)
	z.rect(K[4], 78, 138, 20, 2); z.rect(K[5], 78, 138, 20, 1)
	// Mastro e estandarte.
	z.rect(M[1], 140, 2, 2, T); z.px(M[5], 140, 1)
	for (let x = 0; x < 26; x++) {
		const y0 = 5 + Math.round(2 * Math.sin(x / 4)), h = 14 - Math.round(x * 0.25)
		z.rect(V[3], 142 + x, y0, 1, h); z.px(V[5], 142 + x, y0); z.px(V[1], 142 + x, y0 + h - 1)
	}
	z.rect(M[6], 150, 9, 2, 8); z.rect(M[6], 147, 11, 8, 2)                  // cruz dourada
	z.save('torre.png')
}

// ------------------------------------------------------------------ muralha em corte
// x 384..576, y 544..704. Linhas 0..31: parapeito na borda de fora (leste). 32..63: laje
// do adarve (topo = plataforma do graybox, y 576). 64..159: túnel do portão, escuro no
// meio e mais claro nas bocas; abóbada vista por baixo; grade levadiça erguida junto à
// boca oeste. A boca leste dá para a estrada.
{
	const W = 192, H = 160, z = canvas(W, H); seed = 1082
	// Parapeito (perfil): bloco de 22 px com capa, face oeste ao sol.
	fiadas(z, 170, 8, 22, 24, [K[3], K[2]], K[0], K[4])
	z.rect(K[0], 168, 4, 24, 5); z.rect(K[4], 169, 4, 23, 3); z.rect(K[5], 169, 4, 23, 1)
	for (let y = 9; y < 32; y++) z.px(K[4], 170, y)
	// Laje do adarve.
	fiadas(z, 0, 34, W, 24)
	z.rect(K[5], 0, 32, W, 1); z.rect(K[4], 0, 33, W, 1)
	for (let x = 0; x < W; x += 3 + rand(5)) z.px(K[3], x, 33)            // capa gasta
	z.rect(K[0], 0, 58, W, 6); z.rect(K[3], 0, 58, W, 2); z.rect(K[2], 0, 60, W, 2)  // cornija
	for (let y = 32; y < 64; y++) { z.px(K[5], 0, y); z.px(K[4], 1, y); z.px(K[0], W - 1, y) }
	// Túnel: fundo em fiadas apagadas, luz caindo para o meio.
	for (let y = 64; y < H; y++) for (let x = 0; x < W; x++) {
		const d = Math.min(x, W - 1 - x)
		z.px(d < 4 ? S[3] : d < 12 ? S[2] : d < 30 ? S[1] : S[0], x, y)
	}
	for (let y = 72; y < H; y += 14) {
		let x = -rand(20)
		while (x < W) {
			const bw = 18 + rand(16)
			for (let i = Math.max(0, x); i < Math.min(W, x + bw); i++) {
				const d = Math.min(i, W - 1 - i), c = d < 12 ? S[3] : d < 40 ? S[2] : S[1]
				z.px(c, i, y)                                                  // junta de cima, mais clara
			}
			x += bw + 2
		}
	}
	// Abóbada vista por baixo: aduelas e a sombra que ela faz.
	z.rect(K[1], 0, 64, W, 6)
	for (let x = 0; x < W; x += 12) z.rect(K[0], x, 64, 1, 6)
	z.rect(K[2], 0, 64, W, 1); z.rect(S[0], 0, 70, W, 2)
	// Bocas: arestas da muralha (oeste ao sol, leste na sombra).
	for (let y = 64; y < H; y++) { z.px(K[4], 0, y); z.px(K[3], 1, y); z.px(K[1], W - 1, y) }
	// Grade levadiça erguida: só os dentes aparecem, saindo da ranhura.
	z.rect(S[0], 14, 64, 22, 3)
	for (let x = 16; x < 36; x += 4) { z.rect(FE[2], x, 66, 2, 12); z.px(FE[4], x, 66); z.rect(FE[1], x, 78, 2, 1); z.px(FE[3], x, 79) }
	z.rect(FE[2], 15, 70, 22, 2); z.rect(FE[4], 15, 70, 22, 1)
	z.save('muralha_portao.png')
}

// ------------------------------------------------------------------ escada de cantaria
// x 96..384, y 608..704: três lances de 96 px, 32 de altura cada (os degraus do graybox,
// atravessáveis por baixo). Encostada na face de dentro da muralha: atrás do jogador.
// Pisos com quina ao sol, espelhos com contraluz a oeste; a pedra é um tom abaixo da
// muralha, para a escada ficar atrás.
{
	const W = 288, H = 96, z = canvas(W, H); seed = 1071
	for (let k = 0; k < 3; k++) {
		const x0 = k * 96, y0 = 64 - k * 32
		fiadas(z, x0, y0 + 4, 96, H - y0 - 4, [K[2], K[2], K[1]], K[0], K[3])   // um tom abaixo da muralha
		z.rect(K[5], x0, y0, 96, 1); z.rect(K[4], x0, y0 + 1, 96, 2); z.rect(K[0], x0, y0 + 3, 96, 1)
		z.rect(S[1], x0, y0 + 4, 96, 1)                                          // sombra do piso saliente
		for (let x = x0; x < x0 + 96; x += 4 + rand(7)) z.px(K[3], x, y0 + 1)    // piso gasto
		for (let y = y0; y < H; y++) { z.px(K[5], x0, y); z.px(K[4], x0 + 1, y) }
	}
	z.save('escada.png')
}

// ------------------------------------------------------------------ chão
// Calçamento: pedras arredondadas, topo ao sol; embaixo continua com cantaria.png.
{
	const z = canvas(64, 14); seed = 330
	z.rect(K[0], 0, 0, 64, 14)
	for (const [y, h] of [[1, 5], [7, 6]]) {
		let x = y === 1 ? -3 : -8
		while (x < 64) {
			const w = 6 + rand(5)
			for (let i = 0; i < w; i++) {
				const xi = (x + i + 64) % 64, borda = i === 0 || i === w - 1
				z.rect(rand(3) ? K[2] : K[3], xi, y + (borda ? 1 : 0), 1, h - (borda ? 2 : 0))
				z.px(y === 1 ? K[4] : K[3], xi, y + (borda ? 1 : 0))
			}
			x += w + 1
		}
	}
	for (let x = 0; x < 64; x++) if (z.get(x, 1) === K[4] && rand(3) === 0) z.px(K[5], x, 1)
	z.rect(K[4], 0, 0, 64, 1)
	z.save('calcada_topo.png')
}
// Estrada de terra (topo na linha 4, tufos acima) e o corpo do chão de terra.
{
	const z = canvas(64, 18); seed = 77
	z.rect(L[2], 0, 4, 64, 14); z.rect(L[4], 0, 4, 64, 1); z.rect(L[3], 0, 5, 64, 2)
	for (let i = 0; i < 40; i++) z.px([L[3], L[1], L[4]][rand(3)], rand(64), 6 + rand(12))
	for (const x of [3, 14, 29, 41, 55]) {
		for (let j = 0; j < 4; j++) { z.px(L[3], x + j - 1, 3 - Math.floor(j / 2)); z.px(L[4], x + j, 4 - (j % 2)) }
		z.px(L[5], x + 1, 1)
	}
	z.save('terra_topo.png')
}
{
	const z = canvas(64, 56); seed = 78
	z.rect(L[1], 0, 0, 64, 56)
	for (let i = 0; i < 70; i++) { const x = rand(64), y = rand(56); z.px(L[2], x, y); if (rand(3) === 0) z.px(L[0], x + 1, y + 1) }
	for (let i = 0; i < 10; i++) { const x = rand(62), y = rand(54); z.rect(L[3], x, y, 2, 1); z.px(L[0], x, y + 1) }
	z.save('terra.png')
}

// ------------------------------------------------------------------ folhas do portão
// Aberta: de frente, encostada na parede do túnel, na sombra. Tábuas verticais, três
// ferragens com dobradiças de voluta (lado das dobradiças a leste, junto à boca), cravos
// e a argola. Fechada: de lado, atravessando o túnel (para o estado fechado do EV02).
{
	const W = 56, H = 92, z = canvas(W, H); seed = 1100
	for (let x = 0; x < W; x += 8) {
		z.rect(rand(2) ? M[1] : M[2], x, 0, 8, H); z.rect(M[0], x + 7, 0, 1, H); z.rect(M[2], x, 0, 1, H)
		for (let k = 0; k < 3; k++) z.rect(M[0], x + 2 + rand(4), rand(H - 10), 1, 4 + rand(6))   // veios
	}
	for (const y of [12, 44, 76]) {
		z.rect(FE[1], 6, y, W - 6, 4); z.rect(FE[3], 6, y, W - 6, 1); z.rect(FE[0], 6, y + 4, W - 6, 1)
		// voluta na ponta de dentro (oeste)
		z.rect(FE[1], 2, y - 3, 4, 10); z.px(FE[3], 2, y - 3); z.px(FE[3], 3, y - 4); z.px(FE[1], 1, y + 6)
		for (let x = 12; x < W; x += 8) z.px(FE[5], x, y + 2)                      // cravos
		z.rect(FE[2], W - 4, y - 2, 4, 8); z.px(FE[4], W - 4, y - 2)                // nó da dobradiça
	}
	z.rect(FE[0], 16, 56, 7, 7); z.rect(S[0], 18, 58, 3, 3); z.px(FE[4], 17, 56); z.px(FE[3], 16, 59)  // argola
	z.selout()
	z.save('portao_aberto.png')
}
{
	const W = 18, H = 96, z = canvas(W, H)
	z.rect(M[2], 3, 0, 12, H); z.rect(M[3], 4, 0, 3, H); z.rect(M[4], 4, 0, 1, H); z.rect(M[1], 12, 0, 3, H)
	for (const y of [12, 44, 76]) { z.rect(FE[1], 0, y, W, 4); z.rect(FE[3], 0, y, W, 1); z.px(FE[5], 2, y + 2); z.px(FE[5], 15, y + 2) }
	z.selout()
	z.save('portao_fechado.png')
}

// ------------------------------------------------------------------ carroça
// Carroça de duas rodas (uma à vista), varais apoiados no chão a oeste, carga de sacos,
// uma ânfora amarrada e a lona; escora atrás. Luz de oeste.
{
	const W = 104, H = 58, z = canvas(W, H); seed = 1096
	// Varais: da frente da caixa até o chão.
	for (let k = 0; k <= 22; k++) { const x = 22 - k, y = 33 + Math.round(k * 1.05); z.px(M[1], x, y + 1); z.px(M[3], x, y) }
	z.rect(M[2], 0, 55, 4, 3)
	// Escora traseira.
	z.rect(M[1], 94, 38, 3, 20); z.rect(M[3], 94, 38, 1, 20)
	// Carga: sacos, ânfora e lona.
	for (const [x, y, w, h] of [[30, 12, 20, 16], [48, 8, 22, 20], [68, 14, 18, 14]]) {
		z.rect(P[4], x + 2, y, w - 4, h); z.rect(P[4], x, y + 2, w, h - 2); z.rect(P[5], x + 2, y + 1, Math.round(w / 2), 2)
		z.rect(P[3], x + w - 4, y + 3, 3, h - 3); z.rect(P[2], x + Math.round(w / 2), y + 3, 1, 4)
	}
	z.rect(C[4], 84, 6, 9, 20); z.rect(C[5], 85, 8, 2, 14); z.rect(C[3], 90, 8, 3, 18); z.rect(C[4], 86, 2, 5, 4); z.rect(C[3], 87, 0, 3, 2)
	for (let x = 24; x < 96; x++) { const y = 22 + Math.round(2 * Math.sin(x / 6)); z.rect(P[2], x, y, 1, 28 - y); z.px(P[3], x, y) }  // lona
	z.line(P[1], 40, 12, 44, 27); z.line(P[1], 64, 8, 62, 27)                     // cordas
	// Caixa de tábuas.
	z.rect(M[2], 20, 26, 80, 12); z.rect(M[4], 20, 26, 80, 2); z.rect(M[5], 20, 26, 80, 1)
	z.rect(M[1], 20, 31, 80, 1); z.rect(M[1], 20, 35, 80, 1)
	for (const x of [20, 46, 72, 98]) { z.rect(M[1], x, 24, 2, 16); z.px(M[4], x, 24) }
	z.rect(M[0], 22, 38, 76, 2)
	// Roda: aro de 15, raios, cubo e o aro de ferro.
	const cx = 58, cy = 43, r = 14
	for (let y = -r - 1; y <= r + 1; y++) for (let x = -r - 1; x <= r + 1; x++) {
		const d = Math.hypot(x, y)
		if (d > r + 0.5) continue
		if (d > r - 1) z.px(FE[2], cx + x, cy + y)
		else if (d > r - 4) z.px(x < 0 && y < 0 ? M[4] : M[3], cx + x, cy + y)
	}
	for (let k = 0; k < 8; k++) { const a = k * Math.PI / 4; z.line(M[2], cx, cy, cx + Math.round(Math.cos(a) * (r - 3)), cy + Math.round(Math.sin(a) * (r - 3))) }
	z.rect(M[1], cx - 3, cy - 3, 7, 7); z.rect(M[4], cx - 2, cy - 2, 4, 4); z.px(FE[4], cx, cy)
	z.selout()
	z.save('carroca.png')
}

// ------------------------------------------------------------------ marco miliário
// Coluna baixa de pedra com a inscrição gasta, junto à estrada fora do portão.
{
	const W = 14, H = 30, z = canvas(W, H)
	z.rect(K[3], 2, 4, 10, 22); z.rect(K[4], 3, 4, 2, 22); z.rect(K[5], 3, 4, 1, 22); z.rect(K[2], 9, 4, 3, 22)
	z.rect(K[4], 1, 2, 12, 3); z.rect(K[5], 2, 2, 10, 1)
	z.rect(K[2], 0, 26, 14, 4); z.rect(K[3], 0, 26, 14, 1)
	for (const y of [8, 11, 14, 17]) z.rect(K[1], 4, y, 3 + (y % 3), 1)
	z.selout()
	z.save('marco.png')
}
