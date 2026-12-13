# Edifícios-ícone de cada lugar e os eventos do ano que acontecem neles (frames em cena["eventos"], de
# src/city/eventos.ts). Espelha src/city/Landmarks.tsx: as cores são as dos grupos e os letreiros usam o nome curto
# do grupo do lugar (um lugar sem grupo não tem letreiro com nome).

import math
import random

import bmesh
import bpy
from mathutils import Matrix, Vector

from . import util
from .util import XZ, Construtor


def centro(ctx, bid):
    b = next(b for b in ctx.cena["bairros"] if b["id"] == bid)
    return b["centroBuraco"]


def bairro(ctx, bid):
    return next(b for b in ctx.cena["bairros"] if b["id"] == bid)


def cor(ctx, bid):
    """Cor do grupo do lugar (linear, RGBA)."""
    return util.hex_rgb(bairro(ctx, bid)["cor"])


def escura(c, t=0.75):
    """A cor escurecida (para coroas e painéis)."""
    return (*util.misturar(c[:3], (0.02, 0.02, 0.03), t), 1)


def letreiro(ctx, bid):
    """Nome curto do grupo do lugar, em maiúsculas, ou '' se o lugar não tem grupo."""
    b = bairro(ctx, bid)
    return (b["curto"] or b["nome"]).upper() if b["temGrupo"] else ""


def clara(hexcor):
    """A cor é clara (letras escuras por cima leem-se melhor)?"""
    h = hexcor.lstrip("#")
    r, g, b = (int(h[i : i + 2], 16) / 255 for i in (0, 2, 4))
    return 0.299 * r + 0.587 * g + 0.114 * b > 0.62


def texto_largura(texto, peso, tamanho, extrusao, largura_max):
    """Malha de texto que não passa de `largura_max` (encolhe os nomes compridos)."""
    me = util.texto_malha(texto, util.fonte(peso), tamanho=tamanho, extrusao=extrusao)
    xs = [v.co.x for v in me.vertices]
    largura = (max(xs) - min(xs)) if xs else 0.0
    if largura > largura_max:
        me.transform(Matrix.Scale(largura_max / largura, 4))
        largura = largura_max
    return me, largura


def mats():
    return dict(
        betao=util.material_pbr("betao_marcos", "concrete_panels", escala=1.5, neve=True),
        metal_ond=util.material_pbr("metal_ondulado", "corrugated_iron_02", escala=0.8, neve=True),
        aluminio=util.material("aluminio", (0.62, 0.64, 0.68, 1), rug=0.3, metal=0.85),
        escuro=util.material("escuro", (0.05, 0.05, 0.06, 1), rug=0.5),
        branco=util.material("branco", (0.85, 0.86, 0.86, 1), rug=0.5),
        laje=util.material("laje", (0.6, 0.59, 0.56, 1), rug=0.85),
        pneu=util.material("pneu", (0.03, 0.03, 0.03, 1), rug=0.8),
        amarelo=util.material("amarelo_grua", util.hex_rgb("#f2c230"), rug=0.45, metal=0.4),
        laranja=util.material("laranja_obra", util.hex_rgb("#f28c28"), rug=0.6),
    )


def emissivo(nome, cor, forca=1.0, base=None):
    m = util.material(nome, base or (0.05, 0.05, 0.05, 1), rug=0.4, emissao=cor, forca=forca)
    return m


def malha_obj(nome, c, materiais, col, loc=(0, 0, 0)):
    return util.objeto(nome, c.malha(nome, materiais), col, loc)


def mostrar(o, f_on, f_off=None):
    """Só se vê de f_on a f_off: o objeto e tudo o que lhe está preso (o hide_render de um pai vazio não esconde
    os filhos, e uma escala quase nula ainda deixa uma lâmina no chão)."""
    fs, vs = [0, f_on], [1 if f_on > 0 else 0, 0]
    if f_off is not None:
        fs.append(f_off)
        vs.append(1)
    for x in [o, *o.children_recursive]:
        util.animar(x, "hide_render", fs, vs, interp="CONSTANT")
        util.animar(x, "hide_viewport", fs, vs, interp="CONSTANT")


# ---------- Lugar 2: torre ----------


def torre(ctx, m):
    t = ctx.cena["torre"]
    W, Ht, cols, rows = t["w"], t["h"], t["cols"], t["rows"]
    cx, cz = centro(ctx, "lugar2")
    col = ctx.col("torre")
    vidro = vidro_torre()
    painel = util.material("painel_torre", util.hex_rgb("#2c2b45"), rug=0.35, metal=0.6)
    c = Construtor()
    up = Vector((0, 0, 1))
    cw, ch = W / cols, Ht / rows
    rng = random.Random(5)
    lobby_h = ch * 1.0
    for fi, n in enumerate((Vector((0, -1, 0)), Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((-1, 0, 0)))):
        tt = Vector((-n.y, n.x, 0))
        base = n * (W / 2)
        P = lambda u, v, d=0.0: base + tt * (u - W / 2) + up * v - n * d
        for r in range(rows):
            for k in range(cols):
                u0, u1 = k * cw, (k + 1) * cw
                v0, v1 = r * ch, (r + 1) * ch
                if r == 0:
                    # átrio de entrada, recuado, com uma porta aberta na fachada sul
                    if fi == 0 and k in (1, 2):
                        meio = W / 2
                        pu0, pu1 = (u0, meio - 0.19) if k == 1 else (meio + 0.19, u1)
                        c.quad([P(pu0, v0, 0.22), P(pu1, v0, 0.22), P(pu1, v1, 0.22), P(pu0, v1, 0.22)], 1, jan=0.99, normal=n)
                        # padieira por cima da porta
                        a, b = (meio - 0.19, meio) if k == 1 else (meio, meio + 0.19)
                        c.quad([P(a, 0.66, 0.22), P(b, 0.66, 0.22), P(b, v1, 0.22), P(a, v1, 0.22)], 1, jan=0.99, normal=n)
                    else:
                        c.quad([P(u0, v0, 0.22), P(u1, v0, 0.22), P(u1, v1, 0.22), P(u0, v1, 0.22)], 1, jan=rng.random(), normal=n)
                    continue
                esp = 0.09
                c.quad([P(u0, v0), P(u1, v0), P(u1, v0 + esp), P(u0, v0 + esp)], 2, normal=n)
                jan = rng.random()
                c.quad([P(u0, v0 + esp, 0.012), P(u1, v0 + esp, 0.012), P(u1, v1, 0.012), P(u0, v1, 0.012)], 1, jan=jan, normal=n)
                c.quad([P(u0, v0 + esp), P(u0, v0 + esp, 0.012), P(u1, v0 + esp, 0.012), P(u1, v0 + esp)], 2, normal=up)
            # transom (horizontal) em cada laje
            if r > 0:
                util_caixa_face(c, P(W / 2, r * ch, -0.008), tt, n, (W + 0.03, 0.03, 0.025), 0)
        # montantes verticais
        for k in range(cols + 1):
            util_caixa_face(c, P(k * cw, (Ht + lobby_h) / 2, -0.01), tt, n, (0.03, 0.035, Ht - lobby_h), 0)
        # pilares do átrio
        for k in range(cols + 1):
            util_caixa_face(c, P(k * cw, lobby_h / 2, -0.01), tt, n, (0.07, 0.07, lobby_h), 0)
    # tecto do átrio e chão
    c.quad([(-W / 2, -W / 2, lobby_h), (W / 2, -W / 2, lobby_h), (W / 2, W / 2, lobby_h), (-W / 2, W / 2, lobby_h)], 3, normal=(0, 0, -1))
    # interior do átrio (escuro e quente, vê-se pela porta)
    c.caixa((0, 0, lobby_h / 2), (W - 0.5, W - 0.5, lobby_h - 0.002), 4)
    # topo: coroa recuada com uma faixa de luz da cor do grupo, antena
    c.caixa((0, 0, Ht + 0.03), (W + 0.04, W + 0.04, 0.06), 3, sem=("-z",))
    c.caixa((0, 0, Ht + 0.06 + 0.45), (W * 0.78, W * 0.78, 0.9), 5, sem=("-z",))
    c.caixa((0, 0, Ht + 0.06 + 0.93), (W * 0.8, W * 0.8, 0.06), 3, sem=("-z",))
    c.caixa((0, 0, Ht + 1.0 + 1.2), (0.05, 0.05, 2.4), 0)
    cor_torre = cor(ctx, "lugar2")
    led = emissivo("led_torre", util.misturar(cor_torre, (1, 1, 1, 1), 0.15), 3.0)
    interior = util.material("atrio", (0.3, 0.25, 0.2, 1), rug=0.8, emissao=(1.0, 0.78, 0.55, 1), forca=0.15)
    coroa = util.material("coroa", escura(cor_torre), rug=0.3, metal=0.7)
    o = malha_obj("torre", c, [m["aluminio"], vidro, painel, m["betao"], interior, coroa], col, XZ(cx, cz))
    # faixa de LED na coroa
    c2 = Construtor()
    c2.caixa((0, 0, Ht + 0.06 + 0.82), (W * 0.785, W * 0.785, 0.05), 0, sem=("-z", "+z"))
    malha_obj("torre_led", c2, [led], col, XZ(cx, cz))
    # luz vermelha da antena, a piscar
    luz = util.material("luz_antena", (0.3, 0.02, 0.02, 1), emissao=(1, 0.05, 0.05, 1), forca=0)
    c3 = Construtor()
    c3.caixa((0, 0, Ht + 3.45), (0.09, 0.09, 0.09), 0)
    malha_obj("antena_luz", c3, [luz], col, XZ(cx, cz))
    fs, vs = [], []
    for f in range(0, ctx.cena["totalFrames"], 45):
        fs += [f, f + 9]
        vs += [25.0, 0.2]
    util.animar(luz.node_tree, 'nodes["Principled BSDF"].inputs["Emission Strength"].default_value', fs, vs, interp="CONSTANT")
    ctx.torre = o


def vidro_torre():
    """Vidro da torre: as janelas só se acendem à noite."""
    m = bpy.data.materials.get("vidro_torre")
    if m:
        return m
    m = util.material("vidro_torre", (0.025, 0.035, 0.06, 1), rug=0.03, metal=0.0)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["IOR"].default_value = 2.4
    nos = util.Nos(nt)
    ctl = util.controlo_no(nos)
    jan = nos.no("ShaderNodeAttribute", attribute_type="GEOMETRY", attribute_name="jan")
    aceso = nos.math("GREATER_THAN", jan.outputs["Fac"], 0.62)
    intensidade = nos.math("MULTIPLY_ADD", nos.math("FRACT", nos.math("MULTIPLY", jan.outputs["Fac"], 9.1)), 1.0, 0.3)
    nos.liga(nos.math("MULTIPLY", aceso, nos.math("MULTIPLY", ctl.outputs["noite"], intensidade)), b.inputs["Emission Strength"])
    b.inputs["Emission Color"].default_value = (1.0, 0.56, 0.25, 1)
    return m


def util_caixa_face(c, centro_, t, n, s, mat):
    from .predios import caixa_orientada

    caixa_orientada(c, centro_, t, n, s, mat)


# ---------- Lugar 1: armazém e camiões ----------


def armazem(ctx, m):
    cx, cz = centro(ctx, "lugar1")
    col = ctx.col("lugar1")
    c = Construtor()
    L, P_, Hh = 4.4, 2.7, 1.15
    c.caixa((0, 0, Hh / 2), (L, P_, Hh), 0, sem=("-z", "+z"))
    # telhado de duas águas, baixo
    cume = 0.32
    pts_l = [(-L / 2 - 0.05, -P_ / 2 - 0.05, Hh), (L / 2 + 0.05, -P_ / 2 - 0.05, Hh), (L / 2 + 0.05, 0, Hh + cume), (-L / 2 - 0.05, 0, Hh + cume)]
    pts_r = [(-L / 2 - 0.05, 0, Hh + cume), (L / 2 + 0.05, 0, Hh + cume), (L / 2 + 0.05, P_ / 2 + 0.05, Hh), (-L / 2 - 0.05, P_ / 2 + 0.05, Hh)]
    c.quad(pts_l, 1, normal=(0, -1, 1))
    c.quad(pts_r, 1, normal=(0, 1, 1))
    for sx in (-1, 1):
        c.quad([(sx * L / 2, -P_ / 2, Hh), (sx * L / 2, P_ / 2, Hh), (sx * L / 2, 0, Hh + cume)][:3] + [(sx * L / 2, 0, Hh + cume)], 0, normal=(sx, 0, 0))
    # cais de carga (fachada sul): 3 portões e pala
    for dx in (-1.3, 0, 1.3):
        c.caixa((dx, -P_ / 2 - 0.005, 0.38), (0.85, 0.02, 0.72), 2)
        c.caixa((dx, -P_ / 2 - 0.09, 0.2), (0.95, 0.18, 0.04), 3, sem=())
    c.caixa((0, -P_ / 2 - 0.22, 0.85), (L * 0.9, 0.45, 0.03), 4)
    # faixa da cor do grupo
    c.caixa((0, -P_ / 2 - 0.004, 1.0), (L, 0.01, 0.1), 5)
    portao = util.material_pbr("portao", "corrugated_iron_02", escala=0.5, tinta=(0.35, 0.3, 0.25, 1), tinta_forca=0.6)
    ouro = util.material("cor_armazem", cor(ctx, "lugar1"), rug=0.4, metal=0.3)
    malha_obj("armazem", c, [m["metal_ond"], util.material("telhado_armazem", (0.42, 0.44, 0.46, 1), rug=0.45, metal=0.6), portao, m["laje"], m["aluminio"], ouro], col, XZ(cx, cz))
    # letras na fachada: o nome curto do grupo
    nome = letreiro(ctx, "lugar1")
    if nome:
        me, _ = texto_largura(nome, 800, 0.34, 0.02, L - 0.6)
        me.transform(Matrix.Rotation(math.pi / 2, 4, "X"))
        me.materials.append(ouro)
        util.objeto("armazem_letras", me, col, XZ(cx, cz + P_ / 2 + 0.03, 1.2))


def camioes(ctx, m):
    p = ctx.cena["planta"]
    loop = p["camioes"]
    col = ctx.col("camioes")
    segs = []
    for i, a in enumerate(loop):
        b = loop[(i + 1) % len(loop)]
        segs.append((a, b, math.hypot(b[0] - a[0], b[1] - a[1])))
    per = sum(s[2] for s in segs)

    def ponto(s):
        s %= per
        for a, b, L in segs:
            if s <= L:
                dx, dz = (b[0] - a[0]) / L, (b[1] - a[1]) / L
                return a[0] + dx * s - dz * 0.36, a[1] + dz * s + dx * 0.36
            s -= L
        return loop[0]

    ouro = util.material("cor_armazem", cor(ctx, "lugar1"), rug=0.4, metal=0.3)
    vidro = util.material("vidro_camiao", (0.02, 0.03, 0.04, 1), rug=0.05, metal=0.5)
    c = Construtor()
    # trator (cabina) à frente (-y), reboque atrás
    c.caixa((0, -0.62, 0.2), (0.3, 0.32, 0.3), 0)
    c.caixa((0, -0.78, 0.25), (0.28, 0.01, 0.12), 1)
    c.caixa((0, 0.15, 0.32), (0.32, 1.25, 0.42), 2)
    c.caixa((0, 0.15, 0.3), (0.325, 1.0, 0.07), 0)
    for y in (-0.62, 0.45, 0.62):
        for sx in (-1, 1):
            roda(c, (sx * 0.15, y, 0.055), 0.055, 0.05, 3)
    me = c.malha("camiao", [ouro, vidro, m["branco"], m["pneu"]])
    fps = ctx.cena["fps"]
    total = ctx.cena["totalFrames"]
    # quantos camiões há em cada frame (cresce com as entregas do lugar 1, como no three.js)
    ass = sorted(a["assenta"] for a in ctx.cena["andares"] if a["bairro"] == "lugar1")
    vel = 3.2 * 0.6  # m/s
    for k in range(5):
        o = util.objeto(f"camiao_{k}", me, col)
        fs = list(range(0, total, 2))
        locs, yaws = [], []
        for f in fs:
            s = (f / fps) * vel + k * per / 5
            x, z = ponto(s)
            x2, z2 = ponto(s + 0.5)
            x0, z0 = ponto(s - 0.5)
            locs.append(XZ(x, z))
            yaws.append(math.atan2(x2 - x0, z2 - z0))
        # yaw contínuo (sem saltos de 2π)
        for i in range(1, len(yaws)):
            while yaws[i] - yaws[i - 1] > math.pi:
                yaws[i] -= 2 * math.pi
            while yaws[i] - yaws[i - 1] < -math.pi:
                yaws[i] += 2 * math.pi
        util.animar_vetor(o, "location", fs, locs)
        util.animar(o, "rotation_euler", fs, yaws, index=2)
        # aparece quando há entregas suficientes
        n_min = 22 * k
        f_on = 0 if k == 0 else (ass[n_min - 1] if n_min - 1 < len(ass) else total + 1)
        util.animar(o, "hide_render", [0, f_on], [1 if f_on > 0 else 0, 0], interp="CONSTANT")


def roda(c, centro_, r, w, mat, n=10):
    x, y, z = centro_
    anel = []
    for k in range(n):
        a = 2 * math.pi * k / n
        anel.append((math.cos(a) * r, math.sin(a) * r))
    for k in range(n):
        (y0, z0), (y1, z1) = anel[k], anel[(k + 1) % n]
        c.quad([(x - w / 2, y + y0, z + z0), (x - w / 2, y + y1, z + z1), (x + w / 2, y + y1, z + z1), (x + w / 2, y + y0, z + z0)], mat, normal=(0, y0 + y1, z0 + z1))


# ---------- Lugar 3: central ----------


def central(ctx, m):
    cx, cz = centro(ctx, "lugar3")
    col = ctx.col("lugar3")
    teal = util.material("cor_central", cor(ctx, "lugar3"), rug=0.4, metal=0.3)
    c = Construtor()
    c.caixa((0, -0.3, 0.75), (3.6, 2.4, 1.5), 0, sem=("-z",))
    c.caixa((0, -0.3, 1.52), (3.7, 2.5, 0.06), 1, sem=("-z",))
    for sx in (-1, 1):
        cilindro(c, (sx * 0.85, 0.75, 0), 0.38, 0.28, 4.6, 0, n=24)
        cilindro(c, (sx * 0.85, 0.75, 4.3), 0.29, 0.29, 0.25, 1, n=24)
    janelas = util.material("vidro_central", (0.04, 0.06, 0.07, 1), rug=0.08, metal=0.4)
    for dx in (-1.2, -0.4, 0.4, 1.2):
        c.caixa((dx, -0.3 - 1.205, 0.9), (0.45, 0.01, 0.35), 2)
    malha_obj("central", c, [m["betao"], teal, janelas], col, XZ(cx, cz))
    # letreiro com o nome curto do grupo, na fachada
    nome = letreiro(ctx, "lugar3")
    if nome:
        me, _ = texto_largura(nome, 800, 0.42, 0.03, 3.2)
        me.transform(Matrix.Rotation(math.pi / 2, 4, "X"))
        me.transform(Matrix.Translation((0, 0, -0.15)))
        me.materials.append(util.material("letras_central", (0.95, 0.97, 0.97, 1), rug=0.3, emissao=(0.8, 1, 0.97, 1), forca=0.6))
        util.objeto("letreiro_central", me, col, XZ(cx, cz + 0.3 + 1.23, 1.15))
    vapor(ctx, [XZ(cx + sx * 0.85, cz - 0.75, 4.6) for sx in (-1, 1)], col)


def cilindro(c, base, r0, r1, h, mat, n=16):
    x, y, z = base
    for k in range(n):
        a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        p = [(x + r0 * math.cos(a0), y + r0 * math.sin(a0), z), (x + r0 * math.cos(a1), y + r0 * math.sin(a1), z), (x + r1 * math.cos(a1), y + r1 * math.sin(a1), z + h), (x + r1 * math.cos(a0), y + r1 * math.sin(a0), z + h)]
        c.quad(p, mat, normal=(math.cos((a0 + a1) / 2), math.sin((a0 + a1) / 2), 0))


def vapor(ctx, bocas, col):
    """Vapor das chaminés: nuvens volumétricas que sobem e se desfazem (geometry nodes, guiadas pelo tempo)."""
    mat = bpy.data.materials.new("vapor")
    nt = mat.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    vol = nt.nodes.new("ShaderNodeVolumePrincipled")
    vol.inputs["Color"].default_value = (0.95, 0.96, 0.97, 1)
    vol.inputs["Density"].default_value = 6.0
    # densidade mais fraca nas bordas
    tc = nt.nodes.new("ShaderNodeTexCoord")
    grad = nt.nodes.new("ShaderNodeTexGradient")
    grad.gradient_type = "SPHERICAL"
    nt.links.new(tc.outputs["Object"], grad.inputs[0])
    ruido = nt.nodes.new("ShaderNodeTexNoise")
    ruido.inputs["Scale"].default_value = 3.0
    nt.links.new(tc.outputs["Object"], ruido.inputs[0])
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    nt.links.new(grad.outputs[1], mul.inputs[0])
    nt.links.new(ruido.outputs[0], mul.inputs[1])
    mul2 = nt.nodes.new("ShaderNodeMath")
    mul2.operation = "MULTIPLY"
    mul2.inputs[1].default_value = 5.0
    nt.links.new(mul.outputs[0], mul2.inputs[0])
    # atributo "opacidade" vindo dos geometry nodes
    at = nt.nodes.new("ShaderNodeAttribute")
    at.attribute_type = "INSTANCER"
    at.attribute_name = "opacidade"
    mul3 = nt.nodes.new("ShaderNodeMath")
    mul3.operation = "MULTIPLY"
    nt.links.new(mul2.outputs[0], mul3.inputs[0])
    nt.links.new(at.outputs["Fac"], mul3.inputs[1])
    nt.links.new(mul3.outputs[0], vol.inputs["Density"])
    nt.links.new(vol.outputs[0], out.inputs["Volume"])
    # protótipo: esfera
    me = bpy.data.meshes.new("puf")
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.5)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    proto = util.objeto("vapor_proto", me, col)
    proto.hide_render = True
    proto.hide_viewport = True
    for i, b in enumerate(bocas):
        ng = gn_vapor(proto)
        o = util.objeto(f"vapor_{i}", bpy.data.meshes.new(f"vapor_{i}"), col, b)
        md = o.modifiers.new("vapor", "NODES")
        md.node_group = ng
        o["semente"] = i


def gn_vapor(proto):
    ng = bpy.data.node_groups.get("gn_vapor")
    if ng:
        return ng
    ng = bpy.data.node_groups.new("gn_vapor", "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    N = ng.nodes
    L = ng.links
    out = N.new("NodeGroupOutput")
    n_puf = 7
    pts = N.new("GeometryNodePoints")
    pts.inputs["Count"].default_value = n_puf
    idx = N.new("GeometryNodeInputIndex")
    tempo = N.new("GeometryNodeInputSceneTime")

    def math(op, a, b=None):
        nd = N.new("ShaderNodeMath")
        nd.operation = op
        for i, v in enumerate((a, b)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                nd.inputs[i].default_value = v
            else:
                L.new(v, nd.inputs[i])
        return nd.outputs[0]

    # fase de cada nuvem: 0 (sai da chaminé) → 1 (desfaz-se lá em cima)
    fase = math("FRACT", math("ADD", math("MULTIPLY", tempo.outputs["Seconds"], 0.16), math("DIVIDE", idx.outputs[0], float(n_puf))))
    x = math("MULTIPLY", math("SINE", math("ADD", math("MULTIPLY", fase, 5.0), idx.outputs[0])), 0.18)
    y = math("MULTIPLY", fase, 0.9)
    z = math("MULTIPLY", fase, 2.6)
    comb = N.new("ShaderNodeCombineXYZ")
    L.new(x, comb.inputs[0])
    L.new(y, comb.inputs[1])
    L.new(z, comb.inputs[2])
    L.new(comb.outputs[0], pts.inputs["Position"])
    oi = N.new("GeometryNodeObjectInfo")
    oi.inputs["Object"].default_value = proto
    inst = N.new("GeometryNodeInstanceOnPoints")
    L.new(pts.outputs[0], inst.inputs["Points"])
    L.new(oi.outputs["Geometry"], inst.inputs["Instance"])
    esc = math("ADD", math("MULTIPLY", fase, 1.3), 0.45)
    L.new(esc, inst.inputs["Scale"])
    # opacidade: entra depressa e desvanece
    op = math("MULTIPLY", math("MINIMUM", math("MULTIPLY", fase, 6.0), 1.0), math("SUBTRACT", 1.0, fase))
    store = N.new("GeometryNodeStoreNamedAttribute")
    store.data_type = "FLOAT"
    store.domain = "INSTANCE"
    store.inputs["Name"].default_value = "opacidade"
    L.new(inst.outputs[0], store.inputs["Geometry"])
    L.new(op, store.inputs["Value"])
    L.new(store.outputs[0], out.inputs[0])
    return ng


# ---------- Lugar 4: data center ----------


def data_center(ctx, m):
    cx, cz = centro(ctx, "lugar4")
    col = ctx.col("lugar4")
    azul = util.material("cor_data_center", cor(ctx, "lugar4"), rug=0.4, metal=0.3)
    c = Construtor()
    c.caixa((0, 0, 0.6), (4.0, 4.0, 1.2), 0, sem=("-z",))
    c.caixa((0, 0, 1.24), (4.1, 4.1, 0.08), 1, sem=("-z",))
    for dx in (-1.2, 0, 1.2):
        c.caixa((dx, 0.9, 1.28 + 0.16), (0.7, 0.7, 0.32), 2, sem=("-z",))
        cilindro(c, (dx, 0.9, 1.6), 0.24, 0.24, 0.02, 3, n=16)
    malha_obj("data_center", c, [m["betao"], azul, m["aluminio"], m["escuro"]], col, XZ(cx, cz))
    # painéis de LEDs (fachada sul), a piscar
    led = bpy.data.materials.new("leds_data_center")
    nt = led.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.02, 0.05, 0.1, 1)
    b.inputs["Emission Color"].default_value = util.hex_rgb("#4fd1ff")
    nos = util.Nos(nt)
    tc = nos.no("ShaderNodeTexCoord")
    vor = nos.no("ShaderNodeTexWhiteNoise", noise_dimensions="4D")
    sn = nos.no("ShaderNodeVectorMath", operation="SNAP")
    sn.inputs[1].default_value = (0.11, 0.11, 0.11)
    nos.liga(tc.outputs["Object"], sn.inputs[0])
    nos.liga(sn.outputs[0], vor.inputs["Vector"])
    tick = nos.no("ShaderNodeValue")
    tick.name = "tick"
    nos.liga(tick.outputs[0], vor.inputs["W"])
    on = nos.math("GREATER_THAN", vor.outputs[0], 0.35)
    ctl = util.controlo_no(nos)
    nos.liga(nos.math("MULTIPLY", on, nos.math("MULTIPLY_ADD", ctl.outputs["noite"], 3.0, 2.0)), b.inputs["Emission Strength"])
    fs = list(range(0, ctx.cena["totalFrames"], 6))
    util.animar(nt, 'nodes["tick"].outputs[0].default_value', fs, [f / 6 for f in fs], interp="CONSTANT")
    c2 = Construtor()
    for r in range(3):
        for k in range(6):
            c2.quad([(-1.55 + k * 0.62, -2.006, 0.25 + r * 0.3), (-1.55 + k * 0.62 + 0.45, -2.006, 0.25 + r * 0.3), (-1.55 + k * 0.62 + 0.45, -2.006, 0.25 + r * 0.3 + 0.14), (-1.55 + k * 0.62, -2.006, 0.25 + r * 0.3 + 0.14)], 0, normal=(0, -1, 0))
    malha_obj("leds", c2, [led], col, XZ(cx, cz))


# ---------- Lugar 5: mercado ----------


def mercado(ctx, m):
    cx, cz = centro(ctx, "lugar5")
    col = ctx.col("lugar5")
    cores = [bairro(ctx, "lugar5")["cor"], "#f2b56d", "#6dc3f2"]
    for i, dx in enumerate((-1.4, 0, 1.4)):
        c = Construtor()
        c.caixa((0, 0, 0.32), (1.1, 1.1, 0.64), 0, sem=("-z",))
        c.caixa((0, -0.56, 0.3), (0.9, 0.01, 0.4), 1)
        # toldo inclinado às riscas
        for k in range(6):
            x0 = -0.6 + k * 0.2
            c.quad([(x0, -0.55, 0.66), (x0 + 0.2, -0.55, 0.66), (x0 + 0.2, -0.95, 0.52), (x0, -0.95, 0.52)], 2 + (k % 2), normal=(0, -0.3, 1))
        mt = [m["branco"], util.material("montra", (0.05, 0.06, 0.07, 1), rug=0.05, metal=0.3, emissao=(1, 0.85, 0.6, 1), forca=0.4), util.material(f"toldo_{i}", util.hex_rgb(cores[i]), rug=0.7), m["branco"]]
        malha_obj(f"banca_{i}", c, mt, col, XZ(cx + dx, cz - 0.4))
    # painel LED de campanhas: muda de cor a cada 13 s
    c = Construtor()
    c.caixa((0, 0, 1.0), (0.1, 0.1, 2.0), 0)
    c.caixa((0, 0.02, 2.4), (2.8, 0.12, 1.2), 0)
    malha_obj("painel_poste", c, [m["aluminio"]], col, XZ(cx, cz + 1.1))
    painel = util.material("painel_led", (0.02, 0.02, 0.02, 1), rug=0.3, emissao=(1, 0.3, 0.3, 1), forca=3.0)
    c2 = Construtor()
    c2.quad([(-1.32, -0.045, 1.86), (1.32, -0.045, 1.86), (1.32, -0.045, 2.94), (-1.32, -0.045, 2.94)], 0, normal=(0, -1, 0))
    malha_obj("painel_led", c2, [painel], col, XZ(cx, cz + 1.1))
    import colorsys

    fps = ctx.cena["fps"]
    fs = list(range(0, ctx.cena["totalFrames"], round(fps * 13)))
    cores_f = [colorsys.hls_to_rgb((i * 0.17) % 1, 0.55, 0.7) for i in range(len(fs))]
    for k in range(3):
        util.animar(painel.node_tree, 'nodes["Principled BSDF"].inputs["Emission Color"].default_value', fs, [c_[k] for c_ in cores_f], index=k, interp="CONSTANT")


# ---------- Lugar 6: obra, portão, bandeiras, inauguração ----------


def obra(ctx, m):
    cena = ctx.cena
    ev = cena["eventos"]
    b = bairro(ctx, "lugar6")
    p = cena["planta"]
    S = p["espacamento"]
    cx, cz = b["centro"]
    w = b["cols"] * S + 0.6
    h = b["rows"] * S + 0.6
    col = ctx.col("lugar6")
    fps = cena["fps"]

    def entra(o, f0, f1, ease="back", eixo=2, de=0.0001):
        fs = list(range(f0, f1 + 1, 2))
        fn = util.ease_out_back if ease == "back" else util.ease_out_cubic
        vals = [max(0.0001, de + (1 - de) * fn(util.progresso(f, f0, f1))) for f in fs]
        util.animar(o, "scale", [0] + fs, [de] + vals, index=eixo)

    # laje das fundações (sobe do chão)
    c = Construtor()
    c.caixa((0, 0, -0.05), (w, h, 0.12), 0, sem=("-z",))
    laje = malha_obj("obra_laje", c, [util.material_pbr("obra_laje", "concrete_panels", escala=2.0, neve=True)], col, XZ(cx, cz))
    k0 = ev["obraInicio"]
    util.animar(laje, "location", [0, k0, k0 + 45], [-0.2, -0.2, 0.0], index=2, interp="BEZIER")

    # vedação de obra (painéis), desce na inauguração
    v0, v1 = ev["vedacaoSai"]
    vc = Construtor()
    cantos = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
    for i in range(4):
        (ax, ay), (bx, by) = cantos[i], cantos[(i + 1) % 4]
        L = math.hypot(bx - ax, by - ay)
        nseg = int(L / 0.9)
        for k in range(nseg):
            t0, t1 = k / nseg, (k + 1) / nseg
            x0, y0 = ax + (bx - ax) * t0, ay + (by - ay) * t0
            x1, y1 = ax + (bx - ax) * t1, ay + (by - ay) * t1
            # deixa uma abertura em frente ao portão (o lado virado para a estrada)
            if i == 0 and abs((x0 + x1) / 2) < 0.9:
                continue
            nrm = (-(by - ay), bx - ax, 0)
            vc.quad([(x0, y0, 0.02), (x1, y1, 0.02), (x1, y1, 0.32), (x0, y0, 0.32)], k % 2, normal=nrm)
            vc.quad([(x1, y1, 0.02), (x0, y0, 0.02), (x0, y0, 0.32), (x1, y1, 0.32)], k % 2, normal=(-nrm[0], -nrm[1], 0))
            vc.caixa((x0, y0, 0.17), (0.03, 0.03, 0.34), 2)
    # (com a escala -1 em y, o lado i == 0 fica virado para a estrada, onde está o portão)
    ved = malha_obj("obra_vedacao", vc, [m["laranja"], m["branco"], m["aluminio"]], col, XZ(cx, cz))
    ved.scale = (1, -1, 1)
    entra(ved, k0, k0 + 20, ease="cubic")
    util.animar(ved, "scale", [v0, v1], [1, 0.0001], index=2, interp="BEZIER")
    mostrar(ved, k0, v1)

    # grua torre: mastro treliçado e lança a rodar devagar
    g0, g1 = ev["gruaSai"]
    grua = util.objeto("grua", None, col, XZ(cx - w / 2 - 0.9, cz - h / 2 + 1))
    gc = Construtor()
    gc.caixa((0, 0, 3.6), (0.26, 0.26, 7.2), 0)
    mastro = malha_obj("grua_mastro", gc, [m["amarelo"]], col)
    mastro.parent = grua
    wf = mastro.modifiers.new("trelica", "WIREFRAME")
    wf.thickness = 0.025
    sub = mastro.modifiers.new("seg", "SUBSURF")
    mastro.modifiers.move(1, 0)
    sub.subdivision_type = "SIMPLE"
    sub.levels = 0
    sub.render_levels = 0
    # (a treliça vem da subdivisão simples + wireframe; para o mastro ter módulos, usa-se um cubo subdividido)
    mastro.modifiers.remove(sub)
    lanca_piv = util.objeto("grua_lanca", None, col)
    lanca_piv.parent = grua
    lanca_piv.location = (0, 0, 7.3)
    lc = Construtor()
    lc.caixa((2.6, 0, 0), (6.6, 0.22, 0.22), 0)
    lc.caixa((-1.3, 0, -0.08), (1.2, 0.5, 0.45), 1)
    lc.caixa((0, 0, 0.35), (0.4, 0.4, 0.7), 0)
    lc.caixa((4.6, 0, -1.4), (0.02, 0.02, 2.8), 2)
    lc.caixa((4.6, 0, -2.85), (0.4, 0.4, 0.16), 3)
    lanca = malha_obj("grua_lanca_malha", lc, [m["amarelo"], util.material("contrapeso", (0.3, 0.32, 0.34, 1), rug=0.7), m["escuro"], util.material("cor_obra", cor(ctx, "lugar6"), rug=0.5)], col)
    lanca.parent = lanca_piv
    treliça(mastro, 0.26, 7.2, m["amarelo"])
    fs = list(range(k0, g1 + 1, 3))
    util.animar(lanca_piv, "rotation_euler", fs, [-0.4 + math.sin(f / fps * 0.25) * 0.5 for f in fs], index=2)
    gi0, gi1 = k0 + 20, k0 + 55
    fs = list(range(gi0, gi1 + 1, 2))
    util.animar(grua, "scale", [0] + fs + [g0, g1], [0.0001] + [max(0.0001, util.ease_out_back(util.progresso(f, gi0, gi1))) for f in fs] + [1, 0.0001], index=2)
    mostrar(grua, gi0, g1)

    # portão com o nome do grupo: sobe do chão em julho
    portao(ctx, col)

    # bandeiras: uma por épico do lugar 6 com entregas (até 7)
    bandeiras(ctx, col, cx, cz, w, h)

    # holofotes da inauguração
    holofotes(ctx, col, cx, cz, w, h)


def treliça(obj, lado, altura, mat):
    """Substitui a caixa do mastro por uma treliça (barras nos cantos e diagonais)."""
    c = Construtor()
    e = 0.025
    for sx in (-1, 1):
        for sy in (-1, 1):
            c.caixa((sx * lado / 2, sy * lado / 2, altura / 2), (e, e, altura), 0)
    n = int(altura / lado)
    for k in range(n):
        z0 = k * lado
        for face in range(4):
            ang = face * math.pi / 2
            a = Vector((math.cos(ang), math.sin(ang), 0)) * lado / 2
            t = Vector((-math.sin(ang), math.cos(ang), 0))
            p0 = a - t * lado / 2 + Vector((0, 0, z0))
            p1 = a + t * lado / 2 + Vector((0, 0, z0 + lado))
            barra(c, p0, p1, e * 0.7, 0)
            c.caixa(tuple(a + Vector((0, 0, z0))), (e if abs(t.x) < 0.5 else lado, e if abs(t.y) < 0.5 else lado, e), 0)
    old = obj.data
    obj.data = c.malha("grua_trelica", [mat])
    bpy.data.meshes.remove(old)
    obj.modifiers.clear()


def barra(c, p0, p1, e, mat):
    d = p1 - p0
    L = d.length
    z = d.normalized()
    x = z.cross(Vector((0, 0, 1)) if abs(z.z) < 0.9 else Vector((1, 0, 0))).normalized()
    y = z.cross(x)
    meio = (p0 + p1) / 2
    # caixa_orientada usa (t, n, up=z global); aqui construímos à mão
    hx, hy, hz = e / 2, e / 2, L / 2
    P = lambda a, b, cc: meio + x * (a * hx) + y * (b * hy) + z * (cc * hz)
    for nn, pts in (
        (y, [P(-1, 1, -1), P(1, 1, -1), P(1, 1, 1), P(-1, 1, 1)]),
        (-y, [P(1, -1, -1), P(-1, -1, -1), P(-1, -1, 1), P(1, -1, 1)]),
        (x, [P(1, 1, -1), P(1, -1, -1), P(1, -1, 1), P(1, 1, 1)]),
        (-x, [P(-1, -1, -1), P(-1, 1, -1), P(-1, 1, 1), P(-1, -1, 1)]),
    ):
        c.quad(pts, mat, normal=nn)


def portao(ctx, col):
    """Portão da obra, virado para a estrada: dois pilares e uma verga da cor do grupo, com o nome curto do grupo
    dos dois lados (ou "ENTRADA", se o lugar 6 não tem grupo). Sobe do chão em eventos["portao"]."""
    ev = ctx.cena["eventos"]
    gx, gz = ctx.cena["planta"]["portaoObra"]
    b = bairro(ctx, "lugar6")
    c_obra = cor(ctx, "lugar6")
    verga = util.material("verga_portao", c_obra, rug=0.35, metal=0.2, emissao=c_obra, forca=0.3)
    pedra = util.material("pilar_portao", (0.86, 0.88, 0.86, 1), rug=0.5)
    c = Construtor()
    for sx in (-1, 1):
        c.caixa((sx * 0.7, 0, 0.62), (0.18, 0.18, 1.24), 0)
        c.caixa((sx * 0.7, 0, 1.27), (0.24, 0.24, 0.06), 0)
    c.caixa((0, 0, 1.42), (1.74, 0.22, 0.3), 1)
    piv = util.objeto("portao", None, col, XZ(gx, gz))
    o = malha_obj("portao_malha", c, [pedra, verga], col)
    o.parent = piv
    nome = letreiro(ctx, "lugar6") or "ENTRADA"
    escuras = clara(b["cor"])
    letras = util.material("letras_portao", (0.04, 0.05, 0.06, 1) if escuras else (1, 1, 1, 1), rug=0.3, emissao=None if escuras else (1, 1, 1, 1), forca=0 if escuras else 1.5)
    for lado in (-1, 1):
        me, _ = texto_largura(nome, 800, 0.17, 0.012, 1.5)
        me.transform(Matrix.Rotation(math.pi / 2, 4, "X"))
        if lado > 0:
            me.transform(Matrix.Rotation(math.pi, 4, "Z"))
        me.materials.append(letras)
        t = util.objeto(f"portao_nome_{lado}", me, col, (0, lado * 0.115, 1.345))
        t.parent = piv
    f0 = ev["portao"]
    fs = list(range(f0, f0 + 19))
    util.animar(piv, "location", [0] + fs, [-1.6] + [-1.6 + 1.6 * util.ease_out_back(util.progresso(f, f0, f0 + 18)) for f in fs], index=2)
    mostrar(piv, f0)
    nt = verga.node_tree
    util.animar(nt, 'nodes["Principled BSDF"].inputs["Emission Strength"].default_value', [f0, f0 + 10, f0 + 40], [0.3, 3.0, 0.3], interp="BEZIER")


def bandeiras(ctx, col, cx, cz, w, h):
    ev = ctx.cena["eventos"]
    epicos = ctx.cena["epicosObra"]
    spots = [
        (cx - w / 2 + 0.2, cz - h / 2 - 0.3),
        (cx - 2.2, cz - h / 2 - 0.3),
        (cx + 2.2, cz - h / 2 - 0.3),
        (cx + w / 2 - 0.2, cz - h / 2 - 0.3),
        (cx + w / 2 + 0.3, cz),
        (cx + w / 2 - 0.2, cz + h / 2 + 0.3),
        (cx - w / 2 + 0.2, cz + h / 2 + 0.3),
    ]
    hexcor = bairro(ctx, "lugar6")["cor"]
    verde = util.material("bandeira", util.hex_rgb(hexcor), rug=0.75, **{"Sheen Weight": 0.5})
    branco = util.material("letras_bandeira", (0.04, 0.05, 0.06, 1) if clara(hexcor) else (0.97, 0.97, 0.97, 1), rug=0.7)
    mastro = util.material("mastro", (0.85, 0.86, 0.88, 1), rug=0.3, metal=0.8)
    base = ev["bandeiras"]
    for i, ((fx, fz), nome) in enumerate(zip(spots, epicos)):
        piv = util.objeto(f"bandeira_{i}", None, col, XZ(fx, fz))
        c = Construtor()
        c.caixa((0, 0, 0.75), (0.035, 0.035, 1.5), 0)
        mo = malha_obj(f"mastro_{i}", c, [mastro], col)
        mo.parent = piv
        # pano subdividido (para ondular) com o nome do épico
        bm = bmesh.new()
        bmesh.ops.create_grid(bm, x_segments=16, y_segments=8, size=0.5)
        for v in bm.verts:
            v.co = Vector((v.co.x * 0.72 + 0.37, 0, v.co.y * 0.36 + 1.27))
        me = bpy.data.meshes.new(f"pano_{i}")
        bm.to_mesh(me)
        bm.free()
        tm = util.texto_malha(nome, util.fonte(700), tamanho=0.1, extrusao=0.0)
        largura = max(v.co.x for v in tm.vertices) - min(v.co.x for v in tm.vertices)
        k = min(1.0, 0.62 / max(largura, 0.01))
        tm.transform(Matrix.Scale(k, 4))
        tm.transform(Matrix.Rotation(math.pi / 2, 4, "X"))
        tm.transform(Matrix.Translation((0.37, -0.004, 1.24)))
        bm = bmesh.new()
        bm.from_mesh(me)
        for f in bm.faces:
            f.material_index = 0
        n_antes = len(bm.faces)
        bm.from_mesh(tm)
        for f in list(bm.faces)[n_antes:]:
            f.material_index = 1
        bm.to_mesh(me)
        bm.free()
        bpy.data.meshes.remove(tm)
        me.materials.append(verde)
        me.materials.append(branco)
        pano = util.objeto(f"pano_{i}", me, col)
        pano.parent = piv
        wv = pano.modifiers.new("vento", "WAVE")
        wv.use_normal = False
        wv.use_y = True
        wv.use_x = False
        wv.height = 0.04
        wv.width = 0.25
        wv.speed = 0.08
        wv.start_position_x = 0.0
        wv.falloff_radius = 0
        piv.rotation_euler[2] = 0.55
        f0 = base + i * 9
        fs = list(range(f0, f0 + 17))
        util.animar(piv, "scale", [0] + fs, [0.0001] + [max(0.0001, util.ease_out_back(util.progresso(f, f0, f0 + 16))) for f in fs], index=2)
        mostrar(piv, f0)


def material_feixe():
    """Feixe de holofote visível (como os cones do three.js): emissão aditiva que se desvanece ao longo do feixe
    e para as bordas. A força anima-se no valor "forca"."""
    m = bpy.data.materials.new("feixe_holofote")
    m.surface_render_method = "BLENDED"
    m.use_backface_culling = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    nos = util.Nos(nt)
    out = nos.no("ShaderNodeOutputMaterial")
    soma = nos.no("ShaderNodeAddShader")
    tr = nos.no("ShaderNodeBsdfTransparent")
    em = nos.no("ShaderNodeEmission")
    em.inputs["Color"].default_value = (0.85, 1.0, 0.92, 1)
    tc = nos.no("ShaderNodeTexCoord")
    sep = nos.no("ShaderNodeSeparateXYZ")
    nos.liga(tc.outputs["Object"], sep.inputs[0])
    ao_longo = nos.math("MULTIPLY_ADD", sep.outputs[2], 1 / FEIXE, 1.0, clamp_=True)
    lw = nos.no("ShaderNodeLayerWeight")
    centro_ = nos.math("POWER", nos.math("SUBTRACT", 1.0, lw.outputs["Facing"]), 3.0)
    forca = nos.no("ShaderNodeValue")
    forca.name = "forca"
    forca.outputs[0].default_value = 0.0
    nos.liga(nos.math("MULTIPLY", nos.math("MULTIPLY", ao_longo, centro_), forca.outputs[0]), em.inputs["Strength"])
    nos.liga(tr.outputs[0], soma.inputs[0])
    nos.liga(em.outputs[0], soma.inputs[1])
    nos.liga(soma.outputs[0], out.inputs["Surface"])
    return m


FEIXE = 16.0  # comprimento do feixe (m)


def holofotes(ctx, col, cx, cz, w, h):
    ev = ctx.cena["eventos"]
    fps = ctx.cena["fps"]
    i0, i1 = ev["inauguracao"]
    total = ctx.cena["totalFrames"]
    feixe = material_feixe()
    util.animar(feixe.node_tree, 'nodes["forca"].outputs[0].default_value', [0, i0, i1], [0, 0, 0.3], interp="BEZIER")
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=False, cap_tris=False, segments=24, radius1=1.35, radius2=0.08, depth=FEIXE)
    bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, -FEIXE / 2))
    cone = bpy.data.meshes.new("feixe")
    bm.to_mesh(cone)
    bm.free()
    cone.materials.append(feixe)
    for i, (lx, lz) in enumerate([(cx - w / 2 - 0.6, cz - h / 2 - 0.6), (cx + w / 2 + 0.6, cz - h / 2 - 0.6), (cx + w / 2 + 0.6, cz + h / 2 + 0.6), (cx - w / 2 - 0.6, cz + h / 2 + 0.6)]):
        ld = bpy.data.lights.new(f"holofote_{i}", "SPOT")
        ld.color = (0.85, 1.0, 0.92)
        ld.spot_size = math.radians(9)
        ld.spot_blend = 0.4
        ld.shadow_soft_size = 0.05
        ld.volume_factor = 12.0
        o = util.objeto(f"holofote_{i}", ld, col, XZ(lx, lz, 0.1))
        # o holofote aponta para o céu (um spot aponta para -z local; rodar π em x vira-o para cima),
        # inclinado para fora da obra, a varrer devagar
        fora_x = 1 if lx > cx else -1
        fora_y = 1 if -lz > -cz else -1
        fs = list(range(i0, total, 4))
        rx = [math.pi - fora_y * (0.22 + math.sin(f / fps * 0.9 + i * 1.7) * 0.18) for f in fs]
        ry = [fora_x * (0.2 + math.cos(f / fps * 0.7 + i) * 0.16) for f in fs]
        o.rotation_euler = (rx[0], ry[0], 0)
        util.animar(o, "rotation_euler", fs, rx, index=0)
        util.animar(o, "rotation_euler", fs, ry, index=1)
        util.animar(ld, "energy", [0, i0, i1], [0, 0, 2500], interp="BEZIER")
        f = util.objeto(f"feixe_{i}", cone, col)
        f.parent = o
        f.visible_shadow = False
        mostrar(f, i0)
    # volume para a luz dos holofotes se espalhar no ar (só a partir da inauguração)
    c = Construtor()
    c.caixa((0, 0, 9), (w + 18, h + 18, 18), 0)
    vol = bpy.data.materials.new("ar_holofotes")
    nt = vol.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    sc = nt.nodes.new("ShaderNodeVolumeScatter")
    sc.inputs["Density"].default_value = 0.003
    nt.links.new(sc.outputs[0], out.inputs["Volume"])
    o = malha_obj("ar_holofotes", c, [vol], col, XZ(cx, cz))
    util.animar(o, "hide_render", [0, i0], [1, 0], interp="CONSTANT")
    o.visible_shadow = False


# ---------- Placas dos lugares ----------


def placas(ctx, m):
    col = ctx.col("placas")
    ev = ctx.cena["eventos"]
    S = ctx.cena["planta"]["espacamento"]
    pedra = util.material_pbr("pedra_placa", "concrete_panels", escala=0.6)
    for b in ctx.cena["bairros"]:
        if not b["temGrupo"] or not b["nome"]:
            continue  # lugar sem grupo: sem placa
        sul = b["centro"][1] + ((b["rows"] - 1) * S) / 2
        x = b["centro"][0] + (-3.2 if b["id"] == "lugar2" else 3.2 if b["id"] == "lugar6" else 0)
        z = sul + 1.35
        cor = util.material(f"cor_{b['id']}", util.hex_rgb(b["cor"]), rug=0.4, metal=0.2)
        piv = util.objeto(f"placa_{b['id']}", None, col, XZ(x, z))
        piv.rotation_euler[2] = 0.55
        tm, largura = texto_largura(b["nome"], 800, 0.26, 0.025, 4.2)
        c = Construtor()
        L = largura + 0.4
        c.caixa((0, 0, 0.22), (L, 0.22, 0.44), 0, sem=("-z",))
        c.caixa((0, -0.112, 0.06), (L, 0.006, 0.05), 1)
        malha_obj(f"placa_base_{b['id']}", c, [pedra, cor], col).parent = piv
        tm.transform(Matrix.Rotation(math.pi / 2, 4, "X"))
        tm.materials.append(util.material("letras_placa", (0.95, 0.95, 0.95, 1), rug=0.35, metal=0.6))
        t = util.objeto(f"placa_txt_{b['id']}", tm, col, (0, -0.11, 0.13))
        t.parent = piv
        if b["id"] == "lugar6":
            f0, f1 = ev["placaObra"]
            fs = list(range(f0, f1 + 1))
            util.animar(piv, "scale", [0] + fs, [0.0001] + [max(0.0001, util.ease_out_back(util.progresso(f, f0, f1))) for f in fs], index=2)
            mostrar(piv, f0)


# ---------- Natal ----------


def natal(ctx):
    col = ctx.col("natal")
    nx, nz = ctx.cena["planta"]["natal"]
    pinheiro = ctx.vegetacao["pinheiro"]
    e = bpy.data.objects.new("pinheiro_natal", None)
    e.instance_type = "COLLECTION"
    e.instance_collection = pinheiro
    alvo = 4.6
    k = alvo / pinheiro["altura"]
    e.scale = (k, k, k)
    e.location = XZ(nx, nz)
    col.objects.link(e)
    n0, n1 = ctx.cena["eventos"]["natal"]
    total = ctx.cena["totalFrames"]
    cores = ["#ff4d5e", "#ffd25e", "#5ee3ff", "#9bff7a"]
    mats_l = [util.material(f"luz_natal_{i}", util.hex_rgb(c), rug=0.3, emissao=util.hex_rgb(c), forca=0) for i, c in enumerate(cores)]
    raio_base = pinheiro["largura"] * k / 2 * 0.85
    for i in range(48):
        nivel = i / 48
        ang = i * 2.4
        r = raio_base * (1 - nivel) * 0.95 + 0.1
        z = 0.5 + nivel * (alvo - 0.9)
        c = Construtor()
        c.caixa((0, 0, 0), (0.07, 0.07, 0.07), 0)
        o = malha_obj(f"luz_natal_{i}", c, [mats_l[i % 4]], col, XZ(nx + math.cos(ang) * r, nz + math.sin(ang) * r, z))
        sub = o.modifiers.new("redonda", "SUBSURF")
        sub.levels = sub.render_levels = 2
    # pisca: cada cor liga/desliga em fases diferentes
    for i, mt in enumerate(mats_l):
        fs, vs = [0, n0], [0, 0]
        for f in range(n0, total, 10):
            on = ((f // 10) + i) % 3 != 0
            fs.append(f)
            vs.append((8.0 if on else 1.0) * util.ease_out_cubic(util.progresso(f, n0, n1)))
        util.animar(mt.node_tree, 'nodes["Principled BSDF"].inputs["Emission Strength"].default_value', fs, vs, interp="CONSTANT")
    # estrela
    est = util.material("estrela", util.hex_rgb("#ffd25e"), emissao=util.hex_rgb("#ffd25e"), forca=0)
    c = Construtor()
    c.caixa((0, 0, 0), (0.3, 0.3, 0.3), 0)
    o = malha_obj("estrela", c, [est], col, XZ(nx, nz, alvo + 0.15))
    o.rotation_euler = (math.radians(45), math.radians(35), 0)
    util.animar(est.node_tree, 'nodes["Principled BSDF"].inputs["Emission Strength"].default_value', [0, n0, n1], [0, 0, 12], interp="BEZIER")
    luz = bpy.data.lights.new("luz_natal", "POINT")
    luz.color = (1, 0.75, 0.45)
    util.objeto("luz_natal", luz, col, XZ(nx, nz, 2.0))
    util.animar(luz, "energy", [0, n0, n1], [0, 0, 400], interp="BEZIER")


def construir(ctx):
    m = mats()
    torre(ctx, m)
    armazem(ctx, m)
    camioes(ctx, m)
    central(ctx, m)
    data_center(ctx, m)
    mercado(ctx, m)
    obra(ctx, m)
    placas(ctx, m)
    natal(ctx)
