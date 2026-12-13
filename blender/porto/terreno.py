# Mar, cais, molhe com farol, encosta com a vila (casas brancas de telhados de barro), estradas, linha do
# comboio, postes de iluminação e o pontão. Tudo estático, menos a água (ondas) e as luzes (noite).

import math
import random

import bpy
from mathutils import Vector

from comum.geo import Malha, mat, mat_luz, vazio
from rc import util

from . import layout as L
from . import vegetacao


def agua(ctx):
    """Plano de água com ondas no normal (ruído 4D animado) e reflexos."""
    m = bpy.data.materials.new("agua")
    nt = m.node_tree
    nos = util.Nos(nt)
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.08
    b.inputs["IOR"].default_value = 1.33
    b.inputs["Specular IOR Level"].default_value = 0.6
    tc = nos.no("ShaderNodeTexCoord")
    mp = nos.no("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.09, 0.16, 0.09)
    nos.liga(tc.outputs["Object"], mp.inputs["Vector"])
    onda = nos.no("ShaderNodeTexNoise", noise_dimensions="4D")
    onda.name = "onda"
    onda.inputs["Scale"].default_value = 1.0
    onda.inputs["Detail"].default_value = 6.0
    onda.inputs["Roughness"].default_value = 0.55
    nos.liga(mp.outputs[0], onda.inputs["Vector"])
    fina = nos.no("ShaderNodeTexNoise", noise_dimensions="4D")
    fina.name = "onda_fina"
    fina.inputs["Scale"].default_value = 6.0
    fina.inputs["Detail"].default_value = 3.0
    nos.liga(mp.outputs[0], fina.inputs["Vector"])
    soma = nos.math("MULTIPLY_ADD", fina.outputs["Fac"], 0.35, onda.outputs["Fac"])
    bump = nos.no("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.35
    bump.inputs["Distance"].default_value = 0.4
    nos.liga(soma, bump.inputs["Height"])
    nos.liga(bump.outputs[0], b.inputs["Normal"])
    # mais verde-escuro ao perto, azul do céu ao longe (o reflexo faz o resto)
    lw = nos.no("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.3
    cor = nos.mix("RGBA", lw.outputs["Facing"], (0.012, 0.045, 0.05, 1), (0.03, 0.07, 0.09, 1))
    nos.liga(cor, b.inputs["Base Color"])
    n = ctx.n
    for nome, vel in (("onda", 0.05), ("onda_fina", 0.16)):
        fc = util.animar(nt, f'nodes["{nome}"].inputs["W"].default_value', [0, n], [0.0, n / ctx.fps * vel])
        for k in fc.keyframe_points:
            k.interpolation = "LINEAR"
    g = Malha()
    g.poligono([(-3000, -3000, 0), (3000, -3000, 0), (3000, 3000, 0), (-3000, 3000, 0)], m)
    o = g.objeto("agua", ctx.col("terreno"))
    ctx.mat_agua = m
    return o


def cais(ctx):
    col = ctx.col("terreno")
    chao = util.material_pbr("cais_chao", "square_concrete_pavers", escala=3.0, coords="Object", antitile=True, variacao=0.25)
    patio = util.material_pbr("cais_patio", "tarred_gravel", escala=5.0, coords="Object", antitile=True, variacao=0.3)
    estrada = util.material_pbr("cais_estrada", "aerial_asphalt_01", escala=10.0, coords="Object", antitile=True, variacao=0.2)
    muro = util.material_pbr("cais_muro", "precast_concrete_wall", escala=4.0, coords="Object", variacao=0.2)
    obra = util.material_pbr("obra_chao", "gravel_floor", escala=4.0, coords="Object", antitile=True, variacao=0.3)
    borracha = mat("defensa", (0.03, 0.03, 0.03), rug=0.8)
    ferro = mat("cabeco", (0.08, 0.08, 0.09), rug=0.5, metal=0.6)
    branco = mat("pintura_branca", (0.8, 0.8, 0.78), rug=0.7)
    amarelo = mat("pintura_amarela", (0.85, 0.65, 0.1), rug=0.7)
    z = L.Z0
    g = Malha()
    # o cais: um bloco único, do molhe ao pontão novo, até à encosta
    g.bloco(-168.0, 150.0, 0.0, 140.0, -4.0, z, chao)
    # muro do cais e coroamento
    g.bloco(-168.0, 150.0, -0.6, 0.0, -4.0, z + 0.25, muro)
    g.objeto("cais", col)
    # pátios (asfalto escuro por baixo dos contentores) e a obra do lugar 6
    g = Malha()
    for b, p in ctx.patios.items():
        if b == "lugar6":
            continue
        x0, y0 = p["x0"] - 3.0, p["y0"] - 2.5
        x1 = p["x0"] + p["baias"] * L.PASSO_X + 3.0
        y1 = p["y0"] + p["filas"] * L.PASSO_Y + 2.5
        g.bloco(x0, x1, y0, y1, z, z + 0.03, patio)
    g.objeto("patios", col)
    g = Malha()
    x0, x1, y0, y1 = L.OBRA
    g.bloco(x0, x1, y0, y1, z, z + 0.025, obra)
    g.objeto("obra_chao", col)
    # estradas: interior (y = ESTRADA_Y) e de trás; marcas pintadas
    g = Malha()
    g.bloco(-165.0, L.ESTRADA_X1, L.ESTRADA_Y - 4.5, L.ESTRADA_Y + 4.5, z, z + 0.04, estrada)
    g.bloco(-165.0, 148.0, 96.0 - 4.5, 96.0 + 4.5, z, z + 0.04, estrada)
    for x in (-110.0, -58.0, 26.0, 64.0):
        g.bloco(x - 4.5, x + 4.5, L.ESTRADA_Y, 96.0, z, z + 0.04, estrada)
    g.objeto("estradas", col)
    g = Malha()
    for y, x1 in ((L.ESTRADA_Y, L.ESTRADA_X1 - 3), (96.0, 145.0)):
        x = -162.0
        while x < x1:
            g.bloco(x, x + 3.0, y - 0.08, y + 0.08, z + 0.04, z + 0.06, branco)
            x += 7.0
    # linhas amarelas junto à borda do cais e faixas dos pátios
    g.bloco(-165.0, 148.0, 2.6, 2.8, z, z + 0.05, amarelo)
    for b, p in ctx.patios.items():
        if b == "lugar6":
            continue
        for i in range(p["filas"] + 1):
            yy = p["y0"] + i * L.PASSO_Y
            g.bloco(p["x0"], p["x0"] + p["baias"] * L.PASSO_X, yy - 0.06, yy + 0.06, z + 0.03, z + 0.05, branco)
    g.objeto("marcas", col)
    # defensas e cabeços ao longo do cais
    g = Malha()
    x = -164.0
    while x < 148:
        g.bloco(x - 0.6, x + 0.6, -1.1, -0.6, -2.6, z - 0.2, borracha)
        x += 9.0
    x = -160.0
    while x < 146:
        g.cilindro((x, 1.2, z), 0.32, 0.55, ferro, seg=10)
        g.esfera((x, 1.2, z + 0.6), 0.38, ferro, seg=10, esc=(1, 1, 0.5))
        x += 18.0
    g.objeto("defensas", col)


def molhe(ctx):
    """Molhe de blocos de pedra com passadiço até ao farol."""
    col = ctx.col("terreno")
    pedra = util.material_pbr("molhe_pedra", "aerial_grass_rock", escala=6.0, coords="Object", variacao=0.3, tinta=(0.62, 0.6, 0.57, 1), tinta_forca=0.8)
    betao = mat("molhe_betao", (0.5, 0.49, 0.47), rug=0.9)
    r = random.Random(4)
    g = Malha()
    pts = [Vector((x, y, 0)) for x, y in L.MOLHE]
    for a, b in zip(pts, pts[1:]):
        d = b - a
        n = int(d.length / 3.0)
        lado = Vector((-d.y, d.x, 0)).normalized()
        for i in range(n):
            c = a.lerp(b, i / n)
            for k in range(-3, 4):
                p = c + lado * (k * 2.6 + r.uniform(-0.6, 0.6))
                g.esfera((p.x, p.y, r.uniform(-1.5, 1.2) + (2.0 - abs(k) * 0.55)), r.uniform(1.4, 2.4), pedra, seg=6, esc=(r.uniform(0.8, 1.3), r.uniform(0.8, 1.3), r.uniform(0.6, 0.9)))
        g.tubo(a + Vector((0, 0, 2.4)), b + Vector((0, 0, 2.4)), 1.6, betao, seg=4)
    g.objeto("molhe", col)


def farol(ctx):
    """Farol no fim do molhe: torre branca com riscas vermelhas, lanterna e um feixe que roda."""
    col = ctx.col("marcos")
    branco = mat("farol_branco", (0.88, 0.88, 0.86), rug=0.6)
    vermelho = mat("farol_vermelho", (0.65, 0.08, 0.06), rug=0.6)
    escuro = mat("farol_escuro", (0.08, 0.08, 0.09), rug=0.4, metal=0.5)
    vidro = mat("farol_vidro", (0.2, 0.25, 0.25), rug=0.05, **{"Coat Weight": 1.0})
    luz = mat_luz("farol_luz", (1.0, 0.9, 0.7), 40.0)
    p = L.FAROL
    g = Malha()
    g.cilindro((p.x, p.y, 0.0), 4.5, 3.0, mat("molhe_betao", (0.5, 0.49, 0.47)), seg=16)
    for i in range(6):
        g.cilindro((p.x, p.y, 3.0 + i * 3.0), 2.2 - i * 0.12, 3.0, branco if i % 2 == 0 else vermelho, seg=20, raio_topo=2.2 - (i + 1) * 0.12)
    topo = 21.0
    g.cilindro((p.x, p.y, topo), 2.4, 0.4, escuro, seg=20)
    g.cilindro((p.x, p.y, topo + 0.4), 1.3, 2.4, vidro, seg=16)
    g.cilindro((p.x, p.y, topo + 0.6), 0.6, 1.6, luz, seg=10)
    g.cilindro((p.x, p.y, topo + 2.8), 1.5, 1.4, vermelho, seg=16, raio_topo=0.2)
    g.objeto("farol", col)
    # feixe: dois cones opostos, com emissão aditiva que se desvanece ao longe
    m = bpy.data.materials.new("farol_feixe")
    m.surface_render_method = "BLENDED"
    m.use_backface_culling = False
    nt = m.node_tree
    nt.nodes.clear()
    nos = util.Nos(nt)
    out = nos.no("ShaderNodeOutputMaterial")
    em = nos.no("ShaderNodeEmission")
    em.inputs["Color"].default_value = (1.0, 0.92, 0.75, 1)
    tr = nos.no("ShaderNodeBsdfTransparent")
    tc = nos.no("ShaderNodeTexCoord")
    sep = nos.no("ShaderNodeSeparateXYZ")
    nos.liga(tc.outputs["Object"], sep.inputs[0])
    dist = nos.math("ABSOLUTE", sep.outputs["X"])
    fade = nos.math("SUBTRACT", 1.0, nos.math("DIVIDE", dist, 140.0, clamp_=True))
    ctl = util.controlo_no(nos)
    forca = nos.math("MULTIPLY", nos.math("MULTIPLY", fade, fade), nos.math("MULTIPLY_ADD", ctl.outputs["noite"], 0.5, 0.06))
    nos.liga(forca, em.inputs["Strength"])
    add = nos.no("ShaderNodeAddShader")
    nos.liga(em.outputs[0], add.inputs[0])
    nos.liga(tr.outputs[0], add.inputs[1])
    nos.liga(add.outputs[0], out.inputs["Surface"])
    g = Malha()
    g.cilindro((0, 0, 0), 0.5, 140.0, m, seg=16, raio_topo=9.0, eixo="X", tampa=False)
    o = g.objeto("farol_feixe", col)
    o2 = o.copy()
    o2.rotation_euler = (0, 0, math.pi)
    rot = vazio("farol_rot", col, loc=(p.x, p.y, topo + 1.4))
    o.parent = rot
    o2.parent = rot
    col.objects.link(o2)
    o.visible_shadow = o2.visible_shadow = False
    fc = util.animar(rot, "rotation_euler", [0, 90], [0.0, 2 * math.pi], index=2)
    for k in fc.keyframe_points:
        k.interpolation = "LINEAR"
    fc.modifiers.new("CYCLES")
    ld = bpy.data.lights.new("farol_luz", "POINT")
    ld.energy = 3000
    ld.color = (1.0, 0.88, 0.65)
    ld.shadow_soft_size = 0.5
    util.objeto("farol_luz", ld, col, (p.x, p.y, topo + 1.4))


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
    enc = g.objeto("encosta", col)

    # casas: em ruas que sobem a encosta, mais densas perto do porto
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
    for j in range(46):
        y = 150 + j * 7.5 + r.uniform(-1.5, 1.5)
        x = -440.0 + r.uniform(0, 10)
        while x < 440:
            larg = r.uniform(7, 13)
            prof = r.uniform(7, 10)
            # menos casas no meio, onde a câmara olha para o porto e na zona do comboio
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
                # janelas na fachada sul (virada para o porto)
                andares = int(h // 2.8)
                for a in range(andares):
                    for k in range(max(1, int(larg // 3))):
                        jx = x - larg / 2 + 1.5 + k * 3.0
                        if jx > x + larg / 2 - 1.0:
                            break
                        acesa = r.random() < 0.55
                        jan.caixa((jx + 0.4, y - prof / 2 - 0.04, z + 1.2 + a * 2.8), (1.0, 0.08, 1.3), janela if acesa else janela_apagada)
                g.caixa((x + larg / 2 - 1.5, y - prof / 2 - 0.05, z + 1.0), (1.0, 0.1, 2.0), porta)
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
    arvores(ctx, enc)
    print(f"  {casas} casas na encosta", flush=True)


def arvores(ctx, encosta_obj):
    """Árvores espalhadas pela encosta (pinheiros e árvores redondas da vegetação já preparada)."""
    try:
        cols = vegetacao.carregar()
    except Exception as e:  # sem a cache, a encosta fica só com relva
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
        e = bpy.data.objects.new(f"arvore_{i:03d}", None)
        e.instance_type = "COLLECTION"
        e.instance_collection = escolha[k]
        e.location = (x, y, z)
        e.rotation_euler = (0, 0, rot)
        e.scale = (esc, esc, esc)
        col.objects.link(e)


def iluminacao(ctx):
    """Torres de iluminação altas (acendem-se à noite) e algumas luzes reais por cima dos pátios."""
    col = ctx.col("iluminacao")
    poste = mat("poste", (0.6, 0.6, 0.62), rug=0.5, metal=0.6)
    lamp = mat_luz("poste_lampada", (1.0, 0.85, 0.62), 25.0, noite=True, base=0.0)
    g = Malha()
    sitios = [(-150, 46), (-82, 35), (-30, 36), (-24, 46), (40, 34), (72, 60), (140, 50), (-128, 92), (-40, 92), (40, 92), (110, 92)]
    ctx.luzes_noite = []
    for i, (x, y) in enumerate(sitios):
        h = 28.0
        g.cilindro((x, y, L.Z0), 0.45, h, poste, seg=8, raio_topo=0.25)
        g.bloco(x - 2.2, x + 2.2, y - 0.4, y + 0.4, L.Z0 + h, L.Z0 + h + 0.3, poste)
        for k in range(4):
            g.caixa((x - 1.65 + k * 1.1, y - 0.5, L.Z0 + h - 0.35), (0.9, 0.25, 0.55), lamp)
        if i % 2 == 0:
            ld = bpy.data.lights.new(f"poste_luz_{i}", "SPOT")
            ld.energy = 0
            ld.spot_size = math.radians(120)
            ld.spot_blend = 0.6
            ld.color = (1.0, 0.82, 0.6)
            ld.shadow_soft_size = 0.8
            util.objeto(f"poste_luz_{i}", ld, col, (x, y - 1.0, L.Z0 + h - 1.0))
            ctx.luzes_noite.append((ld, 220000.0))
    g.objeto("postes", col)


def ferrovia(ctx):
    col = ctx.col("terreno")
    carril = mat("carril", (0.35, 0.33, 0.3), rug=0.35, metal=0.9)
    travessa = mat("travessa", (0.28, 0.24, 0.2), rug=0.9)
    balastro = util.material_pbr("balastro", "gravel_floor", escala=2.0, coords="Object")
    y = L.FERROVIA_Y
    g = Malha()
    g.bloco(-400, 400, y - 2.2, y + 2.2, L.Z0 - 0.2, L.Z0 + 0.25, balastro)
    for s in (-0.72, 0.72):
        g.bloco(-400, 400, y + s - 0.04, y + s + 0.04, L.Z0 + 0.32, L.Z0 + 0.48, carril)
    x = -400.0
    while x < 400:
        g.bloco(x - 0.13, x + 0.13, y - 1.3, y + 1.3, L.Z0 + 0.22, L.Z0 + 0.34, travessa)
        x += 0.9
    g.objeto("ferrovia", col)


def vedacoes(ctx):
    """Vedação da obra do lugar 6 (aparece em junho), com a entrada aberta à frente do terminal."""
    col = ctx.col("obra")
    rede = mat("vedacao", (0.55, 0.57, 0.58), rug=0.5, metal=0.7)
    lona = mat("vedacao_lona", ctx.cores["lugar6"], rug=0.8)
    g = Malha()
    x0, x1, y0, y1 = L.OBRA
    cantos = [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]
    for (ax, ay), (bx, by) in zip(cantos, cantos[1:]):
        a, b = Vector((ax, ay, L.Z0)), Vector((bx, by, L.Z0))
        n = int((b - a).length / 3.0)
        for i in range(n + 1):
            p = a.lerp(b, i / n)
            if abs(p.y - y0) < 0.1 and abs(p.x - L.ENTRADA_OBRA.x) < 4.9:
                continue  # nada na entrada
            g.cilindro(p, 0.05, 2.2, rede, seg=4)
        # lona fina entre os postes; a entrada (à frente do terminal) fica aberta
        trocos = [(a, b)]
        if ay == y0 and by == y0:
            trocos = [(a, Vector((L.ENTRADA_OBRA.x - 5, y0, L.Z0))), (Vector((L.ENTRADA_OBRA.x + 5, y0, L.Z0)), b)]
        for p0, p1 in trocos:
            if abs(p1.x - p0.x) > abs(p1.y - p0.y):
                g.bloco(min(p0.x, p1.x), max(p0.x, p1.x), p0.y - 0.03, p0.y + 0.03, L.Z0 + 0.15, L.Z0 + 1.9, lona)
            else:
                g.bloco(p0.x - 0.03, p0.x + 0.03, min(p0.y, p1.y), max(p0.y, p1.y), L.Z0 + 0.15, L.Z0 + 1.9, lona)
    o = g.objeto("obra_vedacao", col)
    ctx.vedacao = o


def pontoes(ctx):
    """Pontão da marina (veleiros) e pontão novo junto ao terminal."""
    col = ctx.col("terreno")
    madeira = util.material_pbr("pontao_madeira", "herringbone_pavement", escala=2.0, coords="Object", tinta=(0.55, 0.42, 0.3, 1), tinta_forca=0.8)
    estaca = mat("pontao_estaca", (0.2, 0.17, 0.14), rug=0.9)
    g = Malha()
    for x, comp in ((L.MARINA_X, 36.0), (L.PONTAO_X, 30.0)):
        g.bloco(x - 1.6, x + 1.6, -comp, 0.0, 0.9, 1.25, madeira)
        y = -2.0
        while y > -comp:
            for s in (-1, 1):
                g.cilindro((x + s * 1.7, y, -2.0), 0.18, 4.0, estaca, seg=6)
            y -= 4.0
    # dedos da marina
    for k in range(4):
        y = -8.0 - k * 7.0
        g.bloco(L.MARINA_X + 1.6, L.MARINA_X + 9.0, y - 0.6, y + 0.6, 0.9, 1.2, madeira)
    g.objeto("pontoes", col)


def construir(ctx):
    agua(ctx)
    cais(ctx)
    molhe(ctx)
    farol(ctx)
    encosta(ctx)
    iluminacao(ctx)
    ferrovia(ctx)
    vedacoes(ctx)
    pontoes(ctx)
