# Chão: relva à volta, terra batida no recinto do parque, caminhos, estrada de acesso (por onde chegam as carrinhas
# na abertura), vedação baixa com a entrada a sul, árvores redondas (em flor na primavera, laranja no outono),
# candeeiros e a vila na encosta a norte (casas com janelas que se acendem à noite).

import math
import random

import bpy
from mathutils import Vector

from comum.geo import Malha, mat, mat_luz
from rc import util

from . import layout as L
from . import vegetacao

X0, X1, Y0, Y1 = -112.0, 112.0, -66.0, 108.0  # recinto


def chao(ctx):
    col = ctx.col("chao")
    relva = util.material_pbr("relva", "leafy_grass", escala=6.0, coords="Object", antitile=True, variacao=0.35)
    terra = util.material_pbr("terra_batida", "gravel_floor", escala=4.0, coords="Object", antitile=True, variacao=0.25, tinta=(0.62, 0.5, 0.36, 1), tinta_forca=0.35)
    calcada = util.material_pbr("calcada", "herringbone_pavement", escala=2.5, coords="Object", tinta=(0.86, 0.83, 0.77, 1), tinta_forca=0.6)

    def manchas(nos, b, cor):
        # a relva espalha-se por manchas (ruído) à medida que o valor global "relva" sobe
        ctl = util.controlo_no(nos)
        tc = nos.no("ShaderNodeTexCoord")
        ru = nos.no("ShaderNodeTexNoise")
        ru.inputs["Scale"].default_value = 0.035
        ru.inputs["Detail"].default_value = 3.0
        nos.liga(tc.outputs["Object"], ru.inputs["Vector"])
        limiar = nos.math("MULTIPLY_ADD", ctl.outputs["relva"], -0.85, 1.08)
        mr = nos.no("ShaderNodeMapRange")
        nos.liga(nos.math("SUBTRACT", ru.outputs[0], limiar), mr.inputs["Value"])
        mr.inputs["From Min"].default_value = -0.015
        mr.inputs["From Max"].default_value = 0.015
        nos.liga(mr.outputs[0], b.inputs["Alpha"])

    relva_recinto = util.material_pbr("relva_recinto", "leafy_grass", escala=6.0, coords="Object", antitile=True, variacao=0.3, extra=manchas)
    asfalto = util.material_pbr("estrada", "aerial_asphalt_01", escala=10.0, coords="Object")
    g = Malha()
    g.bloco(-650, 650, -520, 140, L.Z0 - 3.0, L.Z0 - 0.02, relva)
    g.objeto("relva", col)
    g = Malha()
    g.bloco(X0, X1, Y0, Y1, L.Z0 - 0.5, L.Z0, terra)
    g.objeto("recinto", col)
    g = Malha()
    g.poligono([(X0, Y0, L.Z0 + 0.01), (X1, Y0, L.Z0 + 0.01), (X1, Y1, L.Z0 + 0.01), (X0, Y1, L.Z0 + 0.01)], relva_recinto)
    rr = g.objeto("relva_recinto", col)
    rr.visible_shadow = False
    # caminhos de calçada entre a entrada, a praça e as diversões
    g = Malha()
    larg = 3.2

    def caminho(a, b):
        a, b = Vector(a), Vector(b)
        d = (b - a)
        n = Vector((-d.y, d.x)).normalized() * larg
        g.prisma([tuple(a - n), tuple(b - n), tuple(b + n), tuple(a + n)], L.Z0, L.Z0 + 0.03, calcada)

    pontos = [((0, -66), (0, -12)), ((0, -12), (-36, 8)), ((0, -12), (8, 38)), ((0, -12), (44, 60)), ((0, -12), (78, 22)),
              ((-36, 8), (-52, 32)), ((-36, 8), (-42, 64)), ((8, 38), (44, 60)), ((-50, -36), (40, -36)), ((0, -12), (20, 8))]
    for a, b in pontos:
        caminho(a, b)
    g.poligono([(L.PRACA.x + 15.0 * math.cos(2 * math.pi * k / 48), L.PRACA.y + 15.0 * math.sin(2 * math.pi * k / 48), L.Z0 + 0.035) for k in range(48)], calcada)
    g.objeto("caminhos", col)
    # estrada de acesso, de oeste, a passar à porta do parque
    g = Malha()
    g.bloco(-650, 650, -84, -72, L.Z0 - 0.4, L.Z0 + 0.01, asfalto)
    g.bloco(-14, 14, -72, -66, L.Z0 - 0.4, L.Z0 + 0.01, asfalto)
    g.objeto("estrada", col)


def vedacao(ctx):
    col = ctx.col("chao")
    branco = mat("vedacao_branca", (0.9, 0.9, 0.88), rug=0.6)
    g = Malha()
    cantos = [(-9.0, Y0), (X0, Y0), (X0, Y1), (X1, Y1), (X1, Y0), (9.0, Y0)]
    for (ax, ay), (bx, by) in zip(cantos, cantos[1:]):
        a, b = Vector((ax, ay, L.Z0)), Vector((bx, by, L.Z0))
        n = max(1, int((b - a).length / 2.5))
        for i in range(n + 1):
            p = a.lerp(b, i / n)
            g.caixa((p.x, p.y, L.Z0 + 0.6), (0.12, 0.12, 1.2), branco)
        for z in (0.55, 1.0):
            g.tubo(a + Vector((0, 0, z)), b + Vector((0, 0, z)), 0.04, branco, seg=4)
    g.objeto("vedacao", col)


def arvores(ctx):
    """Árvores redondas à volta do recinto: verdes, em flor (março a maio), laranja no outono."""
    col = ctx.col("arvores_parque")
    tronco = mat("tronco", (0.28, 0.2, 0.14), rug=0.9)
    m = bpy.data.materials.new("copa")
    nt = m.node_tree
    nos = util.Nos(nt)
    b = nt.nodes["Principled BSDF"]
    ctl = util.controlo_no(nos)
    info = nos.no("ShaderNodeObjectInfo")
    verde = nos.mix("RGBA", info.outputs["Random"], (0.16, 0.32, 0.1, 1), (0.28, 0.42, 0.14, 1))
    flor = nos.mix("RGBA", info.outputs["Random"], (0.95, 0.62, 0.72, 1), (0.98, 0.85, 0.9, 1))
    laranja = nos.mix("RGBA", info.outputs["Random"], (0.75, 0.38, 0.08, 1), (0.85, 0.6, 0.15, 1))
    c = nos.mix("RGBA", ctl.outputs["flor"], verde, flor)
    c = nos.mix("RGBA", ctl.outputs["outono"], c, laranja)
    nos.liga(c, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.85
    b.inputs["Subsurface Weight"].default_value = 0.15
    r = random.Random(5)
    pts = []
    for i in range(170):
        lado = r.random()
        if lado < 0.3:
            x, y = r.uniform(X0 - 40, X0 - 6), r.uniform(Y0 - 10, Y1 + 20)
        elif lado < 0.6:
            x, y = r.uniform(X1 + 6, X1 + 45), r.uniform(Y0 - 10, Y1 + 20)
        elif lado < 0.85:
            x, y = r.uniform(X0, X1), r.uniform(Y1 + 4, Y1 + 28)
        else:
            x, y = r.uniform(-190, 190), r.uniform(-150, -92)
            if abs(x) < 60:
                continue
        pts.append((x, y))
    # algumas dentro do recinto, à volta da praça
    for k in range(10):
        a = 2 * math.pi * k / 10 + 0.2
        pts.append((L.PRACA.x + 19 * math.cos(a), L.PRACA.y + 19 * math.sin(a)))
    for i, (x, y) in enumerate(pts):
        h = r.uniform(4.0, 7.5)
        g = Malha()
        g.cilindro((0, 0, -0.2), 0.22 * h / 5, h * 0.55, tronco, seg=6, raio_topo=0.14 * h / 5)
        for k in range(3):
            g.esfera((r.uniform(-0.8, 0.8) * h / 5, r.uniform(-0.8, 0.8) * h / 5, h * (0.62 + 0.12 * k)), h * r.uniform(0.28, 0.36), m, seg=10, esc=(1.0, 1.0, 0.85))
        g.objeto(f"arvore_{i:03d}", col, loc=(x, y, L.Z0))


def candeeiros(ctx):
    col = ctx.col("chao")
    poste = mat("poste_parque", (0.12, 0.16, 0.14), rug=0.5, metal=0.6)
    lamp = mat_luz("poste_parque_luz", (1.0, 0.82, 0.55), 14.0, noite=True, base=0.0)
    sitios = [(-6, -40), (6, -40), (-14, -20), (14, -20), (-22, 0), (14, 4), (-20, 30), (22, 28), (-30, 46), (18, 56), (60, 12), (64, 40), (-14, -60), (14, -60), (-46, -30), (32, -30)]
    g = Malha()
    ctx.luzes_noite = getattr(ctx, "luzes_noite", [])
    for x, y in sitios:
        g.cilindro((x, y, L.Z0), 0.1, 4.2, poste, seg=8)
        g.esfera((x, y, L.Z0 + 4.4), 0.3, lamp, seg=10)
        if len(ctx.luzes_noite) < 8 and abs(x) < 30:
            luz = bpy.data.lights.new(f"candeeiro_{x}_{y}", "POINT")
            luz.color = (1.0, 0.8, 0.55)
            luz.shadow_soft_size = 0.6
            o = bpy.data.objects.new(f"candeeiro_{x}_{y}", luz)
            o.location = (x, y, L.Z0 + 4.2)
            ctx.col("luzes").objects.link(o)
            ctx.luzes_noite.append((luz, 600.0))
    g.objeto("candeeiros", col)


def encosta(ctx):
    """Encosta a norte com relva, árvores e a vila: casas brancas com telhados de barro e janelas que se acendem."""
    col = ctx.col("vila")
    relva = util.material_pbr("encosta_relva", "leafy_grass", escala=8.0, coords="Object", antitile=True, variacao=0.35)
    r = random.Random(7)

    def altura(x, y):
        if y < 135:
            return L.Z0
        t = (y - 135.0)
        return L.Z0 + t * 0.16 + 0.00045 * t * t + 6.0 * math.sin(x / 55.0) * util.clamp(t / 60) + 3.0 * math.sin(x / 23.0 + y / 31.0) * util.clamp(t / 40)

    ctx.altura_encosta = altura
    nx, ny = 90, 40
    xs = [-520 + 1040 * i / nx for i in range(nx + 1)]
    ys = [120 + 520 * (j / ny) ** 1.3 for j in range(ny + 1)]
    g = Malha()
    g.grelha(nx, ny, lambda i, j: (xs[i], ys[j], altura(xs[i], ys[j]) - (1.5 if ys[j] < 141 else 0)), relva)
    g.objeto("encosta", col)

    # casas: em ruas que sobem a encosta
    parede = mat("casa_parede", (0.86, 0.84, 0.8), rug=0.85)
    parede2 = mat("casa_parede_ocre", (0.85, 0.7, 0.45), rug=0.85)
    parede3 = mat("casa_parede_azul", (0.55, 0.68, 0.8), rug=0.85)
    telha = util.material_pbr("casa_telha", "red_brick", escala=1.5, coords="Object", tinta=(0.75, 0.32, 0.18, 1), tinta_forca=0.7)
    porta = mat("casa_porta", (0.2, 0.12, 0.08), rug=0.7)
    g = Malha()
    jan = Malha()
    janela = mat_luz("casa_janela", (1.0, 0.75, 0.42), 4.0, noite=True, base=0.0)
    janela_apagada = mat("casa_janela_escura", (0.04, 0.05, 0.06), rug=0.2)
    casas = 0
    ctx.casas_vila = []  # (x, y, largura, profundidade, cota, altura) de cada casa
    for j in range(46):
        y = 150 + j * 7.5 + r.uniform(-1.5, 1.5)
        x = -440.0 + r.uniform(0, 10)
        while x < 440:
            larg = r.uniform(7, 13)
            prof = r.uniform(7, 10)
            # menos casas no meio, por trás do parque
            dens = (0.6 if abs(x) > 60 else 0.4) * (1.0 if y < 330 else 0.6)
            if r.random() < dens:
                z = altura(x, y)
                h = r.choice((5.5, 6.0, 8.5, 9.0, 11.5))
                pm = r.choice((parede, parede, parede, parede2, parede3))
                g.bloco(x - larg / 2, x + larg / 2, y - prof / 2, y + prof / 2, z - 3.0, z + h, pm)
                # telhado de quatro águas
                ap = Vector((x, y, z + h + 2.6))
                cs = [Vector((x - larg / 2 - 0.3, y - prof / 2 - 0.3, z + h)), Vector((x + larg / 2 + 0.3, y - prof / 2 - 0.3, z + h)), Vector((x + larg / 2 + 0.3, y + prof / 2 + 0.3, z + h)), Vector((x - larg / 2 - 0.3, y + prof / 2 + 0.3, z + h))]
                cume = [ap + Vector((-larg * 0.25, 0, 0)), ap + Vector((larg * 0.25, 0, 0))]
                g.poligono([cs[0], cs[1], cume[1], cume[0]], telha)
                g.poligono([cs[2], cs[3], cume[0], cume[1]], telha)
                g.poligono([cs[1], cs[2], cume[1]], telha)
                g.poligono([cs[3], cs[0], cume[0]], telha)
                # janelas na fachada sul (virada para o parque)
                andares = int(h // 2.8)
                for a in range(andares):
                    for k in range(max(1, int(larg // 3))):
                        jx = x - larg / 2 + 1.5 + k * 3.0
                        if jx > x + larg / 2 - 1.0:
                            break
                        acesa = r.random() < 0.55
                        jan.caixa((jx + 0.4, y - prof / 2 - 0.04, z + 1.2 + a * 2.8), (1.0, 0.08, 1.3), janela if acesa else janela_apagada)
                g.caixa((x + larg / 2 - 1.5, y - prof / 2 - 0.05, z + 1.0), (1.0, 0.1, 2.0), porta)
                ctx.casas_vila.append((x, y, larg, prof, z, h))
                casas += 1
            x += larg + r.uniform(1.0, 6.0)
    g.objeto("casas", col)
    jan.objeto("casas_janelas", col)
    # igreja no alto, com torre sineira
    x, y = -60.0, 395.0
    z = altura(x, y)
    g = Malha()
    g.bloco(x - 9, x + 9, y - 16, y + 16, z - 3, z + 14, parede)
    g.prisma([(x - 9.5, y - 16.5), (x + 9.5, y - 16.5), (x + 9.5, y + 16.5), (x - 9.5, y + 16.5)], z + 14, z + 14.3, telha)
    g.bloco(x - 4, x + 4, y - 22, y - 14, z - 3, z + 26, parede)
    g.cilindro((x, y - 18, z + 26), 4.0, 6.0, telha, seg=4, raio_topo=0.2)
    g.objeto("igreja", col)
    arvores_encosta(ctx)
    print(f"  {casas} casas na encosta", flush=True)


def arvores_encosta(ctx):
    """Árvores espalhadas pela encosta (pinheiros e árvores redondas da vegetação já preparada)."""
    try:
        cols = vegetacao.carregar()
    except Exception as e:  # sem a cache (npm run blender:vegetacao), a encosta fica só com relva
        print(f"  (sem vegetação: {e})")
        return
    escolha = [c for n, c in cols.items() if any(k in n for k in ("pinheiro", "redonda", "ilha", "arvore"))] or list(cols.values())
    pts = []
    r = random.Random(12)
    alt = ctx.altura_encosta
    for i in range(700):
        x = r.uniform(-500, 500)
        y = 140 + r.random() ** 0.8 * 480
        if abs(x) < 40 and y < 200:
            continue
        pts.append((x, y, alt(x, y) - 0.3, r.uniform(0, 6.28), r.uniform(1.6, 2.6), r.randrange(len(escolha))))
    col = ctx.col("arvores")
    for i, (x, y, z, rot, esc, k) in enumerate(pts):
        e = bpy.data.objects.new(f"arvore_encosta_{i:03d}", None)
        e.instance_type = "COLLECTION"
        e.instance_collection = escolha[k]
        e.location = (x, y, z)
        e.rotation_euler = (0, 0, rot)
        e.scale = (esc, esc, esc)
        col.objects.link(e)


def construir(ctx):
    chao(ctx)
    vedacao(ctx)
    arvores(ctx)
    candeeiros(ctx)
    encosta(ctx)
