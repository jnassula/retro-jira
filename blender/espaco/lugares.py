# Lugares por onde a nave passa: a Terra (abertura), o planeta-armazém do lugar 1 (janeiro)
# e a nebulosa do lugar 2 (fevereiro a maio, mais brilhante em abril), cada um na cor do seu grupo.
# Os planetas são esferas com shaders procedimentais; a nebulosa são bolhas de emissão aditiva.

import colorsys
import math
import random

import bmesh
import bpy
from mathutils import Euler, Vector

from rc import util
from rc.util import Nos

from . import mundo

R_TERRA = 1500.0
# cores de quando o lugar não tem grupo na configuração
DOURADO = util.hex_rgb("#D9A441")
VIOLETA = util.hex_rgb("#7C6CF2")


def esfera(nome, raio, col, seg=128):
    me = bpy.data.meshes.new(nome)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=raio)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    return util.objeto(nome, me, col)


def dir_sol(ctx, cena_id):
    c = next(x for x in ctx.cena["cenas"] if x["id"] == cena_id)
    _, m = ctx.rota.quadro((c["inicio"] + c["fim"]) // 2)
    return (m @ Vector(mundo.SOL_POR_CENA.get(cena_id, mundo.SOL_PADRAO)).normalized()).normalized()


def coords_unitarias(nos, raio):
    tc = nos.no("ShaderNodeTexCoord")
    vm = nos.no("ShaderNodeVectorMath", operation="SCALE")
    nos.liga(tc.outputs["Object"], vm.inputs[0])
    vm.inputs["Scale"].default_value = 1.0 / raio
    return vm.outputs["Vector"]


def iluminado(nos, p, sol, a=-0.15, b=0.25):
    """0 no lado da noite, 1 no lado do dia (normal da esfera · direção do sol)."""
    dp = nos.no("ShaderNodeVectorMath", operation="DOT_PRODUCT")
    nos.liga(p, dp.inputs[0])
    dp.inputs[1].default_value = sol
    mr = nos.no("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = a
    mr.inputs["From Max"].default_value = b
    nos.liga(dp.outputs["Value"], mr.inputs["Value"])
    return mr.outputs[0]


def aditivo(nome):
    m = bpy.data.materials.new(nome)
    m.surface_render_method = "BLENDED"
    m.use_backface_culling = True
    nt = m.node_tree
    nt.nodes.clear()
    nos = Nos(nt)
    out = nos.no("ShaderNodeOutputMaterial")
    add = nos.no("ShaderNodeAddShader")
    tr = nos.no("ShaderNodeBsdfTransparent")
    em = nos.no("ShaderNodeEmission")
    nos.liga(add.outputs[0], out.inputs["Surface"])
    nos.liga(tr.outputs[0], add.inputs[0])
    nos.liga(em.outputs[0], add.inputs[1])
    return m, nos, em


# ---------- Terra ----------


def terra(ctx):
    col = ctx.col("terra")
    p0, m0 = ctx.rota.quadro(0)
    centro = p0 + m0 @ Vector((0, 250, -(R_TERRA + 90)))
    sol_mundo = dir_sol(ctx, "abertura")
    # inclinada para a nave passar sobre latitudes médias (por cima do polo só se via a calota de gelo)
    rot = Euler((math.radians(-65), 0, math.radians(25)))
    sol = rot.to_matrix().inverted() @ sol_mundo

    m = bpy.data.materials.new("terra")
    nt = m.node_tree
    nos = Nos(nt)
    b = nt.nodes["Principled BSDF"]
    p = coords_unitarias(nos, R_TERRA)
    ru = nos.no("ShaderNodeTexNoise")
    ru.inputs["Scale"].default_value = 1.7
    ru.inputs["Detail"].default_value = 12.0
    ru.inputs["Roughness"].default_value = 0.58
    nos.liga(p, ru.inputs["Vector"])
    terra_m = nos.no("ShaderNodeMapRange")
    terra_m.inputs["From Min"].default_value = 0.505
    terra_m.inputs["From Max"].default_value = 0.53
    nos.liga(ru.outputs["Fac"], terra_m.inputs["Value"])
    solo = terra_m.outputs[0]
    ru2 = nos.no("ShaderNodeTexNoise")
    ru2.inputs["Scale"].default_value = 6.0
    ru2.inputs["Detail"].default_value = 8.0
    nos.liga(p, ru2.inputs["Vector"])
    cor_solo = nos.mix("RGBA", ru2.outputs["Fac"], (0.035, 0.07, 0.02, 1), (0.17, 0.12, 0.06, 1))
    sepz = nos.no("ShaderNodeSeparateXYZ")
    nos.liga(p, sepz.inputs[0])
    gelo = nos.math("GREATER_THAN", nos.math("ABSOLUTE", sepz.outputs["Z"]), 0.84)
    cor = nos.mix("RGBA", solo, (0.004, 0.016, 0.045, 1), cor_solo)
    cor = nos.mix("RGBA", gelo, cor, (0.75, 0.78, 0.82, 1))
    nos.liga(cor, b.inputs["Base Color"])
    nos.liga(nos.math("ADD", 0.42, nos.math("MULTIPLY", solo, 0.45)), b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = 0.3
    # luzes das cidades no lado da noite
    vor = nos.no("ShaderNodeTexVoronoi", feature="F1")
    vor.inputs["Scale"].default_value = 240.0
    nos.liga(p, vor.inputs["Vector"])
    pontos = nos.math("LESS_THAN", vor.outputs["Distance"], 0.09)
    noite = nos.math("SUBTRACT", 1.0, iluminado(nos, p, sol, -0.12, 0.08))
    cidades = nos.math("MULTIPLY", nos.math("MULTIPLY", pontos, solo), nos.math("MULTIPLY", noite, nos.math("SUBTRACT", 1.0, gelo)))
    b.inputs["Emission Color"].default_value = (1.0, 0.6, 0.26, 1)
    nos.liga(nos.math("MULTIPLY", cidades, 3.0), b.inputs["Emission Strength"])
    t = esfera("terra", R_TERRA, col, 192)
    t.data.materials.append(m)
    t.location = centro
    t.rotation_euler = rot

    # nuvens
    mn = bpy.data.materials.new("nuvens")
    mn.surface_render_method = "DITHERED"
    nt = mn.node_tree
    nos = Nos(nt)
    b = nt.nodes["Principled BSDF"]
    p = coords_unitarias(nos, R_TERRA + 8)
    ru = nos.no("ShaderNodeTexNoise")
    ru.inputs["Scale"].default_value = 3.4
    ru.inputs["Detail"].default_value = 14.0
    ru.inputs["Roughness"].default_value = 0.62
    ru.inputs["Distortion"].default_value = 0.6
    nos.liga(p, ru.inputs["Vector"])
    mr = nos.no("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 0.52
    mr.inputs["From Max"].default_value = 0.68
    nos.liga(ru.outputs["Fac"], mr.inputs["Value"])
    b.inputs["Base Color"].default_value = (0.9, 0.92, 0.95, 1)
    b.inputs["Roughness"].default_value = 0.9
    nos.liga(mr.outputs[0], b.inputs["Alpha"])
    n = esfera("nuvens", R_TERRA + 8, col, 192)
    n.data.materials.append(mn)
    n.location = centro
    n.rotation_euler = rot

    # atmosfera: brilho azul na borda iluminada, laranja junto ao terminador
    ma, nos, em = aditivo("atmosfera")
    ma.use_backface_culling = False
    p = coords_unitarias(nos, R_TERRA + 60)
    lw = nos.no("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.08
    borda = nos.math("POWER", lw.outputs["Facing"], 3.0)
    dia = iluminado(nos, p, sol_mundo, -0.3, 0.35)
    terminador = nos.math("MULTIPLY", dia, nos.math("SUBTRACT", 1.0, iluminado(nos, p, sol_mundo, -0.05, 0.4)))
    cor = nos.mix("RGBA", terminador, (0.22, 0.48, 1.0, 1), (1.0, 0.5, 0.2, 1))
    nos.liga(cor, em.inputs["Color"])
    nos.liga(nos.math("MULTIPLY", nos.math("MULTIPLY", borda, dia), 5.0), em.inputs["Strength"])
    a = esfera("atmosfera", R_TERRA + 60, col, 128)
    a.data.materials.append(ma)
    a.location = centro
    # a Terra fica para trás: some no corte para fevereiro
    fev = next(c for c in ctx.cena["cenas"] if c["id"] == "m02")["inicio"]
    for o in (t, n, a):
        o.visible_shadow = False
        for f, v in ((0, False), (fev, True)):
            o.hide_render = v
            o.keyframe_insert("hide_render", frame=f)
    return t


# ---------- Planeta-armazém (lugar 1) ----------


def planeta_armazem(ctx):
    col = ctx.col("lugar1")
    rota = ctx.rota
    raio = 260.0
    centro = rota.no_caminho(rota.s_em("m01", 8.0), lateral=-820, cima=-120, frente=420)
    sol = dir_sol(ctx, "m01")
    cor_grupo = ctx.cor("lugar1", DOURADO)
    m = bpy.data.materials.new("lugar1_planeta")
    nt = m.node_tree
    nos = Nos(nt)
    b = nt.nodes["Principled BSDF"]
    p = coords_unitarias(nos, raio)
    ru = nos.no("ShaderNodeTexNoise")
    ru.inputs["Scale"].default_value = 3.0
    ru.inputs["Detail"].default_value = 10.0
    ru.inputs["Roughness"].default_value = 0.6
    nos.liga(p, ru.inputs["Vector"])
    # solo: a cor do grupo, escurecida (com o dourado por omissão dá um planeta de areia e ferrugem)
    escuro = tuple(0.25 * c for c in cor_grupo[:3]) + (1,)
    claro = tuple(0.85 * c for c in cor_grupo[:3]) + (1,)
    cor = nos.mix("RGBA", ru.outputs["Fac"], escuro, claro)
    nos.liga(cor, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.75
    b.inputs["Metallic"].default_value = 0.35
    bump = nos.no("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.4
    nos.liga(ru.outputs["Fac"], bump.inputs["Height"])
    nos.liga(bump.outputs[0], b.inputs["Normal"])
    # armazéns iluminados em grelha, mais visíveis no lado da noite
    vor = nos.no("ShaderNodeTexVoronoi", feature="F1")
    vor.inputs["Scale"].default_value = 90.0
    nos.liga(p, vor.inputs["Vector"])
    luzes = nos.math("LESS_THAN", vor.outputs["Distance"], 0.12)
    noite = nos.math("SUBTRACT", 1.0, iluminado(nos, p, sol, -0.1, 0.15))
    b.inputs["Emission Color"].default_value = util.misturar(cor_grupo, (1.0, 1.0, 1.0, 1), 0.45)
    nos.liga(nos.math("MULTIPLY", luzes, nos.math("ADD", 0.4, nos.math("MULTIPLY", noite, 4.0))), b.inputs["Emission Strength"])
    o = esfera("planeta_armazem", raio, col, 128)
    o.visible_shadow = False
    o.data.materials.append(m)
    o.location = centro
    o.rotation_euler = (0.3, 0.2, 0)
    util.animar(o, "rotation_euler", [0, ctx.cena["totalFrames"]], [0.0, 0.9], index=2)
    return o


# ---------- Nebulosa (lugar 2) ----------


def tons_nebulosa(cor):
    """Dois tons para o ruído da nebulosa: a cor do grupo, um pouco mais clara, e a vizinha no círculo das cores."""
    h, s, v = colorsys.rgb_to_hsv(*cor[:3])
    a = colorsys.hsv_to_rgb(h, min(s, 0.75), max(v, 0.6))
    b = colorsys.hsv_to_rgb((h + 0.1) % 1.0, min(s, 0.65), max(v, 0.6))
    return (*a, 1), (*b, 1)


def nebulosa(ctx):
    col = ctx.col("nebulosa")
    rota = ctx.rota
    m, nos, em = aditivo("nebulosa")
    m.use_backface_culling = False
    tc = nos.no("ShaderNodeTexCoord")
    ru = nos.no("ShaderNodeTexNoise", noise_dimensions="4D")
    ru.inputs["Scale"].default_value = 1.6
    ru.inputs["Detail"].default_value = 8.0
    ru.inputs["Roughness"].default_value = 0.62
    ru.inputs["Distortion"].default_value = 0.8
    nos.liga(tc.outputs["Generated"], ru.inputs["Vector"])
    sem = nos.no("ShaderNodeObjectInfo")
    nos.liga(nos.math("MULTIPLY", sem.outputs["Random"], 10.0), ru.inputs["W"])
    dens = nos.math("POWER", nos.math("MULTIPLY_ADD", ru.outputs["Fac"], 1.9, -0.55, clamp_=True), 2.2)
    lw = nos.no("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.5
    centro = nos.math("POWER", nos.math("SUBTRACT", 1.0, lw.outputs["Facing"]), 2.5)  # Facing é 0 de frente e 1 na borda
    tom_a, tom_b = tons_nebulosa(ctx.cor("lugar2", VIOLETA))
    cor = nos.mix("RGBA", ru.outputs["Color"], tom_a, tom_b)
    nos.liga(cor, em.inputs["Color"])
    val = nos.no("ShaderNodeValue")
    val.name = "brilho"
    val.outputs[0].default_value = 1.0
    nos.liga(nos.math("MULTIPLY", nos.math("MULTIPLY", dens, centro), nos.math("MULTIPLY", val.outputs[0], 0.55)), em.inputs["Strength"])

    r = random.Random(5)
    s0 = rota.s_em("m02", 0)
    s1 = rota.s_em("m05", 18)
    n = 22
    for i in range(n):
        s = s0 + (s1 - s0) * (i + r.random() * 0.6) / n
        lado = 1 if i % 4 else -1
        c = rota.no_caminho(s, lateral=lado * r.uniform(900, 1900), cima=r.uniform(-250, 380), frente=r.uniform(-200, 600))
        o = esfera(f"nebulosa_{i}", 1.0, col, 48)
        o.data.materials.append(m)
        k = r.uniform(380, 820)
        o.scale = (k * r.uniform(0.8, 1.5), k * r.uniform(0.8, 1.5), k * r.uniform(0.5, 0.9))
        o.rotation_euler = (r.uniform(0, 3), r.uniform(0, 3), r.uniform(0, 3))
        o.location = c
        o.visible_shadow = False
    # acende-se em fevereiro, brilha mais em abril e apaga-se no princípio de junho
    f = rota.frame
    frames = [0, f("m02", 0), f("m02", 4), f("m04", 0), f("m04", 4), f("m05", 4), f("m06", 2)]
    vals = [0.0, 0.0, 1.0, 1.0, 1.7, 1.15, 0.0]
    util.animar(m.node_tree, 'nodes["brilho"].outputs[0].default_value', frames, vals)


def construir(ctx):
    terra(ctx)
    planeta_armazem(ctx)
    nebulosa(ctx)
