# Chão de Marte: fundo plano da cratera, encostas e borda, planalto à volta com montes ao longe, e o planeta
# inteiro por baixo (para o fecho, quando a câmara sobe). Pedras, trilhos dos rovers, campo de painéis solares e
# mastros de holofotes.

import math
import random

import bpy
from mathutils import Vector
from mathutils.noise import noise as ruido

from comum import mover
from comum.geo import Malha, mat, mat_luz
from rc import util

from . import layout as L
from .efeitos import crescer

PLANETA_R = 20000.0


def material_areia(nome="areia_marte", escuro=0.0):
    m = bpy.data.materials.get(nome)
    if m:
        return m
    m = bpy.data.materials.new(nome)
    nt = m.node_tree
    nos = util.Nos(nt)
    b = nt.nodes["Principled BSDF"]
    tc = nos.no("ShaderNodeTexCoord")
    grande = nos.no("ShaderNodeTexNoise")
    grande.inputs["Scale"].default_value = 0.012
    grande.inputs["Detail"].default_value = 4.0
    nos.liga(tc.outputs["Object"], grande.inputs["Vector"])
    fino = nos.no("ShaderNodeTexNoise")
    fino.inputs["Scale"].default_value = 1.6
    fino.inputs["Detail"].default_value = 6.0
    nos.liga(tc.outputs["Object"], fino.inputs["Vector"])
    c1 = (0.42 - escuro * 0.15, 0.17 - escuro * 0.06, 0.08, 1)
    c2 = (0.68, 0.33, 0.16, 1)
    cor = nos.mix("RGBA", grande.outputs["Fac"], c1, c2)
    cor = nos.mix("RGBA", nos.math("MULTIPLY", fino.outputs["Fac"], 0.35), cor, (0.3, 0.12, 0.06, 1))
    nos.liga(cor, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.95
    bump = nos.no("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.35
    nos.liga(fino.outputs["Fac"], bump.inputs["Height"])
    nos.liga(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def altura(x, y):
    """Cota do terreno: plano no fundo da cratera, encosta até à borda, planalto ondulado e montes ao longe."""
    r = math.hypot(x, y)
    a = math.atan2(y, x)
    var = 1.0 + 0.22 * ruido(Vector((math.cos(a) * 3.0, math.sin(a) * 3.0, 0.5)))
    if r < L.CRATERA_R - 25:
        return 0.0
    if r < L.CRATERA_R:
        u = (r - (L.CRATERA_R - 25)) / 25
        return 0.6 * u * u
    if r < L.BORDA_R:
        u = (r - L.CRATERA_R) / (L.BORDA_R - L.CRATERA_R)
        return 0.6 + (L.BORDA_H * var - 0.6) * (u * u * (3 - 2 * u))
    if r < 330:
        u = (r - L.BORDA_R) / 100
        return L.BORDA_H * var * (1 - 0.45 * (u * u * (3 - 2 * u)))
    base = L.BORDA_H * var * 0.55
    longe = util.clamp((r - 330) / 1500)
    montes = 90.0 * max(0.0, ruido(Vector((x * 0.0016, y * 0.0016, 2.0)))) * longe
    ond = 6.0 * ruido(Vector((x * 0.01, y * 0.01, 7.0)))
    # o planeta curva por baixo, ao longe
    curva = -(r * r) / (2 * PLANETA_R)
    return base + montes + ond + curva


def chao(ctx):
    col = ctx.col("chao")
    areia = material_areia()
    # fundo da cratera (disco) e anéis do terreno à volta, numa grelha polar
    g = Malha()
    raios = [0, 40, 80, 120, 140, 150, 160, 168, 175, 182, 190, 198, 206, 214, 222, 230, 240, 255, 275, 300, 330, 380, 450, 550, 700, 900, 1200, 1600, 2200, 3000]
    na = 160

    def ponto(i, j):
        r = raios[j]
        a = 2 * math.pi * i / na
        x, y = r * math.cos(a), r * math.sin(a)
        return (x, y, altura(x, y))

    g.grelha(na, len(raios) - 1, lambda i, j: ponto(i % na if i < na else 0, j), areia)
    g.objeto("chao_marte", col)
    # o planeta inteiro, por baixo (só se vê de muito alto)
    g = Malha()
    g.esfera((0, 0, -PLANETA_R - 25.0), PLANETA_R, material_areia("planeta", escuro=0.5), seg=96)
    p = g.objeto("planeta", col)
    p.visible_shadow = False


def trilhos(ctx):
    """Trilhos batidos pelos rovers entre a nave e cada edifício (e o da obra, até à cúpula)."""
    col = ctx.col("chao")
    m = mat("trilho", (0.32, 0.15, 0.08), rug=0.98)
    g = Malha()
    larg = L.TRILHO_LARG
    for t in L.TRILHOS:
        for a, b in zip(t, t[1:]):
            a, b = Vector((a[0], a[1], 0)), Vector((b[0], b[1], 0))
            d = b - a
            n = Vector((-d.y, d.x, 0)).normalized() * larg
            g.prisma([tuple((a - n).xy), tuple((b - n).xy), tuple((b + n).xy), tuple((a + n).xy)], 0.0, 0.025, m)
        for p in t[1:-1]:
            g.cilindro((p[0], p[1], 0.0), larg, 0.025, m, seg=16)  # as curvas do trilho, sem falhas
    o = g.objeto("trilhos", col)
    mover.visivel(o, ctx.F("m01", 0.0))


def pedras(ctx):
    col = ctx.col("chao")
    r = random.Random(11)
    ms = [mat(f"pedra_{k}", c, rug=0.9) for k, c in enumerate([(0.3, 0.14, 0.08), (0.42, 0.22, 0.12), (0.22, 0.12, 0.08)])]
    cam = L.Caminhos()
    modulos = L.Grade([p for ps in ctx.pos_modulos.values() for p in ps])
    g = Malha()
    n = 0
    tentativas = 0
    while n < 520 and tentativas < 20000:
        tentativas += 1
        rr = math.sqrt(r.random()) * 320
        a = r.uniform(0, 2 * math.pi)
        x, y = rr * math.cos(a), rr * math.sin(a)
        if rr < 150:
            if not L.livre(x, y, 6.0) or L.na_zona(x, y) or modulos.perto(x, y, 5.0) or cam.perto(x, y, 2.0):
                continue
            if any(x0 - 8 < x < x1 + 8 and y0 - 8 < y < y1 + 8 for _, rets in L.ZONAS.values() for x0, x1, y0, y1 in rets):
                continue
        s = r.uniform(0.3, 1.6) if rr < 160 else r.uniform(1.0, 5.0)
        g.esfera((x, y, altura(x, y) + s * 0.25), s, r.choice(ms), seg=6, esc=(r.uniform(0.8, 1.4), r.uniform(0.8, 1.4), r.uniform(0.45, 0.8)))
        n += 1
    g.objeto("pedras", col)


def paineis_solares(ctx):
    col = ctx.col("chao")
    vidro = mat("painel_solar", (0.03, 0.05, 0.12), rug=0.15, metal=0.4, **{"Coat Weight": 0.6})
    aco = mat("painel_aco", (0.6, 0.6, 0.62), rug=0.4, metal=0.7)
    g = Malha()
    x0, x1, y0, y1 = L.PAINEIS
    for fila in range(5):
        for k in range(8):
            x, y = x0 + 2 + k * 4.0, y0 + 2 + fila * 4.2
            g.cilindro((x, y, 0.0), 0.06, 1.0, aco, seg=4)
            g.poligono([(x - 1.8, y - 1.0, 0.8), (x + 1.8, y - 1.0, 0.8), (x + 1.8, y + 1.0, 1.6), (x - 1.8, y + 1.0, 1.6)], vidro)
    o = g.objeto("paineis_solares", col)
    crescer(o, ctx.F("m01", 0.4), ctx.F("m01", 2.0))


def holofotes(ctx):
    """Mastros com holofotes à volta da colónia (luz real à noite e na tempestade)."""
    col = ctx.col("chao")
    poste = mat("mastro", (0.5, 0.5, 0.52), rug=0.5, metal=0.6)
    lamp = mat_luz("holofote", (1.0, 0.9, 0.75), 18.0, noite=True, base=0.0)
    sitios = [(-12, -48), (16, -46), (-44, -20), (26, 6), (-30, 44), (8, 64), (60, 10), (-90, -6), (66, 70), (-2, 20)]
    g = Malha()
    ctx.luzes_noite = getattr(ctx, "luzes_noite", [])
    for x, y in sitios:
        g.cilindro((x, y, 0.0), 0.14, 7.0, poste, seg=8)
        g.caixa((x, y, 7.2), (0.9, 0.4, 0.5), lamp)
        luz = bpy.data.lights.new(f"holofote_{x}_{y}", "SPOT")
        luz.color = (1.0, 0.88, 0.72)
        luz.spot_size = math.radians(110)
        luz.spot_blend = 0.6
        luz.shadow_soft_size = 0.5
        o = bpy.data.objects.new(f"holofote_{x}_{y}", luz)
        o.location = (x, y, 7.0)
        ctx.col("luzes").objects.link(o)
        ctx.luzes_noite.append((luz, 9000.0))
        mover.visivel(o, ctx.F("m01", 0.0))
    o = g.objeto("holofotes", col)
    mover.visivel(o, ctx.F("m01", 0.0))


def construir(ctx):
    chao(ctx)
    trilhos(ctx)
    pedras(ctx)
    paineis_solares(ctx)
    holofotes(ctx)
