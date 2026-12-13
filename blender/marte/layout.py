# Planta da colónia em Marte (metros; x para leste, y para norte; a câmara olha quase sempre para norte, com a
# borda da cratera e a Terra ao fundo). O fundo da cratera está à cota 0.
#
# Ao centro, a nave da equipa (aterra na abertura e fica como base); a sul, o módulo dos quartos. Os seis lugares:
#   lugar 1: o armazém e a pista das naves de carga, a oeste;
#   lugar 2: as estufas dos robôs e a oficina, a leste;
#   lugar 3: o reator, a leste da nave;
#   lugar 4: o observatório, a noroeste;
#   lugar 5: a torre de comunicações, a sudeste;
#   lugar 6: a cúpula, na borda norte da cratera (a obra nova, que começa em junho).
# Os módulos das entregas dos lugares 1 a 5 crescem à volta do seu edifício (ZONAS); os do lugar 6 são os
# painéis da cúpula.

import math

from mathutils import Vector

Z0 = 0.0
CRATERA_R = 175.0  # raio do fundo plano
BORDA_R = 230.0  # crista da borda
BORDA_H = 34.0
PLANO_R = 143.0  # até onde há chão plano para módulos

NAVE = Vector((0.0, -30.0, Z0))  # a nave da equipa (aterra na abertura), rampa virada a sul
QUARTOS = Vector((-26.0, -62.0, Z0))  # módulo comprido (30 × 6 m), de leste para oeste, janelas viradas a sul
QUARTOS_L = 30.0
JANELAS = 8
TORRE = Vector((80.0, -46.0, Z0))  # torre de comunicações (lugar 5)
TORRE_H = 36.0
ANTENA = Vector((72.5, -52.0, Z0))  # a antena grande na base da torre (abril)
ARMAZEM = Vector((-72.0, 8.0, Z0))  # 30 × 18 m, porta virada a sul (lugar 1)
ARMAZEM_L, ARMAZEM_P, ARMAZEM_H = 30.0, 18.0, 9.0
PISTA = Vector((-108.0, -32.0, Z0))  # pista das naves de carga
SILOS = Vector((-46.0, 18.0, Z0))  # o anel de sete silos do armazém (outubro)
OBSERVATORIO = Vector((-48.0, 68.0, Z0))  # lugar 4
ESTUFA = Vector((42.0, 28.0, Z0))  # estufa (lugar 2): meio cilindro de vidro, 26 × 12 m, ao longo de x
ESTUFA2 = Vector((42.0, 50.0, Z0))  # a segunda, em março
ESTUFA_L, ESTUFA_R = 26.0, 6.0
OFICINA = Vector((42.0, 8.0, Z0))  # oficina dos robôs, em maio
REATOR = Vector((48.0, -16.0, Z0))  # lugar 3
CUPULA = Vector((22.0, 122.0, Z0))  # lugar 6
CUPULA_R = 34.0
LETREIRO_CUPULA = Vector((39.0, 85.0, Z0))  # letreiro do lugar 6, à frente da cúpula
PARAGEM = Vector((16.0, 82.0, Z0))  # onde os rovers da obra dão a volta, à frente da cúpula
PLACAR = Vector((-8.0, 44.0, Z0))  # o placar do ano (dezembro)
ARVORE_NATAL = Vector((-4.0, 80.0, Z0))
PAINEIS = (-38.0, -6.0, 8.0, 28.0)  # campo de painéis solares (x0, x1, y0, y1)

# lotes onde os módulos de cada lugar vão aparecendo: (âncora, retângulos x0, x1, y0, y1). Cada zona cresce à
# volta do seu edifício, do mais perto para o mais longe.
ZONAS = {
    "lugar1": (ARMAZEM, [(-132.0, -50.0, -18.0, 42.0)]),
    "lugar2": (Vector((44.0, 39.0, 0)), [(58.0, 104.0, 0.0, 74.0), (24.0, 58.0, 59.0, 74.0)]),
    "lugar4": (OBSERVATORIO, [(-74.0, -24.0, 50.0, 92.0)]),
    "lugar3": (REATOR, [(28.0, 72.0, -40.0, -3.0)]),
    "lugar5": (TORRE, [(68.0, 104.0, -66.0, -28.0)]),
}

# edifícios (centro x, y, meio-lado x, meio-lado y) e círculos (x, y, raio) onde não se põe nada
OCUPADO_RET = [
    (ARMAZEM.x, ARMAZEM.y, ARMAZEM_L / 2 + 3, ARMAZEM_P / 2 + 3),
    (ARMAZEM.x, ARMAZEM.y - ARMAZEM_P / 2 - 3.0, 14.0, 3.5),  # caixas dos lotes, à porta do armazém
    (ESTUFA.x, ESTUFA.y, ESTUFA_L / 2 + 3, ESTUFA_R + 3),
    (ESTUFA2.x, ESTUFA2.y, ESTUFA_L / 2 + 3, ESTUFA_R + 3),
    (OFICINA.x, OFICINA.y, 12.0, 8.0),
    (52.0, -2.5, 8.0, 3.5),  # onde param os robôs da oficina
    (QUARTOS.x, QUARTOS.y, QUARTOS_L / 2 + 3, 6.0),
    (PLACAR.x, PLACAR.y, 9.0, 5.0),
]
OCUPADO_CIRC = [
    (NAVE.x, NAVE.y, 14.0), (OBSERVATORIO.x, OBSERVATORIO.y, 12.0), (REATOR.x, REATOR.y, 13.0), (TORRE.x, TORRE.y, 11.0),
    (CUPULA.x, CUPULA.y, CUPULA_R + 8), (PISTA.x, PISTA.y, 16.0), (ANTENA.x, ANTENA.y, 9.0), (SILOS.x, SILOS.y, 8.5),
    (LETREIRO_CUPULA.x, LETREIRO_CUPULA.y, 9.0), (PARAGEM.x, PARAGEM.y, 8.0), (ARVORE_NATAL.x, ARVORE_NATAL.y, 7.0),
    (REATOR.x + 15.0, REATOR.y, 4.0),  # onde a grua pousa o núcleo velho (outubro)
    (0.0, -47.0, 16.0),  # onde a tripulação se espalha na abertura
]

# trilhos batidos pelos rovers (polilinhas); o último é o da obra, da nave até à frente da cúpula
TRILHO_OBRA = [(0.0, -16.0), (8.0, 10.0), (14.0, 40.0), (15.0, 62.0), (16.0, 80.0)]
TRILHOS = [
    [NAVE.xy, ARMAZEM.xy], [NAVE.xy, ESTUFA.xy], [NAVE.xy, REATOR.xy], [NAVE.xy, QUARTOS.xy], [NAVE.xy, TORRE.xy],
    [ARMAZEM.xy, PISTA.xy], [ARMAZEM.xy, OBSERVATORIO.xy], [ESTUFA.xy, OFICINA.xy], [TORRE.xy, ANTENA.xy],
    [OBSERVATORIO.xy, CUPULA.xy], TRILHO_OBRA,
]
TRILHO_LARG = 2.6  # meia largura

# circuitos dos astronautas e dos rovers (os rovers usam-nos 6 % maiores); curvas suaves (NURBS de ordem 3)
ROTAS = [
    [(0, -14), (-14, -44), (-40, -52), (-54, -40), (-62, -14), (-40, -4), (-12, -12)],
    [(6, -14), (24, 12), (50, 14), (64, 0), (60, -30), (30, -32), (12, -20)],
    [(-56, -12), (-72, -16), (-90, -10), (-70, 40), (-48, 50), (-26, 40), (-34, 0)],
    [(10, 14), (20, 40), (16, 56), (2, 62), (-4, 32), (-2, 8)],
    [(60, 18), (66, 40), (66, 62), (40, 64), (22, 40), (26, 18)],
    [(-4, -40), (26, -56), (60, -54), (64, -36), (34, -40), (8, -38)],
]
ESCALA_ROVERS = 1.06
# o circuito dos rovers da obra (a partir de junho): sobe pelo lado oeste do trilho e desce pelo lado leste
ROTA_OBRA = [(-3, -16), (5, 10), (11, 40), (12, 62), (12, 79), (16, 84), (20, 79), (19, 62), (18, 40), (12, 10), (4, -16), (0, -21)]


def bspline(pts, n=10):
    """Pontos da curva suave fechada (B-spline quadrática uniforme, como a NURBS de ordem 3 do Blender)."""
    out = []
    m = len(pts)
    for i in range(m):
        p0, p1, p2 = (Vector(pts[(i + k) % m]) for k in range(3))
        for j in range(n):
            t = j / n
            out.append(0.5 * (1 - t) ** 2 * p0 + (-t * t + t + 0.5) * p1 + 0.5 * t * t * p2)
    out.append(out[0])
    return out


def _dist_seg(px, py, a, b):
    ax, ay = a
    bx, by = b
    dx, dy = bx - ax, by - ay
    L2 = dx * dx + dy * dy
    u = 0.0 if L2 < 1e-9 else max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / L2))
    return math.hypot(px - (ax + u * dx), py - (ay + u * dy))


class Caminhos:
    """Segmentos de trilhos e circuitos, para saber se um ponto fica no caminho de alguém."""

    def __init__(self):
        segs = []
        for t in TRILHOS:
            segs += [(tuple(a), tuple(b), TRILHO_LARG) for a, b in zip(t, t[1:])]
        curvas = [bspline(r) for r in ROTAS] + [[p * ESCALA_ROVERS for p in bspline(r)] for r in ROTAS] + [bspline(ROTA_OBRA)]
        for c in curvas:
            segs += [(tuple(a.xy), tuple(b.xy), 1.4) for a, b in zip(c, c[1:])]
        self.segs = segs

    def perto(self, x, y, folga):
        for a, b, larg in self.segs:
            m = larg + folga
            if min(a[0], b[0]) - m < x < max(a[0], b[0]) + m and min(a[1], b[1]) - m < y < max(a[1], b[1]) + m:
                if _dist_seg(x, y, a, b) < m:
                    return True
        return False


def livre(x, y, folga=0.0):
    for cx, cy, hx, hy in OCUPADO_RET:
        if abs(x - cx) < hx + folga and abs(y - cy) < hy + folga:
            return False
    for cx, cy, r in OCUPADO_CIRC:
        if math.hypot(x - cx, y - cy) < r + folga:
            return False
    x0, x1, y0, y1 = PAINEIS
    if x0 - 2 < x < x1 + 2 and y0 - 2 < y < y1 + 2:
        return False
    return True


def na_zona(x, y):
    """Lugar cujo lote contém o ponto (o primeiro, se dois lotes se tocam), ou None."""
    for lugar, (_, rets) in ZONAS.items():
        for x0, x1, y0, y1 in rets:
            if x0 < x < x1 and y0 < y < y1:
                return lugar
    return None


def distribuir(contagens, evitar=(), passo=4.8):
    """Onde pousa cada módulo: {lugar: [Vector, ...]} com contagens[lugar] lugares, por ordem de chegada.
    Uma grelha desencontrada cobre o fundo da cratera, fora dos edifícios, dos trilhos, dos circuitos e dos pontos
    `evitar` (onde a câmara está baixa). Cada lugar enche primeiro o seu lote, do mais perto da âncora para o mais
    longe; se não chegar, continua pelo chão livre mais perto da sua âncora (os lugares revezam-se, para nenhum
    ficar com tudo); se nem assim chegar, empilha módulos por cima dos primeiros. Nunca há dois no mesmo sítio."""
    cam = Caminhos()
    proprios = {l: [] for l in ZONAS}
    livres = []
    j = 0
    y = -PLANO_R + passo / 2
    while y < PLANO_R:
        x = -PLANO_R + passo / 2 + (passo / 2 if j % 2 else 0.0)
        while x < PLANO_R:
            if math.hypot(x, y) < PLANO_R and livre(x, y, 1.6) and not cam.perto(x, y, 1.9) and all(math.hypot(x - ex, y - ey) > r for ex, ey, r in evitar):
                p = Vector((x, y, Z0))
                z = na_zona(x, y)
                (proprios[z] if z else livres).append(p)
            x += passo
        y += passo * 0.87
        j += 1

    def jitter(p, anc):
        return (p - anc).length + 1.5 * math.sin(p.x * 1.7 + p.y * 2.3)

    out = {}
    falta = {}
    for lugar, n in contagens.items():
        if lugar not in ZONAS or n <= 0:
            out[lugar] = []
            continue
        anc = ZONAS[lugar][0]
        pts = sorted(proprios[lugar], key=lambda p: jitter(p, anc))
        out[lugar] = pts[:n]
        if n > len(pts):
            falta[lugar] = n - len(pts)
    if falta:
        ordem = {l: sorted(range(len(livres)), key=lambda i: (livres[i] - ZONAS[l][0]).length) for l in falta}
        pos = {l: 0 for l in falta}
        usado = set()
        while any(falta.values()):
            deu = False
            for l in falta:
                if not falta[l]:
                    continue
                o = ordem[l]
                while pos[l] < len(o) and o[pos[l]] in usado:
                    pos[l] += 1
                if pos[l] < len(o):
                    i = o[pos[l]]
                    usado.add(i)
                    out[l].append(livres[i])
                    falta[l] -= 1
                    deu = True
            if not deu:
                break
        # sem chão que chegue (muitas centenas de entregas num lugar): um andar por cima dos primeiros
        for l, n in falta.items():
            base = list(out[l])
            for k in range(n):
                p = base[k % len(base)] if base else ZONAS[l][0] + Vector((0, 6.0, 0))
                out[l].append(p + Vector((0, 0, 2.8 * (1 + k // max(1, len(base))))))
    return out


class Grade:
    """Pontos guardados numa grelha, para saber depressa se há algum perto."""

    def __init__(self, pontos, lado=8.0):
        self.lado = lado
        self.c = {}
        for p in pontos:
            self.c.setdefault((int(p[0] // lado), int(p[1] // lado)), []).append((p[0], p[1]))

    def perto(self, x, y, d):
        i, j = int(x // self.lado), int(y // self.lado)
        for di in (-1, 0, 1):
            for dj in (-1, 0, 1):
                for px, py in self.c.get((i + di, j + dj), ()):
                    if math.hypot(x - px, y - py) < d:
                        return True
        return False


# painéis da cúpula: por omissão 8 anéis e 161 painéis (raio do hexágono PAINEL_R); com mais entregas no lugar 6,
# mais anéis e painéis mais pequenos, para continuar a haver um painel por entrega
PAINEL_R = 3.55


def aneis_cupula(n):
    """[(elevação em graus, quantos painéis nesse anel)] e o raio de cada painel, para n entregas."""
    k = 1.0
    while True:
        na = max(8, round(8 * k))
        passo = 80.22 / (na - 1)  # do anel a 4° ao anel a 84,2°
        aneis = [(4.0 + j * passo, max(3, round(31.4 * k * math.cos(math.radians(4.0 + j * passo))))) for j in range(na)]
        raio = min(PAINEL_R / k, 0.92 * CUPULA_R * math.radians(passo) / math.sqrt(3))
        if sum(m for _, m in aneis) >= n:
            return aneis, raio
        k *= 1.05


def paineis_cupula(n, aneis):
    """Painéis hexagonais da cúpula (uma entrega cada): (posição, normal, anel), de baixo para cima e, em cada anel,
    da frente (sul, virada para a colónia) para trás."""
    out = []
    for k, (el_g, m) in enumerate(aneis):
        el = math.radians(el_g)
        for i in range(m):
            az = 2 * math.pi * (i + 0.5 * (k % 2)) / m
            nrm = Vector((math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)))
            out.append((CUPULA + nrm * CUPULA_R, nrm, k))

    def ordem(pnk):
        p, nrm, k = pnk
        az = math.atan2(nrm.y, nrm.x)
        frente = abs(((az + math.pi / 2) + math.pi) % (2 * math.pi) - math.pi)
        return k * 10 + frente

    out.sort(key=ordem)
    return out[:n]
