// Gerador das peças novas da P01 (Cais de Dirráquio, Prólogo). Requer só Node.js.
// Mesmas cores do elenco e do cais V3 (paleta de raster.js), fora de palette.py:
// exceção aceita pelo dono para o porto. Nenhuma cor fora de PAL é usada.
//   navio_mercante.png  264x124  navio mercante bizantino atracado, vela latina recolhida
//                                (decoração, sem colisão; proa a oeste, popa junto ao cais)
//   cais_borda.png       16x72   ponta oeste do cais: pedras da quina, faixa molhada e limo
//   agua_frente.png     256x48   água da frente, 4 quadros de 64 (6 FPS), repete em x
//   prancha.png          88x28   prancha de desembarque, do convés do navio ao cais
//   degrau_meio.png      64x24   degrau baixo de cantaria (24 px), repete em x
//   degrau_esq.png       16x24   ponta oeste do degrau (face iluminada)
//   degrau_dir.png       16x24   ponta leste do degrau (face na sombra)
//   tabuas.png           32x10   borda do tablado de tábuas (repete em x)
//   estaca.png           12x72   estaca do tablado, molhada embaixo (linha d'água a 30 px)
//   escora.png           32x24   mão-francesa entre estaca e tablado
//   arco_leste.png       96x128  arco pleno da saída leste, para os armazéns (passável)
//   muro_quina.png       12x56   quina oeste do muro do arco (repete em y, fiadas de 14)
//   amarra.png           64x16   cabo do navio ao cabeço, com barriga
//   amarra_longa.png    112x24   idem, mais longo
//   muralhas.png        640x64   muralhas de Dirráquio na linha do horizonte (parallax L3,
//                                repete em x; pé na linha 63 = horizonte do ceu_mar, y 205)
// Uso: node tools/sprites/elenco_v3/cais_p01.js
const { blocoPedra, rngLocal } = require('./pedra')
const fs = require('fs'), zip = require('zlib'), path = require('path')
const OUT = path.join(__dirname, '../../../assets/environment/cais_p01/')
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

// ------------------------------------------------------------------ navio mercante
// Casco longo de tábuas, cortado pouco abaixo da linha d'água (a faixa de água da P01
// cobre o resto). Duas cintas, faixa vermelha gasta, olho na proa, popa curva (aphlaston)
// com cabine baixa e leme lateral, um mastro com a verga latina baixada e a vela enrolada.
// Luz do sol baixo a oeste: contraluz quente na borda esquerda e no topo.
{
	const W = 264, H = 124, z = canvas(W, H)
	const X0 = 16, X1 = 236                       // casco (sem roda de proa e cadaste)
	const AGUA = 110                              // linha d'água; o desenho para em AGUA + 6
	const u = x => (x - X0) / (X1 - X0)
	// Tosado: baixo no meio, sobe suave na proa e mais na popa.
	const tosado = x => Math.round(64 - 16 * Math.max(0, (0.2 - u(x)) / 0.2) ** 2 - 22 * Math.max(0, (u(x) - 0.72) / 0.28) ** 2)
	// Fundo visível: reto no meio, sobe em curva nas pontas (proa mais fina que a popa).
	const fundo = x => {
		const b = AGUA + 6, dp = x - X0, dr = X1 - x
		if (dp < 30) return Math.round(tosado(x) + (b - tosado(x)) * Math.sqrt(Math.max(0, 1 - ((30 - dp) / 30) ** 2)))
		if (dr < 18) return Math.round(tosado(x) + (b - tosado(x)) * Math.sqrt(Math.max(0, 1 - ((18 - dr) / 18) ** 2)))
		return b
	}

	// --- leme lateral (atrás do casco)
	for (let k = 0; k <= 72; k++) { const x = 222 + k * 0.36, y = 38 + k; z.px(M[1], x, y); z.px(M[2], x + 1, y); z.px(M[3], x + 2, y) }
	for (let k = 0; k < 22; k++) z.rect(k < 2 ? M[3] : M[2], 240 + Math.round(k * 0.36), 88 + k, 6, 1)   // pá, junto à popa

	// --- mastro e cordame
	const MX = 116
	z.rect(M[1], MX, 4, 5, 62); z.rect(M[2], MX + 1, 4, 3, 62); z.rect(M[4], MX + 1, 4, 1, 62)
	z.rect(M[0], MX - 1, 2, 7, 4); z.rect(M[3], MX, 2, 3, 1)
	for (let y = 20; y < 60; y += 13) z.rect(M[0], MX, y, 5, 1)
	z.line(S[2], MX + 2, 6, 20, 46)                                          // estai de vante
	z.line(S[2], MX + 3, 6, 196, 48); z.line(S[2], MX + 3, 8, 172, 56)      // ovéns
	for (let k = 0; k < 13; k++) z.rect(V[k < 3 ? 2 : 3], MX + 5 + k, 3 + Math.floor(k / 5), 1, Math.max(1, 3 - Math.floor(k / 5)))

	// --- verga latina baixada em diagonal, vela enrolada
	const VA = [30, 56], VB = [222, 8]
	const vy = x => Math.round(VA[1] + (VB[1] - VA[1]) * (x - VA[0]) / (VB[0] - VA[0]))
	for (let x = VA[0]; x <= VB[0]; x++) { const y = vy(x); z.px(M[3], x, y - 1); z.px(M[2], x, y); z.px(M[1], x, y + 1) }
	for (let x = 50; x <= 204; x++) {
		const t = (x - 50) / 154, esp = Math.round(2 + 6 * Math.sin(Math.PI * t) ** 0.7), y = vy(x)
		for (let k = 0; k < esp; k++) {
			let i = k === 0 ? 5 : k < 3 ? 4 : k < esp - 1 ? 3 : 2
			if ((x + 2 * k) % 11 < 2 && k > 0) i = Math.max(1, i - 1)      // dobras
			z.px(P[i], x, y + 1 + k)
		}
		if (x % 19 === 7) for (let k = 0; k <= esp; k++) z.px(M[0], x, y + k)   // rizes
	}
	z.line(S[2], MX + 1, 6, MX - 8, vy(MX - 8))                             // adriça

	// --- casco: tábuas de 5 px seguindo o tosado, emendas desencontradas
	const emendas = new Map()
	for (let k = 0; k < 12; k++) { const xs = []; for (let x = X0 + rand(30); x < X1; x += 26 + rand(26)) xs.push(x); emendas.set(k, new Set(xs)) }
	for (let x = X0; x <= X1; x++) {
		const top = tosado(x), bot = fundo(x)
		for (let y = top; y <= bot; y++) {
			const d = y - top
			let c
			if (d === 0) c = M[5]
			else if (d === 1) c = M[3]
			else if (d < 4) c = M[0]                                           // sombra sob o alcatrate
			else if (d < 9) c = C[4]                                           // tábua alta, iluminada
			else if (d < 12) c = d === 9 ? C[3] : C[0]                         // cinta alta (escura)
			else if (d < 15) c = d === 12 ? V[3] : V[2]                        // faixa vermelha gasta
			else if (d >= 27 && d < 30) c = d === 27 ? C[3] : C[0]             // cinta baixa
			else {
				const k = Math.floor((d - 15) / 5), costura = (d - 15) % 5 === 4
				const tom = d < 27 ? 3 : y < AGUA - 10 ? 2 : 1
				c = costura || emendas.get(k)?.has(x) ? C[Math.max(0, tom - 2)] : C[tom]
			}
			if (y >= AGUA) c = y === AGUA ? L[3] : (y === AGUA + 1 ? L[2] : S[2])
			else if (y >= AGUA - 4 && (x * 3 + y) % 7 === 0) c = L[2]          // limo
			z.px(c, x, y)
		}
	}
	// Pregos nas cintas.
	for (let x = X0 + 12; x < X1 - 8; x += 14) { z.px(M[5], x, tosado(x) + 10); z.px(M[5], x + 7, tosado(x + 7) + 28) }
	// Contraluz de oeste: 1 px quente na borda esquerda do casco acima d'água.
	for (let y = 0; y < AGUA; y++) for (let x = 0; x < 60; x++) {
		const c = z.get(x, y); if (c < 0) continue
		const [nome, i] = RAMPA_DE.get(c); if (nome === 'casco' || nome === 'vermelho') z.px(RAMPAS[nome][Math.min(RAMPAS[nome].length - 1, i + 2)], x, y)
		break
	}

	// --- roda de proa curvada para dentro
	const proa = [[X0, 54], [13, 48], [11, 42], [10, 36], [11, 31], [14, 28], [17, 28], [18, 31], [16, 33]]
	for (let i = 0; i < proa.length - 1; i++) {
		const [a, b] = proa[i], [c, d] = proa[i + 1]
		z.line(C[2], a, b, c, d); z.line(C[2], a + 1, b, c + 1, d); z.line(C[5], a - 1, b, c - 1, d)
	}
	// Olho na proa.
	{ const x = 26, y = tosado(26) + 16; z.rect(S[1], x, y, 7, 3); z.rect(P[5], x + 1, y, 4, 2); z.rect(S[0], x + 3, y, 2, 2) }

	// --- popa: cadaste que sobe e se curva para dentro (aphlaston)
	const popa = [[X1, 50], [X1 + 3, 42], [X1 + 5, 34], [X1 + 6, 26], [X1 + 5, 19], [X1 + 2, 14], [X1 - 2, 12], [X1 - 5, 14], [X1 - 5, 18], [X1 - 2, 19]]
	for (let i = 0; i < popa.length - 1; i++) {
		const [a, b] = popa[i], [c, d] = popa[i + 1]
		for (let e = 0; e < 3; e++) z.line(C[e === 0 ? 5 : 2], a + e - 1, b, c + e - 1, d)
	}
	for (let y = 50; y <= fundo(X1); y++) z.rect(C[2], X1 + 1, y, 3, 1)
	// Cabine baixa à ré: paredes de tábua, teto, porta escura.
	{
		const x0 = 186, x1 = 224, base = x => tosado(x) + 1, alt = 18
		for (let x = x0; x <= x1; x++) {
			const yb = base(x), yt = yb - alt
			for (let y = yt; y < yb; y++) z.px((y - yt) % 5 === 4 ? M[1] : x < x0 + 2 ? M[4] : M[2], x, y)
			z.px(M[5], x, yt - 1); z.px(M[3], x, yt - 2); z.px(M[0], x, yt)
		}
		z.rect(S[1], x0 + 8, base(x0 + 8) - 13, 7, 13); z.rect(M[1], x0 + 7, base(x0 + 8) - 14, 9, 1)
		// Cruz pintada na parede da cabine.
		const cx = 210, cy = base(210) - 10; z.rect(V[3], cx - 1, cy - 4, 3, 9); z.rect(V[3], cx - 4, cy - 1, 9, 3); z.rect(V[4], cx, cy - 3, 1, 7)
	}

	// --- carga no convés: ânforas e fardos de pano amarrados
	const anfora = (x, y) => {
		z.rect(C[3], x - 3, y - 9, 7, 8); z.rect(C[5], x - 2, y - 9, 2, 6); z.rect(C[1], x + 2, y - 8, 2, 6)
		z.rect(C[3], x - 1, y - 12, 3, 3); z.px(C[5], x - 1, y - 12); z.px(C[1], x - 2, y - 11); z.px(C[1], x + 2, y - 11)
	}
	const fardo = (x, y, w, h) => {
		// Lona crua, no tom dos sacos do cais V3 (pano claro com sombra quente).
		z.rect(P[3], x, y - h, w, h); z.rect(P[4], x, y - h, w - 2, h - 2); z.rect(P[5], x + 1, y - h, w - 4, 2); z.rect(P[5], x, y - h + 1, 2, h - 3)
		z.rect(M[2], x + Math.floor(w / 3), y - h, 1, h); z.rect(M[2], x, y - Math.floor(h / 2), w, 1)
	}
	for (const x of [44, 53, 62]) anfora(x, tosado(x) + 1)
	fardo(70, tosado(76) + 1, 20, 10); fardo(90, tosado(96) + 1, 14, 8)
	for (const x of [136, 145]) anfora(x, tosado(x) + 1)
	fardo(152, tosado(160) + 1, 18, 11); fardo(169, tosado(174) + 1, 12, 7)

	z.selout(new Set(S))
	z.save('navio_mercante.png')
}

const K = RAMPAS.cantaria, MAR = RAMPAS.mar, REF = RAMPAS.reflexo

// ------------------------------------------------------------------ ponta oeste do cais
// Encaixa à esquerda da cantaria (x da peça + 16 = início da cantaria; chão em y = 0 da peça).
// Pedra de coroamento saliente 3 px para oeste, quina com contraluz do sol baixo, blocos
// de quina alternando comprido e curto. A água fica 30 px abaixo do topo (linha d'água do
// navio): acima dela, faixa molhada escura e limo rente à pedra.
{
	const W = 16, H = 72, z = canvas(W, H), AGUA = 30
	// Coroamento (topo, 14 px, igual à cantaria_topo) com a ponta saliente.
	z.rect(K[0], 0, 0, W, 14)
	z.rect(K[3], 1, 0, W - 1, 12); z.rect(K[5], 1, 0, W - 1, 2); z.rect(K[5], 1, 0, 1, 12)
	z.rect(K[4], 2, 2, 1, 10); z.rect(K[1], 1, 11, W - 1, 1)
	// Corpo recuado 3 px; fiadas de 14 px casando com a cantaria.
	z.rect(S[1], 0, 14, 4, H - 14)                                          // sombra sob o coroamento
	for (let r = 1; r * 14 < H; r++) {
		const y = r * 14, w = r % 2 ? 7 : 12, molhado = y > AGUA - 6
		z.rect(K[0], 4, y, W - 4, 14)
		for (const [x0, ww] of [[5, w], [w + 7, W - w - 7]]) {
			if (ww <= 1) continue
			z.rect(molhado ? K[1] : [K[3], K[2]][r % 2], x0, y, ww, 12)
			z.rect(molhado ? K[2] : K[4], x0, y, ww, 2)
		}
		if (!molhado) z.rect(K[4], 5, y + 2, 1, 10)                         // contraluz na quina
	}
	z.rect(S[1], 4, 14, 1, 2)
	// Faixa molhada: limo rente (1–3 px) na linha d'água e escorridos curtos para cima.
	// Faixa molhada (4 px) escurecendo a pedra e limo rente de 1–2 px na linha d'água.
	for (let x = 5; x < W; x++) for (let y = AGUA - 5; y < AGUA; y++) {
		const c = z.get(x, y); if (c === K[0]) continue
		z.px(y >= AGUA - 2 ? ((x % 3) ? L[2] : L[1]) : K[1], x, y)
	}
	for (let x = 5; x < W; x += 5) z.px(L[3], x, AGUA - 3)
	z.rect(S[1], 4, AGUA + 1, W - 4, H - AGUA - 1)
	z.save('cais_borda.png')
}

// ------------------------------------------------------------------ água da frente
// 4 quadros de 64 px; cada quadro desloca ondas e riscos 16 px, então o ciclo fecha e
// a faixa repete em x sem emenda. Topo recortado (cristas), fundo escuro em pontilhado 2x2.
{
	const QW = 64, H = 48, NQ = 4, z = canvas(QW * NQ, H)
	const riscos = []
	for (let i = 0; i < 26; i++) riscos.push([rand(QW), 6 + rand(H - 14), 3 + rand(9), [MAR[3], MAR[1], MAR[3], MAR[4]][rand(4)]])
	const brilhos = []
	for (let i = 0; i < 7; i++) brilhos.push([rand(QW), 4 + rand(8), 2 + rand(6), REF[rand(2)]])
	for (let q = 0; q < NQ; q++) {
		const ox = q * QW, d = q * 16
		const crista = x => 3 + Math.round(1.5 * Math.sin((x + d) / QW * 2 * Math.PI * 2) + Math.sin((x - d * 2) / QW * 2 * Math.PI))
		for (let x = 0; x < QW; x++) {
			const c0 = crista(x)
			for (let y = c0; y < H; y++) {
				let c = y === c0 ? MAR[4] : y < c0 + 2 ? MAR[3] : MAR[2]
				if (y > 34 && (x + y) % 2 === 0) c = MAR[1]
				if (y > 42) c = (x + y) % 2 === 0 ? MAR[0] : MAR[1]
				z.px(c, ox + x, y)
			}
		}
		const risco = (x, y, w, c) => { for (let k = 0; k < w; k++) { const X = ((x + k + d) % QW + QW) % QW; if (y > crista(X) + 1) z.px(c, ox + X, y) } }
		for (const [x, y, w, c] of riscos) risco(x, y, w, c)
		for (const [x, y, w, c] of brilhos) risco(x - d / 2, y, w, c)
	}
	z.save('agua_frente.png')
}

// ------------------------------------------------------------------ prancha de desembarque
// Tábua grossa em diagonal: alto à esquerda (borda do navio, antes da cabine), baixo à
// direita (topo do cais, linha 24 da peça = chão). Ripas e corrimão de corda em dois postes.
{
	const W = 88, H = 28, z = canvas(W, H)
	const y0 = 6, y1 = 21, yb = x => y0 + (y1 - y0) * x / (W - 1)
	// Postes primeiro (a tábua passa na frente da base deles).
	for (const x of [6, 78]) { const y = Math.round(yb(x)); z.rect(M[1], x, y - 10, 3, 11); z.rect(M[3], x, y - 10, 1, 10); z.px(M[5], x, y - 10) }
	// Corda entre os postes, com barriga.
	for (let x = 8; x <= 78; x++) {
		const t = (x - 8) / 70, y = Math.round(yb(8) - 8 + (yb(78) - yb(8)) * t + 3 * Math.sin(Math.PI * t))
		z.px(P[5], x, y); z.px(P[3], x, y + 1)
	}
	for (let x = 0; x < W; x++) {
		const y = Math.round(yb(x))
		z.px(M[6], x, y); z.px(M[5], x, y + 1); z.px(M[4], x, y + 2); z.px(M[3], x, y + 3); z.px(M[2], x, y + 4)
		if (x % 8 === 4) { z.px(M[3], x, y - 1); z.px(M[3], x + 1, y - 1); z.px(M[6], x, y - 1) }   // ripas
	}
	z.selout(new Set(S))
	z.save('prancha.png')
}

// ------------------------------------------------------------------ degrau de cantaria
// Desnível baixo da P01 (24 px). Topo igual à cantaria_topo (fiada de 12 px com o friso
// dourado), mais uma fiada baixa de 10 px até o chão. Ponta oeste recebe o sol; a leste
// fica na sombra. Fiadas desencontradas para o meio repetir sem emenda.
function fiadas(z, x0, x1, comFace) {
	const r = rngLocal(2401 + x0 * 13 + x1)
	z.rect(K[0], x0, 0, x1 - x0, 24)
	for (const [y, h, topo] of [[0, 12, true], [14, 10, false]]) {
		let x = x0 + (topo ? 0 : -9)
		while (x < x1) {
			const w = 18 + r(16)
			if (Math.min(x + w, x1) - Math.max(x, x0) > 1) {
				blocoPedra(z, r, K, x, y, w, h, [K[3], K[2]][r(2)], topo ? K[5] : K[4], x0, x1, !topo)
				if (topo) z.rect(K[5], Math.max(x, x0), y + 1, Math.min(x + w, x1) - Math.max(x, x0) - 1, 1)   // friso dourado de 2 px
			}
			x += w + 2
		}
	}
	z.rect(S[1], x0, 23, x1 - x0, 1)                                       // contato com o chão
}
{
	const z = canvas(64, 24); seed = 2401
	// Meio: blocos dentro de 0..64 com a junta caindo sempre no x = 0 (emenda limpa).
	fiadas(z, 0, 64); z.rect(K[0], 0, 0, 1, 24)
	z.save('degrau_meio.png')
}
{
	const z = canvas(16, 24); seed = 2402
	fiadas(z, 2, 16)
	z.rect(K[0], 0, 0, 2, 24); z.rect(K[5], 2, 0, 1, 12); z.rect(K[4], 2, 14, 1, 9)   // quina ao sol
	z.save('degrau_esq.png')
}
{
	const z = canvas(16, 24); seed = 2403
	fiadas(z, 0, 13)
	z.rect(K[1], 11, 2, 2, 21); z.rect(K[0], 13, 0, 3, 24)                  // quina na sombra
	z.save('degrau_dir.png')
}

// ------------------------------------------------------------------ tablado de tábuas
// Borda do tablado vista de lado: tábua do piso (topo claro, onde se pisa), viga de borda
// com as cabeças das tábuas transversais e pregos. Repete em x a cada 32 px.
{
	const z = canvas(32, 10)
	z.rect(M[5], 0, 0, 32, 1); z.rect(M[4], 0, 1, 32, 2); z.rect(M[1], 0, 3, 32, 1)   // tábua do piso
	z.rect(M[2], 0, 4, 32, 5); z.rect(M[3], 0, 4, 32, 1); z.rect(M[0], 0, 9, 32, 1)   // viga de borda
	for (const x of [3, 19]) { z.rect(M[1], x, 4, 1, 5); z.px(M[6], x + 3, 6) }       // juntas e pregos
	for (const x of [11, 27]) z.px(M[1], x, 1)                                       // fendas no piso
	z.save('tabuas.png')
}
{
	const z = canvas(12, 72), AGUA = 30
	z.rect(M[0], 2, 0, 9, 72); z.rect(M[2], 3, 0, 7, 72); z.rect(M[4], 3, 0, 2, 72); z.rect(M[1], 8, 0, 2, 72)
	for (let y = 6; y < 72; y += 11) z.rect(M[1], 5, y, 2, 3)              // nós e veios
	z.rect(P[4], 2, 10, 9, 2); z.rect(P[2], 2, 12, 9, 1)                    // amarra de corda
	// Faixa molhada e limo perto da água; abaixo, sombra (coberta pela água da frente).
	z.rect(M[1], 3, AGUA - 8, 7, 6); z.rect(L[2], 3, AGUA - 2, 7, 2); z.px(L[3], 4, AGUA - 3); z.px(L[3], 8, AGUA - 4)
	z.rect(S[2], 3, AGUA, 7, 72 - AGUA)
	z.save('estaca.png')
}
{
	const z = canvas(32, 24)
	// Mão-francesa: da estaca (esquerda, embaixo) até a viga (direita, em cima).
	for (let k = 0; k <= 26; k++) { const x = 2 + k, y = 21 - Math.round(k * 0.75); z.px(M[0], x, y + 2); z.px(M[2], x, y + 1); z.px(M[4], x, y) }
	z.rect(M[1], 0, 19, 4, 4); z.rect(M[1], 26, 0, 6, 3)                    // cunhas nas pontas
	z.save('escora.png')
}

// ------------------------------------------------------------------ arco da saída leste
// Arco pleno românico (sem ogiva), aduelas alternadas e impostas salientes, aberto num
// muro de fiadas de 14 px alinhadas com a cantaria: por cima e dos lados o muro continua
// com cantaria.png. O vão escurece em faixas; ao fundo, a fachada de uma casa com uma
// janelinha acesa sugere a rua dos armazéns. Vão: 56 x 108 px (Niketas: 70).
{
	const W = 96, H = 128, z = canvas(W, H); seed = 2404
	const cx = 48, r = 28, yi = 48                                           // centro e linha das impostas
	// Muro em fiadas de 14 px.
	z.rect(K[0], 0, 0, W, H)
	for (let y = 0; y < H; y += 14) {
		let x = -rand(20)
		while (x < W) { const w = 14 + rand(14); z.rect([K[3], K[2], K[2]][rand(3)], x, y, w, 12); z.rect(K[4], x, y, w, 1); x += w + 2 }
	}
	// Vão: retângulo + meio círculo, escurecendo para dentro em faixas.
	const dentro = (x, y) => (y >= yi && Math.abs(x + 0.5 - cx) < r) || ((x + 0.5 - cx) ** 2 + (y + 0.5 - yi) ** 2 < r * r)
	for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) if (dentro(x, y)) {
		const d = Math.min(x - (cx - r), cx + r - 1 - x, Math.hypot(x + 0.5 - cx, y + 0.5 - yi) < r && y < yi ? r - Math.hypot(x + 0.5 - cx, y + 0.5 - yi) : 99)
		z.px(d < 3 ? S[3] : d < 7 ? S[2] : d < 12 ? S[1] : S[0], x, y)
	}
	// Ao fundo: fachada de casa (um tom acima do escuro), telhado, janelinha acesa e o chão da rua.
	z.rect(S[1], cx - 14, 62, 34, H - 68); for (let k = 0; k < 8; k++) z.rect(S[2], cx - 16 + k, 62 - k, 38 - 2 * k, 1)
	z.rect(S[0], cx + 4, 74, 6, 9); z.rect(M[5], cx + 5, 75, 4, 7); z.rect(M[6], cx + 5, 75, 2, 3)
	z.rect(S[0], cx - 8, 90, 8, H - 96)
	z.rect(S[2], cx - r + 3, H - 6, 2 * r - 6, 6); z.rect(S[3], cx - r + 6, H - 6, 2 * r - 12, 1)
	// Aduelas: anel de 10 px em volta do arco, cortado a cada 15 graus, alternando tons.
	for (let y = 0; y < yi + 1; y++) for (let x = 0; x < W; x++) {
		const dx = x + 0.5 - cx, dy = y + 0.5 - yi, d = Math.hypot(dx, dy)
		if (d < r || d >= r + 10) continue
		const ang = Math.atan2(-dy, dx) * 180 / Math.PI, seg = Math.floor((ang + 7.5) / 15)
		const junta = Math.abs(((ang + 7.5) % 15) - 0) < 15 / (d * 0.9)
		let c = seg === 6 ? K[4] : seg % 2 ? K[3] : K[4]
		if (d < r + 1) c = K[1]
		else if (d >= r + 9) c = K[0]
		else if (junta) c = K[0]
		else if (d < r + 2 && ang > 100) c = K[5]                               // sol de oeste no intradorso
		z.px(c, x, y)
	}
	// Chave do arco um pouco maior.
	z.rect(K[0], cx - 5, yi - r - 13, 11, 14); z.rect(K[4], cx - 4, yi - r - 12, 9, 12); z.rect(K[5], cx - 4, yi - r - 12, 9, 2)
	// Impostas salientes e pés-direitos.
	for (const x0 of [cx - r - 6, cx + r - 4]) { z.rect(K[0], x0, yi - 5, 10, 6); z.rect(K[4], x0, yi - 5, 10, 4); z.rect(K[5], x0, yi - 5, 10, 1) }
	for (let y = yi + 1; y < H; y++) z.px(K[4], cx - r - 1, y)                 // quina oeste do vão
	for (let y = yi + 1; y < H; y++) z.px(K[1], cx + r, y)                     // quina leste, na sombra
	z.save('arco_leste.png')
}

const F = RAMPAS.longe, JAN = RAMPAS.janela[0]

// ------------------------------------------------------------------ quina do muro do arco
// Borda oeste do muro onde fica o arco: blocos de quina alternando comprido e curto,
// contraluz do sol baixo. Repete em y a cada 56 px (4 fiadas, como cantaria.png).
{
	const z = canvas(12, 56)
	z.rect(K[0], 0, 0, 12, 56)
	for (let r = 0; r < 4; r++) {
		const y = r * 14, w = r % 2 ? 6 : 11
		z.rect([K[3], K[2]][r % 2], 1, y, w, 12); z.rect(K[4], 1, y, w, 1); z.rect(K[5], 1, y, 1, 12)
		if (w < 10) { z.rect(K[2], w + 3, y, 12 - w - 3, 12); z.rect(K[4], w + 3, y, 12 - w - 3, 1) }
	}
	z.save('muro_quina.png')
}

// ------------------------------------------------------------------ amarras
// Cabo de cânhamo com barriga (catenária aproximada), torção marcada a cada 3 px.
function amarra(nome, W, H, queda) {
	const z = canvas(W, H)
	for (let x = 0; x < W; x++) {
		const t = x / (W - 1), y = Math.round(1 + queda * t + (H - 4 - queda) * Math.sin(Math.PI * t))
		z.px(x % 3 === 0 ? P[3] : P[5], x, y); z.px(P[3], x, y + 1); z.px(P[1], x, y + 2)
	}
	z.save(nome)
}
amarra('amarra.png', 64, 16, 6)
amarra('amarra_longa.png', 112, 24, 8)

// ------------------------------------------------------------------ muralhas de Dirráquio
// Camada distante (L3, contraste médio-baixo): trecho de muralha com ameias e torres
// quadradas na costa, nos tons da cidade do ceu_mar (um degrau mais claros que as igrejas,
// que ficam atrás). A muralha ocupa de x = 372 até a borda e continua de x = 0 a 52 (a
// camada repete em x): o mar aberto, o sol e as colinas ficam livres no meio.
{
	const W = 640, H = 64, z = canvas(W, H), PE = 63; seed = 2407
	const trechos = [[372, W], [0, 52]]
	const ameias = (x0, x1, y, c) => { for (let x = x0; x < x1; x += 4) z.rect(c, x, y - 2, 2, 2) }
	const CT = PE - 12
	for (const [x0, x1] of trechos) {
		z.rect(F[5], x0, CT, x1 - x0, PE - CT + 1)
		for (let y = CT + 4; y < PE; y += 5) z.rect(F[4], x0, y, x1 - x0, 1)
		ameias(x0 + 1, x1, CT, F[5])
		z.rect(F[4], x0, PE - 1, x1 - x0, 2)
	}
	z.rect(F[6], 372, CT - 2, 2, PE - CT + 3)                               // ponta da muralha ao sol
	// Torres: [x, largura, altura acima do pé, janela acesa?]
	const torres = [[384, 14, 26, false], [446, 16, 32, true], [512, 12, 24, false], [566, 18, 36, true], [622, 14, 28, false], [24, 14, 26, false]]
	for (const [x, w, h, luz] of torres) {
		const top = PE - h
		z.rect(F[5], x, top, w, h + 1)
		for (let y = top + 5; y < PE; y += 6) z.rect(F[4], x, y, w, 1)
		z.rect(F[6], x, top, 1, h + 1); z.rect(F[4], x + w - 2, top, 2, h + 1)
		z.rect(F[6], x - 1, top - 1, w + 2, 1)
		ameias(x - 1, x + w + 1, top - 1, F[5])
		z.rect(F[3], x + Math.floor(w / 2), top + 7, 1, 3)                  // seteira
		if (luz) z.rect(JAN, x + 4, top + 9, 1, 2)
	}
	// Porta do mar na cortina.
	{ const x = 590, y = PE - 8; z.rect(F[3], x, y, 7, 8); z.rect(F[3], x + 1, y - 1, 5, 1); z.rect(F[3], x + 2, y - 2, 3, 1) }
	z.save('muralhas.png')
}
