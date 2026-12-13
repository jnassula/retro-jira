# A cúpula do lugar 6, na borda norte da colónia (a obra nova), e os marcos do segundo semestre:
#   junho: o chão da cúpula e o letreiro com o nome do grupo; depois a estrutura (meridianos e paralelos) a subir;
#     os painéis hexagonais (um por entrega) estão em modulos.py;
#   julho: ao cair da noite, a cúpula acende-se por dentro;
#   agosto: bancas lá dentro e painéis luminosos a flutuar à volta;
#   setembro: os sete gomos acendem-se um a um; os dados de todos os lugares a chegar à cúpula;
#   novembro: os gomos ganham as cores dos grupos;
#   dezembro: o placar do ano (uma barra por mês, com as entregas de cada um) e a árvore de Natal, com a
#     tripulação à volta.

import math
import random

import bpy
from mathutils import Vector

from comum import gente, mover
from comum.geo import Malha, mat, mat_luz, vazio
from rc import util

from . import base
from . import layout as L
from .efeitos import crescer, emissao, letreiro, oscilar, surgir, texto

CORES_ARCO_IRIS = [(0.95, 0.35, 0.35), (0.98, 0.7, 0.2), (0.95, 0.9, 0.3), (0.3, 0.85, 0.45), (0.25, 0.75, 0.95), (0.45, 0.45, 0.98), (0.85, 0.45, 0.9)]


def ponto_cupula(az, el, r=None):
    r = r or L.CUPULA_R
    return L.CUPULA + Vector((r * math.cos(el) * math.cos(az), r * math.cos(el) * math.sin(az), r * math.sin(el)))


def cupula(ctx):
    F = ctx.F
    col = ctx.col("lugar6")
    m = base.mats()
    verde = ctx.cores["lugar6"]
    c = L.CUPULA
    # chão da cúpula
    g = Malha()
    g.cilindro((0, 0, 0), L.CUPULA_R + 1.2, 0.5, m["cinza"], seg=72)
    g.cilindro((0, 0, 0.5), L.CUPULA_R + 0.4, 0.25, mat("cupula_chao", (0.55, 0.55, 0.56), rug=0.6), seg=72)
    for k in range(36):
        a = 2 * math.pi * k / 36
        g.caixa(((L.CUPULA_R + 1.0) * math.cos(a), (L.CUPULA_R + 1.0) * math.sin(a), 0.55), (0.6, 0.6, 0.12), mat_luz("cupula_balizas", verde, 6.0), rot=a)
    chao = g.objeto("cupula_chao", col, loc=tuple(c))
    crescer(chao, F("m06", 1.0), F("m06", 3.0))
    # letreiro com o nome do grupo, à frente da cúpula (sem grupo, não há letreiro)
    nome = letreiro(ctx, "lugar6")
    if nome:
        lm = mat_luz("letreiro_cupula", verde, 0.0)
        lp = L.LETREIRO_CUPULA
        t = texto("letreiro_cupula", nome, col, (lp.x, lp.y, 1.2), 3.2, lm, largura=16.0)
        g = Malha()
        for sx in (-5.5, 5.5):
            g.cilindro((lp.x + sx, lp.y + 0.3, 0.0), 0.15, 1.3, m["cinza"], seg=6)
        g.bloco(lp.x - 7.0, lp.x + 7.0, lp.y + 0.2, lp.y + 0.5, 1.0, 1.3, m["cinza"])
        po = g.objeto("letreiro_cupula_postes", col)
        f = F("m06", 3.8)
        emissao(lm, [0, f, f + 8, f + 24], [0.0, 0.0, 14.0, 6.0])
        mover.visivel(t, F("m06", 2.0))
        mover.visivel(po, F("m06", 2.0))
    # estrutura: paralelos entre os anéis de painéis e meridianos (os sete principais são os gomos)
    aco = mat("cupula_aco", (0.8, 0.82, 0.83), rug=0.35, metal=0.6)
    g = Malha()
    aneis = ctx.aneis_cupula
    meio = (aneis[1][0] - aneis[0][0]) / 2
    limites = [0.0] + [a + meio for a, _ in aneis[:-1]]
    for el_g in limites:
        el = math.radians(el_g)
        n = 64
        for k in range(n):
            p0 = ponto_cupula(2 * math.pi * k / n, el) - c
            p1 = ponto_cupula(2 * math.pi * (k + 1) / n, el) - c
            g.tubo(p0, p1, 0.2, aco, seg=5)
    for k in range(21):
        if k % 3 == 0:
            continue
        az = 2 * math.pi * k / 21
        for j in range(16):
            p0 = ponto_cupula(az, math.radians(90 * j / 16)) - c
            p1 = ponto_cupula(az, math.radians(90 * (j + 1) / 16)) - c
            g.tubo(p0, p1, 0.14, aco, seg=5)
    est = g.objeto("cupula_estrutura", col, loc=tuple(c))
    crescer(est, F("m06", 8.6), F("m06", 13.6))
    # os sete gomos (meridianos principais), cada um com o seu material para acender
    gomos = []
    for k in range(7):
        az = 2 * math.pi * (3 * k) / 21
        gm = mat_luz(f"gomo_{k}", verde, 0.0)
        g = Malha()
        for j in range(16):
            p0 = ponto_cupula(az, math.radians(90 * j / 16), L.CUPULA_R + 0.1) - c
            p1 = ponto_cupula(az, math.radians(90 * (j + 1) / 16), L.CUPULA_R + 0.1) - c
            g.tubo(p0, p1, 0.34, gm, seg=6)
        o = g.objeto(f"gomo_{k}", col, loc=tuple(c))
        crescer(o, F("m06", 8.6), F("m06", 13.6))
        gomos.append((o, gm))
    # setembro: acendem-se um a um; novembro: cada um na cor de um grupo
    cores = [ctx.cor(l)[:3] for l in sorted(ctx.lugares) if ctx.tem_grupo(l)]
    if len(set(cores)) < 3:
        cores = CORES_ARCO_IRIS
    s0 = F("m09", 2.0)
    n0, n1 = F("m11", 1.0), F("m11", 6.0)
    cor_v = util.hex_rgb(verde)
    for k, (o, gm) in enumerate(gomos):
        a = s0 + k * 12
        emissao(gm, [0, a - 1, a, a + 10, F("m11", 0.0)], [0.4, 0.4, 40.0, 10.0, 10.0])
        ck = cores[k % len(cores)]
        t = n0 + (n1 - n0) * k / 7
        for i in range(3):
            util.animar(gm.node_tree, 'nodes["Principled BSDF"].inputs["Emission Color"].default_value', [0, t, t + 10], [cor_v[i], cor_v[i], ck[i]], index=i, interp="BEZIER")
    # luz de dentro: a cúpula acende-se quando cai a noite de julho
    lz = base.luz("cupula_luz", "POINT", tuple(c + Vector((0, 0, 14.0))), 0.0, (0.7, 1.0, 0.8), col, raio=8.0).data
    util.animar(lz, "energy", [0, F("m07", 12.0), F("m07", 16.0)], [0.0, 0.0, 60000.0], interp="BEZIER")


def bancas(ctx):
    """Agosto: bancas cheias de caixas dentro da cúpula e painéis luminosos a flutuar à volta."""
    F = ctx.F
    col = ctx.col("lugar6")
    c = L.CUPULA
    cores = [(0.95, 0.35, 0.4), (0.3, 0.6, 0.95), (0.98, 0.8, 0.3), (0.4, 0.85, 0.55), (0.85, 0.5, 0.95), (0.98, 0.98, 0.98)]
    branco = base.mats()["branco"]
    k = 0
    for yy in (-18.0, -10.0, -2.0):
        for xx in (-16.0, -8.0, 0.0, 8.0, 16.0):
            g = Malha()
            g.bloco(-2.6, 2.6, -1.0, 1.0, 0.0, 1.0, branco)
            for p in range(5):
                cor = cores[(k + p) % len(cores)]
                g.caixa((-2.0 + p * 1.0, 0.0, 1.35), (0.7, 0.7, 0.7), mat(f"produto_{(k + p) % len(cores)}", cor, rug=0.4))
            g.bloco(-2.6, 2.6, 0.9, 1.0, 1.0, 3.0, mat_luz("banca_fundo", (0.85, 1.0, 0.9), 2.0))
            o = g.objeto(f"banca_{k:02d}", col, loc=(c.x + xx, c.y + yy, 0.75))
            surgir(o, F("m08", 1.2) + k * 4, dur=10)
            k += 1
    # painéis luminosos a flutuar à frente da cúpula
    for i, (dx, z) in enumerate(((-26.0, 12.0), (-14.0, 18.0), (14.0, 18.0), (26.0, 12.0))):
        m = mat_luz(f"painel_flutua_{i}", cores[i], 0.0)
        g = Malha()
        g.bloco(-3.4, 3.4, -0.1, 0.1, -2.0, 2.0, mat("painel_flutua_fundo", (0.04, 0.05, 0.05), rug=0.3))
        g.bloco(-3.0, 3.0, -0.16, -0.1, 0.9, 1.6, m)
        g.bloco(-3.0, 0.6, -0.16, -0.1, -0.3, 0.4, m)
        g.bloco(-3.0, -0.6, -0.16, -0.1, -1.5, -0.8, m)
        g.esfera((1.9, -0.2, -0.9), 0.9, m, seg=12, esc=(1.0, 0.1, 1.0))
        pos = ponto_cupula(-math.pi / 2 + dx / 34.0, 0.0, L.CUPULA_R + 9.0)
        o = g.objeto(f"painel_flutua_{i}", col, loc=(pos.x, pos.y, z))
        o.rotation_euler = (0, 0, dx / 34.0)
        f0 = F("m08", 8.6) + i * 6
        emissao(m, [0, f0, f0 + 8], [0.0, 0.0, 6.0])
        surgir(o, f0, dur=10)
        oscilar(o, "location", 2, z, 0.4, 90, fase=i * 0.25)


def dados(ctx):
    """Setembro: pulsos de luz de cada lugar com grupo até à cúpula, na cor do grupo."""
    F = ctx.F
    col = ctx.col("lugar6")
    alvo = ponto_cupula(-math.pi / 2, math.radians(30))
    for lugar, (anc, _) in L.ZONAS.items():
        if not ctx.tem_grupo(lugar):
            continue
        a = Vector((anc.x, anc.y, 6.0))
        meio = (a + alvo) / 2 + Vector((0, 0, 30.0))
        pts = [tuple(a.lerp(meio, u).lerp(meio.lerp(alvo, u), u)) for u in [i / 20 for i in range(21)]]
        cur = mover.curva(f"dados_{lugar}", pts, col, fechada=False)
        cor = ctx.cores[lugar]
        for i in range(6):
            g = Malha()
            g.esfera((0, 0, 0), 0.55, mat_luz(f"dado_{lugar}", cor, 30.0), seg=8)
            o = g.objeto(f"dado_{lugar}_{i}", col)
            mover.circuito(o, cur, 3 * ctx.fps, fase=i / 6)
            mover.visivel(o, F("m09", 7.2), F("m10", 0.0))


def placar(ctx):
    """Dezembro: o placar do ano — o ano por cima e uma barra por mês, da altura das entregas desse mês."""
    F = ctx.F
    col = ctx.col("lugar6")
    p = L.PLACAR
    raiz = vazio("placar", col, loc=tuple(p))
    g = Malha()
    for sx in (-6.0, 6.0):
        g.cilindro((sx, 0.3, 0), 0.22, 3.0, base.mats()["cinza"], seg=8)
    g.bloco(-7.5, 7.5, 0.0, 0.5, 3.0, 10.0, mat("placar_fundo", (0.02, 0.03, 0.04), rug=0.3))
    g.bloco(-7.6, 7.6, -0.05, 0.55, 9.9, 10.2, base.mats()["laranja"])
    g.objeto("placar_m", col, raiz)
    texto("placar_titulo", str(ctx.ano), col, (0, -0.1, 8.55), 0.9, mat_luz("placar_titulo", (0.95, 1.0, 0.97), 3.0), pai=raiz).location = (0, -0.1, 8.55)
    por_mes = (list(ctx.cena.get("porMes") or []) + [0] * 12)[:12]
    maximo = max(por_mes) or 1
    ouro = mat_luz("placar_barras", (1.0, 0.62, 0.22), 2.5)
    ultimo = mat_luz("placar_barra_mes", ctx.cores["lugar6"], 4.0)
    for k, n in enumerate(por_mes):
        hb = 0.15 + 4.6 * n / maximo
        g = Malha()
        g.bloco(-0.4, 0.4, -0.06, 0.0, 0.0, hb, ultimo if k == 11 else ouro)
        o = g.objeto(f"placar_barra_{k:02d}", col, raiz, loc=(-6.6 + k * 1.2, -0.02, 3.5))
        f = F("m12", 1.0) + k * 4
        crescer(o, f, f + 14)
    surgir(raiz, F("m12", 0.2), dur=12)


def natal(ctx):
    """Dezembro: árvore de Natal à frente da cúpula, com fios de luzes e a tripulação à volta, aos saltinhos."""
    F = ctx.F
    col = ctx.col("natal")
    c = L.ARVORE_NATAL
    verde = mat("arvore_natal", (0.08, 0.35, 0.15), rug=0.8)
    g = Malha()
    g.cilindro((0, 0, 0), 0.5, 1.6, mat("tronco_natal", (0.3, 0.18, 0.1)), seg=8)
    for k in range(5):
        g.cilindro((0, 0, 1.4 + k * 2.0), 4.2 - k * 0.75, 2.8, verde, seg=16, raio_topo=0.3)
    o = g.objeto("arvore_natal", col, loc=tuple(c))
    surgir(o, F("m12", 0.0) - 30, dur=14)
    r = random.Random(3)
    cores = [(1.0, 0.3, 0.2), (1.0, 0.8, 0.3), (0.4, 0.7, 1.0), (0.4, 1.0, 0.5)]
    for k, cor in enumerate(cores):
        g = Malha()
        mm = mat_luz(f"natal_luz_{k}", cor, 25.0)
        for i in range(26):
            z = r.uniform(1.6, 10.8)
            rr = (4.2 - (z - 1.4) / 2.0 * 0.75) * 0.92 * (1 - ((z - 1.4) % 2.0) / 2.0 * 0.85) + 0.3
            a = r.uniform(0, 2 * math.pi)
            g.esfera((rr * math.cos(a), rr * math.sin(a), z), 0.16, mm, seg=6)
        lo = g.objeto(f"natal_luzes_{k}", col, loc=tuple(c))
        surgir(lo, F("m12", 0.0) - 20, dur=10)
        fc = util.animar(mm.node_tree, 'nodes["Principled BSDF"].inputs["Emission Strength"].default_value', [k * 7, k * 7 + 14, k * 7 + 28], [25.0, 4.0, 25.0], interp="BEZIER")
        fc.modifiers.new("CYCLES")
    g = Malha()
    g.esfera((0, 0, 0), 0.6, mat_luz("estrela_natal", (1.0, 0.85, 0.4), 40.0), seg=10)
    e = g.objeto("arvore_estrela", col, loc=(c.x, c.y, 12.6))
    surgir(e, F("m12", 0.0) - 10, dur=10)
    luz_natal = base.luz("natal_luz", "POINT", (c.x, c.y - 4.0, 6.0), 4000.0, (1.0, 0.7, 0.4), col, raio=3.0)
    mover.visivel(luz_natal, F("m12", 0.0) - 20)
    # a tripulação à volta da árvore, virada para ela, a dar saltinhos (pouca gravidade)
    from .vida import FAIXAS, astronautas, mochila

    mes = astronautas(6, semente=7)
    for i in range(6):
        a = math.radians(-150 + i * 34)
        x, y = c.x + 6.2 * math.cos(a), c.y + 6.2 * math.sin(a)
        yaw = math.atan2(-(c.x - x), c.y - y)
        o = gente.pessoa(f"natal_tripulacao_{i}", mes[i], col, (x, y, L.Z0), yaw=yaw)
        mochila(f"natal_tripulacao_{i}_mochila", col, o, FAIXAS[i % len(FAIXAS)])
        oscilar(o, "delta_location", 2, 0.22, 0.22, 44 + 6 * i, fase=i * 0.37)
        mover.visivel(o, F("m12", 0.0))


def construir(ctx):
    cupula(ctx)
    bancas(ctx)
    dados(ctx)
    placar(ctx)
    natal(ctx)
