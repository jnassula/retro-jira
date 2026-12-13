# Navios e barcos: porta-contentores que chegam e partem ao longo do ano, a barcaça que traz a grua nova
# (outubro), rebocadores, traineiras, veleiros na marina e ao largo, e a regata de julho em frente ao porto.
# Todos balançam um pouco na água.

import math
import random

import bpy
from mathutils import Vector

from comum import mover
from comum.geo import Malha, mat, mat_luz, vazio
from rc import util

from . import layout as L

LONGE = (-3000.0, -3000.0)

CARGA = [(0.45, 0.16, 0.1), (0.14, 0.2, 0.32), (0.5, 0.5, 0.5), (0.82, 0.82, 0.8), (0.18, 0.28, 0.2), (0.55, 0.4, 0.22), (0.3, 0.3, 0.33)]


class Movimento:
    """Posição e rumo de um barco por frame, a partir de troços (f0, f1, pontos) e paragens entre eles."""

    def __init__(self, inicio, rumo0=0.0):
        self.trocos = []
        self.inicio = Vector(inicio)
        self.rumo0 = rumo0

    def troco(self, f0, f1, pontos, ease=True):
        self.trocos.append((f0, f1, mover.Trajeto(pontos), ease))
        return self

    def em(self, f):
        pos, rumo = self.inicio, self.rumo0
        for f0, f1, tr, ease in self.trocos:
            if f < f0:
                return pos, rumo
            u = util.clamp((f - f0) / max(1, f1 - f0))
            if ease:
                u = util.ease_in_out_sine(u)
            p, d = tr.em(u * tr.comprimento)
            pos = p
            rumo = math.atan2(-d.x, d.y)
            if f <= f1:
                return pos, rumo
        return pos, rumo

    def aplicar(self, obj, ctx, passo=2):
        frames, locs, rumos = [], [], []
        prev = None
        for f in range(0, ctx.n, passo):
            p, r = self.em(f)
            if prev is not None:
                while r - prev > math.pi:
                    r -= 2 * math.pi
                while r - prev < -math.pi:
                    r += 2 * math.pi
            prev = r
            frames.append(f)
            locs.append((p.x, p.y, p.z if len(p) > 2 else 0.0))
            rumos.append(r)
        util.animar_vetor(obj, "location", frames, locs)
        util.animar(obj, "rotation_euler", frames, rumos, index=2)


def balanco(obj, semente, amp=1.0, periodo=110):
    """Balanço na água: um vazio filho com rotação e altura em ciclo."""
    r = random.Random(semente)
    b = vazio(f"{obj.name}_balanco", obj.users_collection[0], obj)
    for i, (a, k) in enumerate(((math.radians(1.6) * amp, 1.0), (math.radians(0.9) * amp, 0.7))):
        ph = r.uniform(0, periodo)
        fs = [ph + periodo * j / 8 for j in range(9)]
        fc = util.animar(b, "rotation_euler", fs, [a * math.sin(2 * math.pi * j / 8 * k * (1 + i)) for j in range(9)], index=i, interp="BEZIER")
        fc.modifiers.new("CYCLES")
    ph = r.uniform(0, periodo)
    fs = [ph + periodo * 0.7 * j / 8 for j in range(9)]
    fc = util.animar(b, "location", fs, [0.25 * amp * math.sin(2 * math.pi * j / 8) for j in range(9)], index=2, interp="BEZIER")
    fc.modifiers.new("CYCLES")
    return b


def mat_casco(nome, cor):
    """Casco com a cor do navio em cima e antivegetativa vermelha abaixo da linha de água."""
    m = bpy.data.materials.get(nome)
    if m:
        return m
    m = bpy.data.materials.new(nome)
    nt = m.node_tree
    nos = util.Nos(nt)
    b = nt.nodes["Principled BSDF"]
    tc = nos.no("ShaderNodeTexCoord")
    sep = nos.no("ShaderNodeSeparateXYZ")
    nos.liga(tc.outputs["Object"], sep.inputs[0])
    f = nos.math("GREATER_THAN", sep.outputs["Z"], 0.6)
    branco = nos.math("GREATER_THAN", sep.outputs["Z"], 0.25)
    c = nos.mix("RGBA", branco, (0.38, 0.07, 0.05, 1), (0.85, 0.85, 0.82, 1))
    c = nos.mix("RGBA", f, c, (*cor[:3], 1))
    nos.liga(c, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.5
    b.inputs["Metallic"].default_value = 0.2
    return m


def porta_contentores(ctx, nome, cor, rotulo, semente, comp=128.0, boca=21.0):
    col = ctx.col("navios")
    raiz = vazio(nome, col)
    bal = balanco(raiz, semente, amp=0.5, periodo=160)
    casco = mat_casco(f"casco_{nome}", cor)
    branco = mat("navio_branco", (0.9, 0.9, 0.88), rug=0.5)
    vidro = mat_luz("navio_ponte", (1.0, 0.85, 0.6), 2.5, noite=True, base=0.1)
    convés = mat("navio_conves", (0.28, 0.3, 0.27), rug=0.8)
    hb = boca / 2
    y0, y1 = -comp / 2, comp / 2
    g = Malha()
    contorno = [(-hb, y0), (hb, y0), (hb, y1 - 22), (hb * 0.7, y1 - 9), (0, y1), (-hb * 0.7, y1 - 9), (-hb, y1 - 22)]
    g.prisma(contorno, -6.0, 5.0, casco)
    g.prisma([(x * 0.96, y * 0.99) for x, y in contorno], 5.0, 5.1, convés)
    # castelo (ponte) à popa, chaminé e mastro
    g.bloco(-hb + 1, hb - 1, y0 + 3, y0 + 14, 5.0, 19.0, branco)
    g.bloco(-hb - 1.5, hb + 1.5, y0 + 11, y0 + 14.5, 17.0, 20.0, branco)
    g.bloco(-hb - 1.4, hb + 1.4, y0 + 14.45, y0 + 14.55, 17.6, 19.3, vidro)
    for k in range(4):
        g.bloco(-hb + 1.1, hb - 1.1, y0 + 14.0, y0 + 14.08, 7.0 + k * 2.6, 8.2 + k * 2.6, vidro)
    g.bloco(-2.2, 2.2, y0 + 4, y0 + 9, 19.0, 26.0, mat(f"chamine_{nome}", cor, rug=0.5))
    g.bloco(-2.25, 2.25, y0 + 3.95, y0 + 9.05, 24.0, 25.0, branco)
    g.tubo((0, y1 - 6, 5), (0, y1 - 6, 16), 0.25, branco)
    g.esfera((hb + 1.5, y0 + 13, 20.4), 0.3, mat_luz("nav_verde", (0.1, 1.0, 0.3), 12.0, noite=True, base=1.0))
    g.esfera((-hb - 1.5, y0 + 13, 20.4), 0.3, mat_luz("nav_vermelha", (1.0, 0.1, 0.05), 12.0, noite=True, base=1.0))
    g.esfera((0, y1 - 6, 16.3), 0.3, mat_luz("nav_branca", (1.0, 0.95, 0.85), 12.0, noite=True, base=1.0))
    # carga: pilhas de contentores (cores sóbrias, para não se confundirem com as entregas)
    r = random.Random(semente)
    mats = [mat(f"carga_{i}", c, rug=0.6, metal=0.3) for i, c in enumerate(CARGA)]
    filas = int((boca - 2) // 2.55)
    y = y0 + 16.0
    while y < y1 - 18:
        for k in range(filas):
            x = -(filas - 1) * 2.55 / 2 + k * 2.55
            alt = r.choice((1, 2, 2, 3, 3, 3, 4))
            for t in range(alt):
                g.caixa((x, y + 3.03, 5.1 + 1.3 + t * 2.6), (2.44, 6.06, 2.59), r.choice(mats))
        y += 6.7
    g.objeto(f"{nome}_m", col, bal)
    if rotulo:
        m = mat("navio_letras", (0.95, 0.95, 0.95), rug=0.5)
        for lado in (-1, 1):
            me = util.texto_malha(rotulo, util.fonte(800), tamanho=3.0, extrusao=0.05)
            me.materials.append(m)
            t = util.objeto(f"{nome}_nome_{lado}", me, col, (lado * (hb + 0.06), y1 - 34, 1.6))
            t.rotation_euler = (math.pi / 2, 0, lado * math.pi / 2)
            t.parent = bal
    return raiz


def rebocador(ctx, nome, semente):
    col = ctx.col("navios")
    raiz = vazio(nome, col)
    bal = balanco(raiz, semente, amp=1.3, periodo=70)
    g = Malha()
    g.prisma([(-3.5, -11), (3.5, -11), (3.5, 6), (0, 12), (-3.5, 6)], -1.8, 2.2, mat_casco("casco_rebocador", (0.7, 0.1, 0.06)))
    g.bloco(-2.5, 2.5, -4, 3, 2.2, 6.0, mat("navio_branco", (0.9, 0.9, 0.88)))
    g.bloco(-2.55, 2.55, 2.9, 3.05, 4.4, 5.6, mat_luz("navio_ponte", (1.0, 0.85, 0.6), 2.5, noite=True, base=0.1))
    g.bloco(-0.8, 0.8, -6, -4, 2.2, 8.5, mat("rebocador_chamine", (0.1, 0.1, 0.1)))
    for x in (-3.6, 3.6):
        g.tubo((x, -9, 1.6), (x, 5, 1.6), 0.45, mat("defensa", (0.03, 0.03, 0.03)), seg=6)
    g.objeto(f"{nome}_m", col, bal)
    return raiz


def veleiro(ctx, nome, semente, cor_faixa=(0.12, 0.25, 0.5), vela=True, estai=True):
    col = ctx.col("navios")
    raiz = vazio(nome, col)
    bal = balanco(raiz, semente, amp=2.0, periodo=60)
    branco = mat("veleiro_branco", (0.92, 0.92, 0.9), rug=0.35)
    faixa = mat(f"veleiro_faixa_{nome}", cor_faixa, rug=0.4)
    madeira = mat("veleiro_madeira", (0.55, 0.38, 0.22), rug=0.6)
    g = Malha()
    g.prisma([(-1.6, -4.5), (1.6, -4.5), (1.7, 1.5), (0.9, 3.8), (0, 4.8), (-0.9, 3.8), (-1.7, 1.5)], -0.7, 1.0, branco)
    g.prisma([(-1.62, -4.52), (1.62, -4.52), (1.72, 1.5), (0.92, 3.82), (0, 4.82), (-0.92, 3.82), (-1.72, 1.5)], 0.55, 0.75, faixa)
    g.bloco(-1.2, 1.2, -4.2, 1.0, 1.0, 1.08, madeira)
    g.bloco(-0.9, 0.9, -0.8, 1.6, 1.0, 1.6, branco)
    g.tubo((0, 1.2, 1.0), (0, 1.2, 12.0), 0.08, branco)
    g.tubo((0, 1.2, 2.6), (0, -3.8, 2.6), 0.06, branco)
    if vela:
        vela_m = mat("vela", (0.96, 0.95, 0.92), rug=0.7, **{"Sheen Weight": 0.3})
        g.poligono([(0.05, 1.1, 2.7), (0.05, -3.7, 2.7), (0.05, 1.1, 11.8)], vela_m)
        g.poligono([(-0.05, 1.1, 11.8), (-0.05, -3.7, 2.7), (-0.05, 1.1, 2.7)], vela_m)
        if estai:
            g.poligono([(0.03, 1.3, 11.0), (0.03, 4.6, 1.3), (0.03, 1.3, 1.6)], vela_m)
            g.poligono([(-0.03, 1.3, 1.6), (-0.03, 4.6, 1.3), (-0.03, 1.3, 11.0)], vela_m)
    g.objeto(f"{nome}_m", col, bal)
    return raiz, bal


def traineira(ctx, nome, semente, cor):
    col = ctx.col("navios")
    raiz = vazio(nome, col)
    bal = balanco(raiz, semente, amp=1.5, periodo=80)
    g = Malha()
    g.prisma([(-2.6, -7), (2.6, -7), (2.8, 3), (1.4, 7), (0, 8.5), (-1.4, 7), (-2.8, 3)], -1.2, 1.8, mat_casco(f"casco_{nome}", cor))
    g.prisma([(-2.62, -7.02), (2.62, -7.02), (2.82, 3), (1.42, 7.02), (0, 8.52), (-1.42, 7.02), (-2.82, 3)], 1.2, 1.5, mat("traineira_faixa", (0.95, 0.75, 0.1)))
    g.bloco(-1.6, 1.6, -5.0, -1.0, 1.8, 4.6, mat("navio_branco", (0.9, 0.9, 0.88)))
    g.bloco(-1.65, 1.65, -1.05, -0.95, 3.2, 4.2, mat_luz("navio_ponte", (1.0, 0.85, 0.6), 2.5, noite=True, base=0.1))
    g.tubo((0, 2, 1.8), (0, 2, 9.0), 0.1, mat("navio_branco", (0.9, 0.9, 0.88)))
    g.tubo((0, 2, 7.5), (0, 7.5, 2.0), 0.04, mat("grua_cabo", (0.05, 0.05, 0.05)), seg=4)
    g.objeto(f"{nome}_m", col, bal)
    return raiz


def barcaca(ctx):
    """Pontão grande (40 × 40 m) que traz a grua nova em outubro, empurrado por dois rebocadores."""
    col = ctx.col("navios")
    raiz = vazio("barcaca", col)
    bal = balanco(raiz, 31, amp=0.3, periodo=200)
    g = Malha()
    g.bloco(-22, 22, -20, 20, -3.0, 2.2, mat("barcaca", (0.3, 0.31, 0.33), rug=0.7, metal=0.4))
    for y in (-20.05, 20.05):
        x = -22.0
        while x < 22:
            g.bloco(x, x + 2.0, y - 0.05, y + 0.05, 0.6, 1.8, mat("pintura_amarela", (0.85, 0.65, 0.1)))
            x += 4.0
    # carris e calços onde a grua assenta
    for y in (-18.5, -18.5 + 30.0):
        g.bloco(-21, 21, y + 1.4, y + 1.6, 2.2, 2.6, mat("carril", (0.35, 0.33, 0.3), rug=0.35, metal=0.9))
    g.objeto("barcaca_m", col, bal)
    return raiz


# ---------------------------------------------------------------- agenda


def construir(ctx):
    F = ctx.F
    berco = L.CAIS_NAVIO
    chegada = [(330, -520), (170, -170), (70, -45), (15, -18), (berco.x, berco.y)]
    partida = [(berco.x, berco.y), (-60, -32), (-110, -110), (-105, -300), (-40, -700)]
    navios = []

    # Navio A: chega na abertura, parte em abril
    a = porta_contentores(ctx, "navio_a", (0.1, 0.16, 0.3), "AURORA", 1)
    saida_a = [(berco.x, berco.y), (-60, -32), (-110, -110), (-100, -260)]
    Movimento(chegada[0], 0).troco(F("abertura", 2.0), F("abertura", 17.5), chegada).troco(F("m04", 1.0), F("m04", 16.0), saida_a).aplicar(a, ctx)
    mover.visivel(a, 0, F("m04", 16.5))
    # Navio B: chega em maio, parte no início de agosto
    b = porta_contentores(ctx, "navio_b", (0.42, 0.08, 0.06), "ESTRELA", 2)
    Movimento(chegada[0], 0).troco(F("m05", 0.5), F("m05", 13.0), chegada).troco(F("m08", 0.0), F("m08", 9.0), partida).aplicar(b, ctx)
    mover.visivel(b, F("m05", 0.4), F("m08", 9.5))
    # Navio C: chega em agosto, parte no fim de setembro (para a barcaça da grua nova poder atracar)
    c = porta_contentores(ctx, "navio_c", (0.08, 0.3, 0.22), "MARÉ", 3)
    Movimento(chegada[0], 0).troco(F("m08", 5.0), F("m08", 15.0), chegada).troco(F("m09", 10.0), F("m09", 16.0), partida).aplicar(c, ctx)
    mover.visivel(c, F("m08", 4.9), F("m10", 0.5))
    # Navio D: chega no início de novembro (turno da noite) e fica até ao fim, com luzes de Natal
    d = porta_contentores(ctx, "navio_d", (0.12, 0.13, 0.16), "BRISA", 4)
    Movimento(chegada[0], 0).troco(F("m11", 0.0), F("m11", 9.0), chegada).aplicar(d, ctx)
    mover.visivel(d, F("m10", 15.0))
    ctx.navio_d = d
    # Novembro: mais dois navios no mar (um fundeado à espera, outro a sair)
    e = porta_contentores(ctx, "navio_e", (0.3, 0.3, 0.32), "ATLÂNTICO", 5)
    Movimento((260, -380), math.radians(70)).troco(F("m11", 2.0), F("m11", 20.0), [(260, -380), (140, -330)]).aplicar(e, ctx)
    mover.visivel(e, F("m11", 0.0), F("m12", 0.0))
    f_ = porta_contentores(ctx, "navio_f", (0.45, 0.3, 0.1), "SOL", 6)
    Movimento((-60, -420), math.radians(-100)).troco(F("m11", 0.0), F("m11", 21.0), [(-60, -420), (240, -470)]).aplicar(f_, ctx)
    mover.visivel(f_, F("m11", 0.0), F("m12", 0.0))
    # Fecho: o navio do ano seguinte entra no porto, todo iluminado
    seguinte = porta_contentores(ctx, "navio_ano_seguinte", (0.95, 0.95, 0.95), str(ctx.ano + 1), 7)
    Movimento((150, -480), 0).troco(F("fecho", 0.0), F("fecho", 21.0), [(150, -480), (90, -260), (40, -120)], ease=False).aplicar(seguinte, ctx)
    mover.visivel(seguinte, F("fecho", 0.0))
    ctx.navio_seguinte = seguinte

    # Ao longe, dois cargueiros a atravessar o horizonte o ano todo
    for i, (y, x0, x1, dur) in enumerate(((-900, -900, 900, 160), (-1250, 900, -900, 220))):
        n = porta_contentores(ctx, f"navio_longe_{i}", CARGA[i + 1], None, 20 + i)
        rumo = -math.pi / 2 if x1 > x0 else math.pi / 2
        n.location = (x0, y, 0)
        n.rotation_euler = (0, 0, rumo)
        fc = util.animar(n, "location", [0, dur * 30], [x0, x1], index=0)
        fc.modifiers.new("CYCLES")

    # Outubro: a barcaça com a grua nova, empurrada por dois rebocadores; volta a sair no fim do mês
    bc = barcaca(ctx)
    cais_bc = (L.BARCACA_X, -21.0)
    mb = Movimento((L.BARCACA_X + 40, -420), 0).troco(F("m09", 13.0), F("m10", 3.5), [(L.BARCACA_X + 40, -420), (L.BARCACA_X + 10, -140), cais_bc])
    mb.troco(F("m10", 11.5), F("m10", 16.0), [cais_bc, (L.BARCACA_X + 10, -90), (L.BARCACA_X + 60, -300)])
    mb.aplicar(bc, ctx)
    mover.visivel(bc, F("m09", 12.9), F("m10", 16.0))
    ctx.barcaca_mov = mb
    for k, dx in enumerate((-12.0, 12.0)):
        rb = rebocador(ctx, f"rebocador_barcaca_{k}", 40 + k)
        rb.parent = bc
        rb.location = (dx, -28.0, 0)
        mover.visivel(rb, F("m09", 12.9), F("m10", 16.0))

    # Rebocadores que acompanham as chegadas e as partidas dos porta-contentores
    for k, (f0, f1, pts) in enumerate(
        (
            (F("abertura", 4.0), F("abertura", 17.5), [(300, -470), (160, -150), (60, -40), (5, -36)]),
            (F("m04", 0.0), F("m04", 15.0), [(20, -40), (-70, -48), (-120, -125), (-110, -260)]),
            (F("m05", 1.0), F("m05", 13.0), [(300, -470), (160, -150), (60, -40), (5, -36)]),
            (F("m08", 5.5), F("m08", 15.0), [(300, -470), (160, -150), (60, -40), (5, -36)]),
            (F("m11", 0.5), F("m11", 9.0), [(300, -470), (160, -150), (60, -40), (5, -36)]),
        )
    ):
        rb = rebocador(ctx, f"rebocador_{k}", 60 + k)
        Movimento(pts[0], 0).troco(f0, f1, pts).aplicar(rb, ctx, passo=3)
        mover.visivel(rb, f0, f1 + 60)

    # Traineiras a entrar e sair o ano todo (há sempre barcos a mexer)
    cores = [(0.1, 0.3, 0.6), (0.7, 0.12, 0.1), (0.1, 0.45, 0.3), (0.85, 0.6, 0.1)]
    for k in range(4):
        t = traineira(ctx, f"traineira_{k}", 80 + k, cores[k])
        periodo = 900 + k * 170
        pts = [(L.PONTAO_X + 8 + k * 4, -6), (L.PONTAO_X + 30, -80), (L.PONTAO_X - 20 + k * 30, -260), (L.PONTAO_X - 140 + k * 40, -340), (L.PONTAO_X + 8 + k * 4, -6)]
        curva = mover.curva(f"rota_traineira_{k}", [(x, y, 0) for x, y in pts], ctx.col("navios"), fechada=True, suave=True)
        mover.circuito(t, curva, periodo, fase=k * 0.27)

    # Veleiros na marina (parados) e dois a velejar ao largo
    for k in range(4):
        v, _ = veleiro(ctx, f"veleiro_marina_{k}", 100 + k, cor_faixa=[(0.12, 0.25, 0.5), (0.6, 0.1, 0.1), (0.1, 0.4, 0.3), (0.2, 0.2, 0.2), (0.85, 0.6, 0.1)][k], vela=False)
        v.location = (L.MARINA_X + 5.5, -11.5 - k * 7.0, 0)
        v.rotation_euler = (0, 0, math.pi / 2 if k % 2 == 0 else -math.pi / 2)
    for k in range(2):
        v, _ = veleiro(ctx, f"veleiro_largo_{k}", 120 + k)
        pts = [(-260 + k * 220, -300 - k * 80), (-80 + k * 220, -420 - k * 60), (40 + k * 200, -330 - k * 60), (-100 + k * 200, -250 - k * 70), (-260 + k * 220, -300 - k * 80)]
        curva = mover.curva(f"rota_veleiro_{k}", [(x, y, 0) for x, y in pts], ctx.col("navios"), fechada=True, suave=True)
        mover.circuito(v, curva, 2400 + k * 500, fase=k * 0.5)

    regata(ctx)


def regata(ctx):
    """Julho: uma regata de veleiros sai da marina e atravessa a baía em frente ao porto, de oeste para este,
    a passar à frente do navio atracado."""
    F = ctx.F
    cores = [(0.85, 0.15, 0.1), (0.1, 0.35, 0.75), (0.95, 0.75, 0.1), (0.1, 0.55, 0.35), (0.95, 0.95, 0.95), (0.55, 0.2, 0.6), (0.95, 0.45, 0.1)]
    f0, f1 = F("m07", 0.0), F("m07", 19.0)
    r = random.Random(52)
    for k, cor in enumerate(cores):
        v, _ = veleiro(ctx, f"veleiro_regata_{k}", 140 + k, cor_faixa=cor)
        y0 = -40.0 - (k % 3) * 7.0 + r.uniform(-1.5, 1.5)
        x0 = -112.0 + k * 6.0 + r.uniform(-2.0, 2.0)
        x1 = x0 + 118.0 + r.uniform(-8.0, 8.0)
        pts = [(x0, y0), ((x0 + x1) / 2, y0 - 3.0 + r.uniform(-2, 2)), (x1, y0 + r.uniform(-2, 2))]
        Movimento(pts[0], -math.pi / 2).troco(f0, f1, pts, ease=False).aplicar(v, ctx)
        mover.visivel(v, f0, F("m08", 0.0))
