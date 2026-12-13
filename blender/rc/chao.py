# Chão, estradas, passeios, praças dos bairros, árvores e candeeiros.

import math
import os
import random

import bpy

from . import util
from .util import XZ, Construtor

H_ESTRADA = 0.010
H_PASSEIO = 0.028
PASSEIO = 0.36


def materiais():
    def outono_neve_relva(nos, b, cor):
        ctl = util.controlo_no(nos)
        seca = nos.mix("RGBA", nos.math("MULTIPLY", ctl.outputs["outono"], 0.55), cor, (1.35, 0.95, 0.5, 1), blend="MULTIPLY")
        nos.liga(seca, b.inputs["Base Color"])

    return dict(
        # a textura aérea é de erva seca: puxa-se para verde, e o outono volta a secá-la
        relva=util.material_pbr("relva", "aerial_grass_rock", escala=6.0, tinta=(0.5, 0.78, 0.36, 1), tinta_forca=0.65,
                                coords="UV", neve=True, extra=outono_neve_relva, antitile=True, variacao=0.3),
        asfalto=util.material_pbr("asfalto", "aerial_asphalt_01", escala=2.5, neve=True, rug_mult=0.9, antitile=True, variacao=0.12),
        passeio=util.material_pbr("passeio", "square_concrete_pavers", escala=0.55, neve=True, variacao=0.1),
        praca=util.material_pbr("praca", "herringbone_pavement", escala=0.7, neve=True, antitile=True, variacao=0.15),
        lancil=util.material("lancil", (0.55, 0.55, 0.53, 1), rug=0.8),
        tinta=util.material("tinta_estrada", (0.85, 0.84, 0.8, 1), rug=0.6),
    )


def chao(ctx, m):
    c = Construtor()
    T = 300
    c.quad([(-T, -T, 0), (T, -T, 0), (T, T, 0), (-T, T, 0)], 0, uvs=[(-T, -T), (T, -T), (T, T), (-T, T)], normal=(0, 0, 1))
    me = c.malha("chao", [m["relva"]])
    util.objeto("chao", me, ctx.col("chao"))


def intervalos_cruzamento(estrada, estradas, margem):
    """Intervalos (ao longo da estrada) onde outra estrada a cruza."""
    x1, z1, x2, z2 = estrada
    vertical = x1 == x2
    out = []
    for o in estradas:
        if o == estrada:
            continue
        ox1, oz1, ox2, oz2 = o
        if vertical and oz1 == oz2 and min(ox1, ox2) - 0.01 <= x1 <= max(ox1, ox2) + 0.01 and min(z1, z2) - 0.01 <= oz1 <= max(z1, z2) + 0.01:
            out.append((oz1 - margem, oz1 + margem))
        if not vertical and ox1 == ox2 and min(oz1, oz2) - 0.01 <= z1 <= max(oz1, oz2) + 0.01 and min(x1, x2) - 0.01 <= ox1 <= max(x1, x2) + 0.01:
            out.append((ox1 - margem, ox1 + margem))
    return sorted(out)


def troços(a, b, buracos):
    """Partes de [a, b] fora dos buracos."""
    out = []
    cur = a
    for h0, h1 in buracos:
        if h1 <= cur or h0 >= b:
            continue
        if h0 > cur:
            out.append((cur, h0))
        cur = max(cur, h1)
    if cur < b:
        out.append((cur, b))
    return out


def estradas(ctx, m):
    p = ctx.cena["planta"]
    W = p["estradaLargura"]
    rs = p["estradas"]
    asf = Construtor()
    linhas = Construtor()
    passeios = Construtor()
    for i, r in enumerate(rs):
        x1, z1, x2, z2 = r
        vertical = x1 == x2
        a, b = (min(z1, z2), max(z1, z2)) if vertical else (min(x1, x2), max(x1, x2))
        h = H_ESTRADA + (0.002 if vertical else 0)
        fixo = x1 if vertical else z1

        def P(t, d, y):
            """ponto ao longo da estrada (t) e de lado (d)."""
            return XZ(fixo + d, t, y) if vertical else XZ(t, fixo + d, y)

        # asfalto (prolonga meia largura nas pontas)
        ini, fim = a - (W / 2 if True else 0), b + W / 2
        pts = [P(ini, -W / 2, h), P(fim, -W / 2, h), P(fim, W / 2, h), P(ini, W / 2, h)]
        asf.quad(pts, 0, uvs=[(p_.x, p_.y) for p_ in pts], normal=(0, 0, 1))

        cruz = intervalos_cruzamento(r, rs, W / 2 + PASSEIO + 0.05)
        # tracejado central
        for t0, t1 in troços(a + 0.4, b - 0.4, [(c0 - 0.6, c1 + 0.6) for c0, c1 in cruz]):
            n = int((t1 - t0) / 1.1)
            for k in range(n):
                tt = t0 + (k + 0.25) * (t1 - t0) / max(n, 1)
                q = [P(tt, -0.035, h + 0.001), P(tt + 0.55, -0.035, h + 0.001), P(tt + 0.55, 0.035, h + 0.001), P(tt, 0.035, h + 0.001)]
                linhas.quad(q, 0, normal=(0, 0, 1))
        # passadeiras junto a cada cruzamento
        for c0, c1 in cruz:
            for borda, sentido in ((c0, -1), (c1, 1)):
                if not (a < borda < b):
                    continue
                for k in range(7):
                    d = -W / 2 + 0.12 + k * (W - 0.24) / 6.5
                    t0 = borda + sentido * 0.08
                    t1 = borda + sentido * 0.45
                    t0, t1 = min(t0, t1), max(t0, t1)
                    q = [P(t0, d, h + 0.001), P(t1, d, h + 0.001), P(t1, d + 0.11, h + 0.001), P(t0, d + 0.11, h + 0.001)]
                    linhas.quad(q, 0, normal=(0, 0, 1))
        # passeios com lancil, dos dois lados, interrompidos nos cruzamentos
        for lado in (-1, 1):
            d0 = lado * W / 2
            d1 = lado * (W / 2 + PASSEIO)
            for t0, t1 in troços(a - W / 2, b + W / 2, cruz):
                lo, hi = sorted((d0, d1))
                topo = [P(t0, lo, H_PASSEIO), P(t1, lo, H_PASSEIO), P(t1, hi, H_PASSEIO), P(t0, hi, H_PASSEIO)]
                passeios.quad(topo, 0, uvs=[(p_.x, p_.y) for p_ in topo], normal=(0, 0, 1))
                # lancil (face virada para a estrada)
                face = [P(t0, d0, 0), P(t1, d0, 0), P(t1, d0, H_PASSEIO), P(t0, d0, H_PASSEIO)]
                passeios.quad(face, 1, normal=P(t0, 0, 0) - P(t0, d0, 0))
    col = ctx.col("estradas")
    util.objeto("asfalto", asf.malha("asfalto", [m["asfalto"]]), col)
    util.objeto("marcas", linhas.malha("marcas", [m["tinta"]]), col)
    util.objeto("passeios", passeios.malha("passeios", [m["passeio"], m["lancil"]]), col)


def pracas(ctx, m):
    """Cada bairro assenta numa praça pavimentada com lancil (a obra do lugar 6 só ganha laje em junho)."""
    p = ctx.cena["planta"]
    c = Construtor()
    meia = p["lote"] / 2
    for b in ctx.cena["bairros"]:
        if b["id"] == "lugar6":
            continue
        xs = [l[0] for l in b["lotes"]] + [b["centroBuraco"][0]]
        zs = [l[1] for l in b["lotes"]] + [b["centroBuraco"][1]]
        x0, x1 = min(xs) - meia - 0.55, max(xs) + meia + 0.55
        z0, z1 = min(zs) - meia - 0.55, max(zs) + meia + 0.55
        if b["id"] == "lugar2":
            z1 += 0.6  # praça em frente à porta da torre
        h = 0.022
        tl = [XZ(x0, z0, h), XZ(x1, z0, h), XZ(x1, z1, h), XZ(x0, z1, h)]
        c.quad(tl, 0, uvs=[(p_.x, p_.y) for p_ in tl], normal=(0, 0, 1))
        # lancil à volta
        cantos = [XZ(x0, z0), XZ(x1, z0), XZ(x1, z1), XZ(x0, z1)]
        meio = XZ((x0 + x1) / 2, (z0 + z1) / 2)
        for i in range(4):
            a, bb = cantos[i], cantos[(i + 1) % 4]
            c.quad([a, bb, (bb.x, bb.y, h), (a.x, a.y, h)], 1, normal=(a + bb) / 2 - meio)
        ctx.pracas[b["id"]] = (x0, x1, z0, z1)
    # Caminho da torre até à estrada, em frente ao portão da obra do lugar 6.
    x0, x1, z0, z1 = ctx.pracas["lugar2"]
    estrada_z = 9.0 - p["estradaLargura"] / 2 - PASSEIO
    h = 0.018
    cam = [XZ(-0.42, z1, h), XZ(0.42, z1, h), XZ(0.42, estrada_z, h), XZ(-0.42, estrada_z, h)]
    c.quad(cam, 0, uvs=[(p_.x, p_.y) for p_ in cam], normal=(0, 0, 1))
    util.objeto("pracas", c.malha("pracas", [m["praca"], m["lancil"]]), ctx.col("chao"))


# ---------- Vegetação ----------


def carregar_vegetacao():
    caminho = os.path.join(util.ASSETS, "cache", "vegetacao.blend")
    with bpy.data.libraries.load(caminho, link=False) as (src, dst):
        dst.collections = list(src.collections)
    cols = {c.name: c for c in dst.collections}
    for c in cols.values():
        for o in c.all_objects:
            for slot in o.material_slots:
                m = slot.material
                if m and not m.get("estacoes"):
                    # folhas com transparência "dithered": mais rápida que "blended" e sem erros de ordenação
                    if m.surface_render_method == "BLENDED":
                        m.surface_render_method = "DITHERED"
                    estacoes(m, folhas="folhas" in o.name, perene=c.name == "pinheiro")
    return cols


def estacoes(mat, folhas, perene):
    """Folhas: caem no inverno, rebentam na primavera, ficam laranja no outono. Neve nas copas."""
    mat["estacoes"] = True
    nt = mat.node_tree
    b = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if b is None:
        return
    nos = util.Nos(nt)
    ctl = util.controlo_no(nos)
    oi = nos.no("ShaderNodeObjectInfo")
    cor_link = next((l for l in nt.links if l.to_socket == b.inputs["Base Color"]), None)
    cor = cor_link.from_socket if cor_link else b.inputs["Base Color"].default_value[:]
    if folhas and not perene:
        # outono: cada árvore muda de cor com o seu ritmo
        ritmo = nos.math("MULTIPLY_ADD", oi.outputs["Random"], 0.5, 0.6)
        out = nos.math("MULTIPLY", ctl.outputs["outono"], ritmo, clamp_=True)
        tom = nos.mix("RGBA", oi.outputs["Random"], (0.75, 0.28, 0.04, 1), (0.85, 0.55, 0.08, 1))
        cor = nos.mix("RGBA", out, cor, nos.mix("RGBA", 0.65, cor, tom, blend="OVERLAY"))
        # inverno: folhas caem (neve) e no fim do outono rareiam (folhas a cair)
        geo = nos.no("ShaderNodeTexCoord")
        ruido = nos.no("ShaderNodeTexNoise")
        ruido.inputs["Scale"].default_value = 3.0
        nos.liga(geo.outputs["Object"], ruido.inputs["Vector"])
        nu = nos.math("MAXIMUM", nos.math("MULTIPLY", ctl.outputs["neve"], 1.15), nos.math("MULTIPLY", ctl.outputs["folhas"], 0.35))
        fica = nos.math("GREATER_THAN", ruido.outputs[0], nos.math("MULTIPLY_ADD", nu, 0.9, 0.08))
        a_link = next((l for l in nt.links if l.to_socket == b.inputs["Alpha"]), None)
        a = a_link.from_socket if a_link else 1.0
        nos.liga(nos.math("MULTIPLY", a, fica), b.inputs["Alpha"])
    # neve por cima (madeira e pinheiros)
    if not folhas or perene:
        geo = nos.no("ShaderNodeNewGeometry")
        sep = nos.no("ShaderNodeSeparateXYZ")
        nos.liga(geo.outputs["Normal"], sep.inputs[0])
        f = nos.math("MULTIPLY", nos.math("GREATER_THAN", sep.outputs[2], 0.45), ctl.outputs["neve"])
        cor = nos.mix("RGBA", nos.math("MULTIPLY", f, 0.85), cor, (0.85, 0.88, 0.92, 1))
    if not isinstance(cor, tuple):
        nos.liga(cor, b.inputs["Base Color"])


def arvores(ctx):
    cols = carregar_vegetacao()
    ctx.vegetacao = cols
    col = ctx.col("arvores")
    variantes = ["arvore_a", "arvore_b", "arvore_c", "arvore_d"]
    for i, (x, z, s, v) in enumerate(ctx.cena["arvores"]):
        nome = variantes[int(v * 997) % len(variantes)]
        c = cols[nome]
        alvo = 0.9 + s * 0.85  # 1,5 a 2,1 m de maquete (12 a 17 m reais)
        e = bpy.data.objects.new(f"arvore_{i:03d}", None)
        e.instance_type = "COLLECTION"
        e.instance_collection = c
        k = alvo / c["altura"]
        e.scale = (k, k, k)
        e.rotation_euler[2] = v * 6.28 * 7
        e.location = XZ(x, z)
        col.objects.link(e)
    # Arbustos junto às praças dos bairros.
    rng = random.Random(3)
    arbustos = ["arbusto_b", "arbusto_b", "arbusto_c"]
    for bid, (x0, x1, z0, z1) in ctx.pracas.items():
        for lado in range(4):
            n = 5
            for k in range(n):
                t = (k + 0.5 + rng.uniform(-0.3, 0.3)) / n
                if lado == 0:
                    x, z = x0 + (x1 - x0) * t, z0 - 0.4
                elif lado == 1:
                    x, z = x0 + (x1 - x0) * t, z1 + 0.4
                elif lado == 2:
                    x, z = x0 - 0.4, z0 + (z1 - z0) * t
                else:
                    x, z = x1 + 0.4, z0 + (z1 - z0) * t
                if bid == "lugar2" and lado == 1 and abs(x) < 1.2:
                    continue  # caminho da torre
                c = cols[rng.choice(arbustos)]
                e = bpy.data.objects.new(f"arbusto_{bid}_{lado}_{k}", None)
                e.instance_type = "COLLECTION"
                e.instance_collection = c
                kk = rng.uniform(0.22, 0.32) / c["altura"]
                e.scale = (kk, kk, kk)
                e.rotation_euler[2] = rng.uniform(0, 6.28)
                e.location = XZ(x, z)
                col.objects.link(e)


# ---------- Candeeiros ----------


def candeeiros(ctx):
    p = ctx.cena["planta"]
    W = p["estradaLargura"]
    caminho = os.path.join(util.ASSETS, "modelos", "street_lamp_01")
    gltf = next(f for f in os.listdir(caminho) if f.endswith(".gltf"))
    antes = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(caminho, gltf))
    novos = [o for o in bpy.data.objects if o not in antes]
    proto = bpy.data.collections.new("proto_candeeiro")
    for o in novos:
        for c in o.users_collection:
            c.objects.unlink(o)
        proto.objects.link(o)
        for s in o.material_slots:
            if s.material and "bulb" in s.material.name.lower():
                lampada(s.material)
    altura = max((o.matrix_world @ v.co).z for o in novos if o.type == "MESH" for v in o.data.vertices)
    k = 0.62 / altura
    col = ctx.col("candeeiros")
    luzes = ctx.col("luzes_rua")
    n = 0
    for r in p["estradas"]:
        x1, z1, x2, z2 = r
        vertical = x1 == x2
        a, b = (min(z1, z2), max(z1, z2)) if vertical else (min(x1, x2), max(x1, x2))
        cruz = intervalos_cruzamento(r, p["estradas"], W / 2 + 0.9)
        for lado in (-1, 1):
            t = a + 1.5 + (0 if lado < 0 else 2.3)
            while t < b - 1.0:
                if not any(c0 <= t <= c1 for c0, c1 in cruz):
                    d = lado * (W / 2 + 0.18)
                    x, z = (x1 + d, t) if vertical else (t, z1 + d)
                    # avenida livre entre a torre e o portão da obra (x ≈ 0)
                    if not (abs(x) < 1.0 and 8 < z < 10.5):
                        e = bpy.data.objects.new(f"candeeiro_{n:03d}", None)
                        e.instance_type = "COLLECTION"
                        e.instance_collection = proto
                        e.scale = (k, k, k)
                        # braço virado para a estrada
                        ang = (math.pi if lado > 0 else 0) + (math.pi / 2 if not vertical else 0)
                        e.rotation_euler[2] = ang
                        e.location = XZ(x, z)
                        col.objects.link(e)
                        if n % 2 == 0:
                            ld = bpy.data.lights.new(f"luz_rua_{n}", "POINT")
                            ld.energy = 0
                            ld.color = (1.0, 0.78, 0.5)
                            ld.shadow_soft_size = 0.05
                            ld.use_shadow = False
                            util.objeto(f"luz_rua_{n}", ld, luzes, XZ(x - d * 0.35 if vertical else x, z if vertical else z - d * 0.35, 0.58))
                            ctx.luzes_noite.append((ld, 2.2))
                        n += 1
                t += 4.6
    ctx.n_candeeiros = n


def lampada(mat):
    """A lâmpada acende-se à noite."""
    nt = mat.node_tree
    b = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if b is None:
        return
    nos = util.Nos(nt)
    ctl = util.controlo_no(nos)
    b.inputs["Emission Color"].default_value = (1.0, 0.75, 0.45, 1)
    nos.liga(nos.math("MULTIPLY", ctl.outputs["noite"], 40.0), b.inputs["Emission Strength"])


def construir(ctx):
    m = materiais()
    chao(ctx, m)
    estradas(ctx, m)
    pracas(ctx, m)
    arvores(ctx)
    candeeiros(ctx)
