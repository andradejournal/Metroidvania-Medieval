// Pedra construída por planos, compartilhada pelos geradores V3 (P01, P03, P04).
// Cada bloco tem face, aresta de luz em cima, sombra embaixo, manchas em grupos de 2–5 px e, às
// vezes, lasca, rachadura fina ou fio de umidade. Usa gerador de números PRÓPRIO (semente por
// chamada), então não mexe no `rand` das outras peças. Recebe a rampa `K` (cantaria V3) do chamador.
// O mesmo desenho está em cais_jogavel.js (cantaria do cais), que tem fiadas de alturas variadas.
function rngLocal(s) {
	let t = (s >>> 0) % 2147483646 + 1
	return n => Math.floor((t = t * 16807 % 2147483647) / 2147483647 * n)
}

// Um bloco em (x,y) w x h, recortado em [cx0, cx1). `luz` é a cor da aresta de cima.
function blocoPedra(z, r, K, x, y, w, h, tom, luz, cx0, cx1, raro = true) {
	const px = (c, X, Y) => { if (X >= cx0 && X < cx1) z.px(c, X, Y) }
	const rc = (c, X, Y, W, H) => { for (let j = Y; j < Y + H; j++) for (let i = X; i < X + W; i++) px(c, i, j) }
	rc(tom, x, y, w, h)
	if (w > 8 && h > 6) {
		for (let i = 0, n = 2 + r(4); i < n; i++) {
			const mw = 2 + r(4), mh = 1 + r(2)
			rc([K[3], K[1]][r(2)], x + 2 + r(Math.max(1, w - mw - 3)), y + 2 + r(Math.max(1, h - mh - 4)), mw, mh)
		}
	}
	if (h > 4) rc(K[1], x, y + h - 2, w, 2)                         // sombra embaixo
	rc(K[1], x + w - 1, y + 1, 1, h - 1)                              // sombra à direita
	rc(luz, x, y, w - 1, 1)                                           // luz em cima
	if (h > 4) rc(K[3], x, y + 1, 1, h - 3)                           // luz à esquerda
	if (raro && w > 14 && h > 8) {
		if (r(4) === 0) {                                             // lasca no canto
			const lx = r(2) ? x + w - 3 : x, ly = r(2) ? y : y + h - 2
			rc(K[0], lx, ly, 3, 1); rc(K[0], lx + (lx === x ? 0 : 1), ly + (ly === y ? 1 : -1), 2, 1)
		}
		if (w > 20 && r(14) === 0) {                                   // rachadura fina
			const cx = x + 6 + r(w - 14)
			for (let k = 0; k < 6; k++) px(K[0], cx + (k >> 1), y + 3 + k)
		}
		if (r(12) === 0) {                                            // umidade
			const ux = x + 3 + r(Math.max(1, w - 6)), len = 4 + r(5)
			for (let k = 0; k < len; k++) px(k > len - 3 ? 0x464036 : 0x323032, ux, y + 1 + k)
		}
	}
}

// Substitui as `fiadas`/`muro` antigas: fiadas de 14 px (12 de pedra + junta de 2) em
// [x0, x1) x [y0, y1), com a mesma assinatura de tons. Mantém o passo de 14 para alinhar
// com as outras peças da família.
function fiadasPedra(z, K, x0, x1, y0, y1, tons = [K[3], K[2], K[2]], luz = K[4], larg = [14, 30]) {
	const r = rngLocal(x0 * 7919 + y0 * 104729 + (x1 - x0) * 31 + (y1 - y0) * 17 + tons.length)
	z.rect(K[0], x0, y0, x1 - x0, y1 - y0)
	for (let y = y0; y < y1; y += 14) {
		const h = Math.min(12, y1 - y)
		let x = x0 - r(20)
		while (x < x1) {
			const bw = larg[0] + r(larg[1] - larg[0] + 1), a = Math.max(x, x0), b = Math.min(x + bw, x1)
			if (b > a) blocoPedra(z, r, K, x, y, bw, h, tons[r(tons.length)], luz, x0, x1)
			x += bw + 2
		}
	}
}
module.exports = { rngLocal, blocoPedra, fiadasPedra }
