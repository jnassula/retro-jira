# A nave da equipa: casco liso com painéis, asas em flecha, três motores com chama, cabine de vidro
# e uma fila de vigias de cada lado. Medidas em metros, no referencial da nave: +y frente, +x direita, +z cima.
# Comprimento: ~42 m.

import math
import random

import bmesh
import bpy
from mathutils import Matrix, Vector

from rc import util
from rc.util import Nos

EXP = 2.4  # superelipse da secção do casco
# (y, meia-largura, meia-altura, centro z)
PERFIL = [
    (-19.0, 4.7, 3.0, 0.2),
    (-17.0, 5.7, 3.6, 0.1),
    (-12.0, 6.6, 4.1, 0.0),
    (-5.0, 7.1, 4.5, 0.0),
    (2.0, 6.9, 4.3, 0.15),
    (8.0, 5.9, 3.7, 0.3),
    (13.0, 4.3, 2.8, 0.25),
    (16.5, 2.8, 1.9, 0.1),
    (19.0, 1.4, 1.0, -0.05),
    (20.6, 0.4, 0.32, -0.1),
    (21.1, 0.02, 0.02, -0.1),
]

VIGIAS_Z = 1.7
VIGIAS_Y = [-12.4 + 2.55 * i for i in range(10)]
LARANJA = util.hex_rgb("#FF5B3A")  # faixa ao longo do flanco

def seccao(y):
    """Meia-largura, meia-altura e centro z do casco em y (Catmull-Rom pelo perfil)."""
    ys = [p[0] for p in PERFIL]
    if y <= ys[0]:
        return PERFIL[0][1:]
    if y >= ys[-1]:
        return PERFIL[-1][1:]
    i = max(k for k in range(len(ys) - 1) if ys[k] <= y)
    p0 = PERFIL[max(i - 1, 0)]
    p1, p2 = PERFIL[i], PERFIL[i + 1]
    p3 = PERFIL[min(i + 2, len(PERFIL) - 1)]
    t = (y - p1[0]) / (p2[0] - p1[0])
    out = []
    for k in (1, 2, 3):
        a, b, c, d = p0[k], p1[k], p2[k], p3[k]
        v = 0.5 * ((2 * b) + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (-a + 3 * b - 3 * c + d) * t ** 3)
        out.append(max(v, 0.0))
    return out


def superficie(y, z, lado=1):
    """Ponto do casco à altura z, em y, do lado lado (+1 direita, -1 esquerda), e a normal aproximada."""
    w, h, c = seccao(y)
    u = min(abs((z - c) / h), 0.999)
    x = w * (1 - u ** EXP) ** (1 / EXP)
    gx = EXP * (x / w) ** (EXP - 1) / w
    gz = EXP * u ** (EXP - 1) / h * (1 if z >= c else -1)
    n = Vector((gx * lado, 0.0, gz)).normalized()
    return Vector((x * lado, y, z)), n


# ---------- Materiais ----------


def mat_casco():
    m = bpy.data.materials.new("casco")
    nt = m.node_tree
    nos = Nos(nt)
    b = nt.nodes["Principled BSDF"]
    tc = nos.no("ShaderNodeTexCoord")
    obj = tc.outputs["Object"]
    # painéis retangulares de 3 m x 1,4 m: textura de tijolo em (y, z) nos flancos e (y, x) em cima e em baixo
    sepo = nos.no("ShaderNodeSeparateXYZ")
    nos.liga(obj, sepo.inputs[0])
    geo = nos.no("ShaderNodeNewGeometry")
    sepn = nos.no("ShaderNodeSeparateXYZ")
    nos.liga(geo.outputs["Normal"], sepn.inputs[0])
    paineis = []
    for eixo in ("Z", "X"):
        cv = nos.no("ShaderNodeCombineXYZ")
        nos.liga(sepo.outputs["Y"], cv.inputs["X"])
        nos.liga(sepo.outputs[eixo], cv.inputs["Y"])
        br = nos.no("ShaderNodeTexBrick")
        br.offset = 0.5
        br.inputs["Scale"].default_value = 1.0
        br.inputs["Mortar Size"].default_value = 0.025
        br.inputs["Mortar Smooth"].default_value = 0.2
        br.inputs["Bias"].default_value = 0.0
        br.inputs["Brick Width"].default_value = 3.0
        br.inputs["Row Height"].default_value = 1.4
        br.inputs["Color1"].default_value = (0.2, 0.2, 0.2, 1)
        br.inputs["Color2"].default_value = (0.8, 0.8, 0.8, 1)
        nos.liga(cv.outputs["Vector"], br.inputs["Vector"])
        paineis.append(br)
    topo = nos.math("GREATER_THAN", nos.math("ABSOLUTE", sepn.outputs["Z"]), 0.72)
    junta = nos.mix("FLOAT", topo, paineis[0].outputs["Fac"], paineis[1].outputs["Fac"])
    tom = nos.mix("RGBA", topo, paineis[0].outputs["Color"], paineis[1].outputs["Color"])
    sep = nos.no("ShaderNodeSeparateColor")
    nos.liga(tom, sep.inputs[0])
    ru = nos.no("ShaderNodeTexNoise")
    ru.inputs["Scale"].default_value = 1.6
    ru.inputs["Detail"].default_value = 6
    nos.liga(obj, ru.inputs["Vector"])
    # faixa laranja ao longo do flanco e barriga escura (placas térmicas)
    sepz = nos.no("ShaderNodeSeparateXYZ")
    nos.liga(obj, sepz.inputs[0])
    z = sepz.outputs["Z"]
    faixa = nos.math("MULTIPLY", nos.math("GREATER_THAN", z, -0.55), nos.math("LESS_THAN", z, -0.05))
    barriga = nos.math("LESS_THAN", z, -2.6)
    base = nos.mix("RGBA", nos.math("MULTIPLY", sep.outputs[0], 0.35), (0.6, 0.62, 0.64, 1), (0.5, 0.52, 0.55, 1))
    base = nos.mix("RGBA", faixa, base, LARANJA)
    base = nos.mix("RGBA", barriga, base, (0.06, 0.065, 0.07, 1))
    base = nos.mix("RGBA", junta, base, (0.12, 0.12, 0.13, 1))
    nos.liga(base, b.inputs["Base Color"])
    rug = nos.math("ADD", 0.26, nos.math("ADD", nos.math("MULTIPLY", sep.outputs[1], 0.14), nos.math("MULTIPLY", ru.outputs["Fac"], 0.12)))
    rug = nos.math("ADD", rug, nos.math("MULTIPLY", barriga, 0.3))
    nos.liga(rug, b.inputs["Roughness"])
    met = nos.math("SUBTRACT", 0.55, nos.math("ADD", nos.math("MULTIPLY", faixa, 0.45), nos.math("MULTIPLY", barriga, 0.4)))
    nos.liga(met, b.inputs["Metallic"])
    bump = nos.no("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.25
    bump.inputs["Distance"].default_value = 0.02
    nos.liga(nos.math("SUBTRACT", 1.0, junta), bump.inputs["Height"])
    nos.liga(bump.outputs[0], b.inputs["Normal"])
    return m


def mat_emissao(nome, cor, forca):
    m = bpy.data.materials.new(nome)
    nt = m.node_tree
    nt.nodes.clear()
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*cor[:3], 1)
    em.inputs["Strength"].default_value = forca
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(em.outputs[0], o.inputs["Surface"])
    return m


def mat_bocal(nome):
    """Fundo do bocal: núcleo azul-branco que escurece para o aro, para não parecer um farol."""
    m = bpy.data.materials.new(nome)
    nt = m.node_tree
    nt.nodes.clear()
    nos = Nos(nt)
    out = nos.no("ShaderNodeOutputMaterial")
    em = nos.no("ShaderNodeEmission")
    nos.liga(em.outputs[0], out.inputs["Surface"])
    tc = nos.no("ShaderNodeTexCoord")
    d = nos.no("ShaderNodeVectorMath", operation="DISTANCE")
    nos.liga(tc.outputs["Object"], d.inputs[0])  # o disco tem raio 1 na malha e é escalado no objeto
    d.inputs[1].default_value = (0.0, 0.0, 0.0)
    r = nos.math("MINIMUM", d.outputs["Value"], 1.0)
    nucleo = nos.math("POWER", nos.math("SUBTRACT", 1.0, r), 2.0)
    nos.liga(nos.math("MULTIPLY_ADD", nucleo, 3.5, 0.15), em.inputs["Strength"])
    nos.liga(nos.mix("RGBA", nucleo, (0.08, 0.18, 0.9, 1), (0.75, 0.88, 1.0, 1)), em.inputs["Color"])
    return m


def mat_chama(nome):
    """Chama dos motores: emissão aditiva, mais forte junto ao bocal, a desaparecer para trás."""
    m = bpy.data.materials.new(nome)
    m.surface_render_method = "BLENDED"
    m.use_backface_culling = False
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
    tc = nos.no("ShaderNodeTexCoord")
    sep = nos.no("ShaderNodeSeparateXYZ")
    nos.liga(tc.outputs["Generated"], sep.inputs[0])
    # Generated y: 1 no bocal, 0 na ponta da chama (o cone aponta para -y)
    lw = nos.no("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.35
    face = nos.math("POWER", nos.math("SUBTRACT", 1.0, lw.outputs["Facing"]), 1.5)
    ao_longo = nos.math("SUBTRACT", 1.0, sep.outputs["Y"], clamp_=True)
    queda = nos.math("POWER", sep.outputs["Y"], 2.2)
    ru = nos.no("ShaderNodeTexNoise")
    ru.inputs["Scale"].default_value = 3.0
    ru.inputs["Detail"].default_value = 3.0
    nos.liga(tc.outputs["Object"], ru.inputs["Vector"])
    tremor = nos.math("MULTIPLY_ADD", ru.outputs["Fac"], 0.8, 0.6)
    val = nos.no("ShaderNodeValue")
    val.name = "intensidade"
    val.outputs[0].default_value = 1.0
    forca = nos.math("MULTIPLY", nos.math("MULTIPLY", nos.math("MULTIPLY", face, queda), tremor), nos.math("MULTIPLY", val.outputs[0], 3.2))
    nos.liga(forca, em.inputs["Strength"])
    cor = nos.mix("RGBA", ao_longo, (0.5, 0.7, 1.0, 1), (0.15, 0.3, 1.0, 1))
    nos.liga(cor, em.inputs["Color"])
    return m


# ---------- Malhas ----------


def malha(nome, bm, mats, col, pai=None, liso=True):
    me = bpy.data.meshes.new(nome)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = liso
    for m in mats:
        me.materials.append(m)
    o = util.objeto(nome, me, col)
    if pai:
        o.parent = pai
    return o


def casco(col, pai, mat):
    bm = bmesh.new()
    anel = 72
    n_sec = 70
    y0, y1 = PERFIL[0][0], PERFIL[-1][0]
    aneis = []
    for i in range(n_sec + 1):
        # mais secções perto do nariz
        t = i / n_sec
        y = y0 + (y1 - y0) * (1 - (1 - t) ** 1.35)
        w, h, c = seccao(y)
        vs = []
        for k in range(anel):
            a = 2 * math.pi * k / anel
            ca, sa = math.cos(a), math.sin(a)
            x = w * math.copysign(abs(ca) ** (2 / EXP), ca)
            z = c + h * math.copysign(abs(sa) ** (2 / EXP), sa)
            vs.append(bm.verts.new((x, y, z)))
        aneis.append(vs)
    for i in range(n_sec):
        for k in range(anel):
            a, b = aneis[i][k], aneis[i][(k + 1) % anel]
            c_, d = aneis[i + 1][(k + 1) % anel], aneis[i + 1][k]
            bm.faces.new((a, b, c_, d))
    # tampa de trás (placa dos motores) e ponta do nariz
    bm.faces.new(list(reversed(aneis[0])))
    bm.faces.new(aneis[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return malha("casco", bm, [mat], col, pai)


def vigias(col, pai):
    """Vigias redondas dos dois lados, umas acesas (luz quente) e outras apagadas."""
    aro = util.material("vigia_aro", (0.55, 0.56, 0.58, 1), rug=0.3, metal=1.0)
    quente = mat_emissao("vigia", (1.0, 0.66, 0.36), 5.0)
    escura = util.material("vigia_apagada", (0.01, 0.012, 0.015, 1), rug=0.05, **{"Coat Weight": 1.0})
    rnd = random.Random(7)
    for lado in (1, -1):
        for i, y in enumerate(VIGIAS_Y):
            p, n = superficie(y, VIGIAS_Z, lado)
            acesa = rnd.random() < 0.7
            bm = bmesh.new()
            bmesh.ops.create_circle(bm, cap_ends=True, radius=0.42, segments=28)
            vidro = malha(f"vigia_{lado}_{i}", bm, [quente if acesa else escura], col, pai)
            bm = bmesh.new()
            bmesh.ops.create_circle(bm, cap_ends=False, radius=0.52, segments=28)
            # aro: anel achatado
            geom = bmesh.ops.extrude_edge_only(bm, edges=bm.edges[:])
            novos = [g for g in geom["geom"] if isinstance(g, bmesh.types.BMVert)]
            for vv in novos:
                vv.co *= 0.78
                vv.co.z = -0.04
            anel = malha(f"vigia_aro_{lado}_{i}", bm, [aro], col, pai)
            rot = n.to_track_quat("Z", "Y").to_matrix().to_4x4()
            for o, off in ((vidro, 0.035), (anel, 0.05)):
                o.matrix_parent_inverse = Matrix.Identity(4)
                o.matrix_basis = Matrix.Translation(p + n * off) @ rot


def prisma(nome, contorno, z0, z1, col, pai, mat, chanfro=0.12):
    """Peça plana (asa, barbatana) a partir de um contorno 2D (x, y), entre z0 e z1, com arestas boleadas."""
    bm = bmesh.new()
    baixo = [bm.verts.new((x, y, z0)) for x, y in contorno]
    cima = [bm.verts.new((x, y, z1)) for x, y in contorno]
    bm.faces.new(list(reversed(baixo)))
    bm.faces.new(cima)
    n = len(contorno)
    for i in range(n):
        bm.faces.new((baixo[i], baixo[(i + 1) % n], cima[(i + 1) % n], cima[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=chanfro, segments=3, affect="EDGES", profile=0.5)
    return malha(nome, bm, [mat], col, pai)


def asas(col, pai, mat):
    objs = []
    for lado in (1, -1):
        c = [(5.0, -4.5), (5.0, -15.0), (17.5, -18.6), (18.6, -17.6), (17.8, -14.6)]
        c = [(x * lado, y) for x, y in c]
        if lado < 0:
            c = list(reversed(c))
        a = prisma(f"asa_{lado}", c, -0.95, -0.35, col, pai, mat)
        a.rotation_euler = (0, math.radians(-6 * lado), 0)
        objs.append(a)
    # barbatana dorsal
    c = [(-0.25, -6.0), (0.25, -6.0), (0.25, -18.5), (-0.25, -18.5)]
    bm = bmesh.new()
    perfil = [(0, -6.5, 3.6), (0, -18.8, 3.3), (0, -19.6, 7.6), (0, -16.8, 7.6)]
    lado_a = [bm.verts.new((-0.22, y, z)) for _, y, z in perfil]
    lado_b = [bm.verts.new((0.22, y, z)) for _, y, z in perfil]
    bm.faces.new(lado_a)
    bm.faces.new(list(reversed(lado_b)))
    for i in range(4):
        bm.faces.new((lado_a[i], lado_b[i], lado_b[(i + 1) % 4], lado_a[(i + 1) % 4]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.1, segments=3, affect="EDGES", profile=0.5)
    objs.append(malha("barbatana", bm, [mat], col, pai))
    return objs


def motores(col, pai):
    metal = util.material("motor_metal", (0.12, 0.12, 0.13, 1), rug=0.35, metal=1.0)
    bocal = mat_bocal("motor_bocal")
    chama = mat_chama("chama")
    chamas = []
    for nome, x, z, r in (("centro", 0.0, 0.2, 2.1), ("esq", -4.3, -0.7, 1.5), ("dir", 4.3, -0.7, 1.5)):
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=False, cap_tris=False, segments=40, radius1=r, radius2=r * 1.12, depth=3.6)
        bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(90), 3, "X"))
        bmesh.ops.translate(bm, verts=bm.verts, vec=(0, -1.8, 0))
        mo = malha(f"motor_{nome}", bm, [metal], col, pai)
        mo.location = (x, -17.6, z)
        # disco a brilhar no fundo do bocal
        bm = bmesh.new()
        bmesh.ops.create_circle(bm, cap_ends=True, radius=1.0, segments=40)
        bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(90), 3, "X"))
        b = malha(f"bocal_{nome}", bm, [bocal], col, pai)
        b.location = (x, -19.6, z)
        b.scale = (r * 0.92,) * 3
        # chama: cone para trás
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=False, segments=32, radius1=r * 0.85, radius2=r * 0.15, depth=1.0)
        bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, 0.5))
        bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(90), 3, "X"))
        ch = malha(f"chama_{nome}", bm, [chama], col, pai)
        ch.location = (x, -20.6, z)
        ch.scale = (1, 9.0 if nome == "centro" else 6.5, 1)
        ch.visible_shadow = False
        chamas.append(ch)
        lz = bpy.data.lights.new(f"luz_motor_{nome}", "POINT")
        lz.energy = 0
        lz.color = (0.55, 0.7, 1.0)
        lz.shadow_soft_size = r
        lz.use_shadow = False
        lo = util.objeto(f"luz_motor_{nome}", lz, col, (x, -23.5, z))
        lo.parent = pai
        chamas.append(lo)
    return chama, chamas


def cabine(col, pai):
    vidro = util.material("cabine_vidro", (0.01, 0.013, 0.02, 1), rug=0.04, metal=0.0, **{"IOR": 1.6, "Coat Weight": 1.0})
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=20, radius=1.0)
    o = malha("cabine", bm, [vidro], col, pai)
    o.location = (0, 12.8, 2.35)
    o.scale = (1.9, 3.9, 1.25)
    # luz interior fraca
    luz = mat_emissao("cabine_paineis", (0.4, 0.75, 1.0), 2.0)
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.6)
    p = malha("cabine_paineis", bm, [luz], col, pai)
    p.location = (0, 14.6, 2.55)
    p.rotation_euler = (math.radians(70), 0, 0)
    p.scale = (1.8, 0.5, 1)


def luzes_navegacao(col, pai, n_frames, fps):
    """Vermelha à esquerda, verde à direita (pontas das asas) e um pisca branco no topo."""
    objs = []
    for nome, cor, loc in (("nav_esq", (1.0, 0.05, 0.03), (-18.2, -17.8, -1.6)), ("nav_dir", (0.05, 1.0, 0.2), (18.2, -17.8, 1.0)), ("pisca", (1, 1, 1), (0, -18.6, 7.7))):
        m = mat_emissao(nome, cor, 30.0)
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=6, radius=0.16)
        o = malha(nome, bm, [m], col, pai)
        o.location = loc
        objs.append((o, m))
    # o pisca branco: 0,12 s aceso a cada 1,4 s
    m = objs[-1][1]
    frames, vals = [], []
    per = int(1.4 * fps)
    for f in range(0, n_frames, per):
        frames += [f, f + 1, f + 4, f + 5]
        vals += [0, 60, 60, 0]
    util.animar(m.node_tree, 'nodes["Emission"].inputs[1].default_value', frames, vals, interp="CONSTANT")
    return objs


# ---------- Montagem e animação ----------


def construir(ctx):
    col = ctx.col("nave")
    rota = ctx.rota
    raiz = util.objeto("nave", None, col)
    raiz.empty_display_size = 5
    m = mat_casco()
    casco(col, raiz, m)
    vigias(col, raiz)
    asas(col, raiz, m)
    chama, chamas = motores(col, raiz)
    cabine(col, raiz)
    luzes_navegacao(col, raiz, ctx.cena["totalFrames"], ctx.cena["fps"])

    # a nave segue a rota, frame a frame
    n = ctx.cena["totalFrames"]
    frames = list(range(n))
    raiz.rotation_mode = "QUATERNION"
    util.animar_vetor(raiz, "location", frames, [tuple(rota.quadro(f)[0]) for f in frames])
    quats = []
    prev = None
    for f in frames:
        q = rota.quadro(f)[1].to_quaternion()
        if prev is not None and prev.dot(q) < 0:
            q.negate()
        quats.append(tuple(q))
        prev = q
    util.animar_vetor(raiz, "rotation_quaternion", frames, quats)

    # motores: acendem-se na abertura e a chama acompanha a velocidade
    arranque = rota.frame("abertura", 9.0)
    kf = list(range(0, n, 5))
    inten = []
    for f in kf:
        acende = util.ease_out_cubic(util.progresso(f, arranque - 6, arranque + 20))
        inten.append(0.04 + acende * (0.35 + rota.v[f] / 70.0))
    util.animar(chama.node_tree, 'nodes["intensidade"].outputs[0].default_value', kf, inten)
    for o in chamas:
        if o.type == "LIGHT":
            util.animar(o.data, "energy", kf, [i * 4000 for i in inten])

    ctx.nave = raiz
