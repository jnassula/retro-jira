# O que acontece em cada mês, além da nave, das estrelas, dos lugares (lugares.py) e do portal (portal.py):
#   janeiro   cargueiros à volta do planeta-armazém do lugar 1 (mais cargueiros com mais entregas do lugar 1)
#   fevereiro uma luz na cor do lugar 2 divide-se em seis naves pequenas, que voam em formação ao lado da nave
#   março     a estação-observatório do lugar 4 abre a cúpula e ergue um telescópio
#   abril     uma fila de balizas do lugar 5 acende-se à frente da nave, cada uma ligada à anterior por um raio
#   maio      a nave solta naves pequenas do lugar 2, que partem sozinhas
#   outubro   o planeta dos anéis do lugar 3; a nave troca o motor em pleno voo (a chama muda de cor);
#             módulos iguais do lugar 4 arrumam-se numa grelha
#   recorde   no mês com mais entregas, a poeira estica-se em riscas de velocidade
#
# "Local" é o referencial da nave (x direita, y frente, z cima); coisas que voam com a nave são
# animadas frame a frame com rota.mundo(). Os tempos são os da coreografia: rota.frame() estica-os.

import colorsys
import math
import random

import bmesh
import bpy
from mathutils import Matrix, Quaternion, Vector

from rc import util
from rc.util import Nos

from . import nave as N
from .lugares import aditivo, coords_unitarias, esfera, iluminado

# cores de quando o lugar não tem grupo na configuração
DOURADO = util.hex_rgb("#D9A441")
VIOLETA = util.hex_rgb("#7C6CF2")
TURQUESA = util.hex_rgb("#2BB3A3")
AZUL = util.hex_rgb("#3D8BFD")
CORAL = util.hex_rgb("#F26D6D")


def hsv(cor, s=None, v=None, h=0.0):
    """A cor com outra saturação e valor (e o tom rodado de h), para fazer tons a partir da cor de um grupo."""
    hh, ss, vv = colorsys.rgb_to_hsv(*cor[:3])
    r = colorsys.hsv_to_rgb((hh + h) % 1.0, ss if s is None else s, vv if v is None else v)
    return (*r, 1)


def esconder_fora(o, f0, f1):
    """Visível só entre f0 e f1 (escala quase nula fora)."""
    util.animar_vetor(o, "scale", [0, f0, f1], [(0.0001,) * 3, (1, 1, 1), (0.0001,) * 3], interp="CONSTANT")


def seguir(o, ctx, frames, locais, direcoes=None, rolar=None):
    """Anima o objeto num percurso dado no referencial da nave (posição e, se houver, direção do nariz)."""
    rota = ctx.rota
    o.rotation_mode = "QUATERNION"
    locs, rots = [], []
    prev = None
    for k, f in enumerate(frames):
        p, m = rota.quadro(f)
        locs.append(tuple(p + m @ Vector(locais[k])))
        d = Vector(direcoes[k]) if direcoes else Vector((0, 1, 0))
        if d.length < 1e-6:
            d = Vector((0, 1, 0))
        q = (m @ d.normalized().to_track_quat("Y", "Z").to_matrix()).to_quaternion()
        if rolar:
            q = q @ Quaternion((0, 1, 0), rolar[k])
        if prev is not None and prev.dot(q) < 0:
            q.negate()
        prev = q
        rots.append(tuple(q))
    util.animar_vetor(o, "location", frames, locs)
    util.animar_vetor(o, "rotation_quaternion", frames, rots)


# ---------- naves pequenas ----------


def nave_agente(nome, col, cor):
    """Nave pequena: um dardo de 2,4 m, branco, com motor e rasto na cor do grupo."""
    raiz = util.objeto(nome, None, col)
    chave = "".join(f"{min(255, int(c * 255)):02x}" for c in cor[:3])
    branco = util.material("agente_casco", (0.8, 0.8, 0.82, 1), rug=0.3, metal=0.3)
    luz = bpy.data.materials.get(f"agente_luz_{chave}") or N.mat_emissao(f"agente_luz_{chave}", cor, 12.0)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=0.45, radius2=0.0, depth=2.4)
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(-90), 3, "X"))
    corpo = N.malha(f"{nome}_corpo", bm, [branco], col, raiz)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=6, radius=0.32)
    m = N.malha(f"{nome}_motor", bm, [luz], col, raiz)
    m.location = (0, -1.2, 0)
    # rasto: cone aditivo para trás
    if f"rasto_{chave}" not in bpy.data.materials:
        mat, nos, em = aditivo(f"rasto_{chave}")
        mat.use_backface_culling = False
        tc = nos.no("ShaderNodeTexCoord")
        sep = nos.no("ShaderNodeSeparateXYZ")
        nos.liga(tc.outputs["Generated"], sep.inputs[0])
        em.inputs["Color"].default_value = (*cor[:3], 1)
        nos.liga(nos.math("MULTIPLY", nos.math("POWER", sep.outputs["Y"], 2.0), 5.0), em.inputs["Strength"])
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=False, segments=12, radius1=0.0, radius2=0.28, depth=7.0)
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(-90), 3, "X"))
    bmesh.ops.translate(bm, verts=bm.verts, vec=(0, -4.7, 0))
    r = N.malha(f"{nome}_rasto", bm, [bpy.data.materials[f"rasto_{chave}"]], col, raiz)
    r.visible_shadow = False
    return raiz


def orbe(nome, col, cor, raio, forca):
    mat, nos, em = aditivo(f"orbe_{nome}")
    lw = nos.no("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.5
    centro = nos.math("POWER", nos.math("SUBTRACT", 1.0, lw.outputs["Facing"]), 2.0)
    em.inputs["Color"].default_value = (*cor[:3], 1)
    nos.liga(nos.math("MULTIPLY", centro, forca), em.inputs["Strength"])
    o = esfera(nome, raio, col, 32)
    o.data.materials.append(mat)
    o.visible_shadow = False
    return o


# ---------- janeiro: cargueiros ----------


def cargueiros(ctx):
    col = ctx.col("cargueiros")
    planeta = bpy.data.objects.get("planeta_armazem")
    if not planeta:
        return
    c = planeta.location.copy()
    corpo = util.material("cargueiro", (0.35, 0.3, 0.22, 1), rug=0.5, metal=0.6)
    luz = N.mat_emissao("cargueiro_luz", util.misturar(ctx.cor("lugar1", DOURADO), (1.0, 1.0, 1.0, 1), 0.4), 30.0)
    rnd = random.Random(3)
    jan0, fev0 = ctx.rota.frame("m01", 0), ctx.rota.frame("m02", 0)
    # de 4 a 10 cargueiros, conforme as entregas do lugar 1 no ano
    total = next((b["total"] for b in ctx.cena["bairros"] if b["id"] == "lugar1"), 0)
    for k in range(4 + min(6, total // 15)):
        raiz = util.objeto(f"cargueiro_{k}", None, col)
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        cx = N.malha(f"cargueiro_{k}_corpo", bm, [corpo], col, raiz)
        cx.scale = (3.0, 9.0, 2.4)
        for dx in (-1.2, 1.2):
            bm = bmesh.new()
            bmesh.ops.create_uvsphere(bm, u_segments=8, v_segments=4, radius=0.5)
            l = N.malha(f"cargueiro_{k}_luz", bm, [luz], col, raiz)
            l.location = (dx, -4.7, 0)
        # órbitas inclinadas à volta do planeta, a entrar e a sair
        raio = rnd.uniform(300, 380)
        inc = Matrix.Rotation(rnd.uniform(-0.6, 0.6), 3, "X") @ Matrix.Rotation(rnd.uniform(0, 6.28), 3, "Z")
        w = rnd.choice((-1, 1)) * rnd.uniform(0.05, 0.09)
        f0 = rnd.uniform(0, 6.28)
        frames = list(range(jan0 - 2, fev0 + 2, 2))
        locs, rots = [], []
        raiz.rotation_mode = "QUATERNION"
        for f in frames:
            a = f0 + w * f / 30
            p = Vector((raio * math.cos(a), raio * math.sin(a), 0))
            t = Vector((-math.sin(a), math.cos(a), 0)) * (1 if w > 0 else -1)
            locs.append(tuple(c + inc @ p))
            rots.append(tuple((inc @ t).to_track_quat("Y", "Z")))
        util.animar_vetor(raiz, "location", frames, locs)
        util.animar_vetor(raiz, "rotation_quaternion", frames, rots)
        esconder_fora(raiz, jan0 - 2, fev0)


# ---------- fevereiro: a luz que se divide em seis naves pequenas ----------

ORIGEM_AGENTES = Vector((-26.0, 34.0, 6.0))


def agentes_fevereiro(ctx):
    col = ctx.col("agentes")
    F = ctx.rota.frame
    fps = ctx.cena["fps"]
    aparece, divide, fim = F("m02", 1.8), F("m02", 3.8), F("m03", 0)
    cor = ctx.cor("lugar2", VIOLETA)
    luz = orbe("agentes_luz", col, cor, 1.0, 6.0)
    fr = list(range(aparece - 1, divide + int(0.8 * fps)))
    seguir(luz, ctx, fr, [ORIGEM_AGENTES] * len(fr))
    esc = []
    for f in fr:
        u = util.ease_out_back(util.progresso(f, aparece, aparece + 20)) * (1 - util.progresso(f, divide, divide + int(0.6 * fps)))
        esc.append((max(u, 0.0001) * 1.8,) * 3)
    util.animar_vetor(luz, "scale", fr, esc)
    for j in range(6):
        lado = 1 if j % 2 == 0 else -1
        fila = j // 2 + 1
        posto = ORIGEM_AGENTES + Vector((lado * 4.5 * fila, -5.0 * fila, 0.6 * fila))
        a = nave_agente(f"agente_fev_{j}", col, cor)
        fr = list(range(divide, fim))
        locs, dirs = [], []
        for f in fr:
            u = util.ease_out_cubic(util.progresso(f, divide, divide + int(1.6 * fps)))
            t = f / fps
            bob = Vector((0.4 * math.sin(t * 1.3 + j), 0, 0.5 * math.sin(t * 0.9 + 2 * j)))
            locs.append(ORIGEM_AGENTES.lerp(posto, u) + bob * u)
            dirs.append((0, 1, 0))
        seguir(a, ctx, fr, locs, dirs)
        esconder_fora(a, divide, fim)


# ---------- março: estação-observatório (lugar 4) ----------


def estacao(ctx):
    col = ctx.col("estacao")
    rota = ctx.rota
    F = rota.frame
    cor = ctx.cor("lugar4", AZUL)
    raiz = util.objeto("estacao", None, col)
    raiz.location = rota.mundo(F("m03", 7.0), (-90, 210, 28))
    _, m = rota.quadro(F("m03", 7.0))
    raiz.rotation_euler = m.to_euler()
    branco = util.material("estacao_casco", (0.75, 0.77, 0.8, 1), rug=0.35, metal=0.5)
    azul = N.mat_emissao("estacao_luz", cor, 8.0)
    painel = util.material("estacao_painel", (0.02, 0.06, 0.18, 1), rug=0.15, metal=0.7)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=48, radius1=14, radius2=14, depth=34)
    N.malha("estacao_hub", bm, [branco], col, raiz)
    for z in (-12, 0, 12):
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=False, segments=48, radius1=14.3, radius2=14.3, depth=0.8)
        a = N.malha("estacao_faixa", bm, [azul], col, raiz)
        a.location = (0, 0, z)
    # braços com painéis solares
    for k in range(4):
        ang = k * math.pi / 2 + math.pi / 4
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        b = N.malha("estacao_braco", bm, [branco], col, raiz)
        b.scale = (40, 1.2, 1.2)
        b.location = (32 * math.cos(ang), 32 * math.sin(ang), -6)
        b.rotation_euler = (0, 0, ang)
        for d in (30, 46):
            bm = bmesh.new()
            bmesh.ops.create_cube(bm, size=1.0)
            pnl = N.malha("estacao_painel", bm, [painel], col, raiz)
            pnl.scale = (14, 0.3, 9)
            pnl.location = (d * math.cos(ang), d * math.sin(ang), -6)
            pnl.rotation_euler = (0, 0, ang)
    # cúpula em duas metades que se abrem e telescópio que sobe e aponta
    metades = []
    for lado in (1, -1):
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=12)
        apagar = [v for v in bm.verts if v.co.z < -0.01 or v.co.x * lado < -0.01]
        bmesh.ops.delete(bm, geom=apagar, context="VERTS")
        pivo = util.objeto(f"cupula_pivo_{lado}", None, col)
        pivo.parent = raiz
        pivo.location = (0, 0, 17)
        h = N.malha(f"cupula_{lado}", bm, [branco], col, pivo)
        metades.append((pivo, lado))
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=32, radius1=3.2, radius2=4.2, depth=22)
    bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, 11))
    tele = N.malha("telescopio", bm, [painel], col, raiz)
    bm = bmesh.new()
    bmesh.ops.create_circle(bm, cap_ends=True, radius=3.9, segments=32)
    bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, 22.05))
    lente = N.malha("telescopio_lente", bm, [azul], col, tele)
    tele.location = (0, 0, 6)
    fps = ctx.cena["fps"]
    a0, a1 = F("m03", 2.5), F("m03", 4.5)
    for pivo, lado in metades:
        util.animar(pivo, "rotation_euler", [a0, a1], [0.0, lado * math.radians(80)], index=1, interp="BEZIER")
    util.animar(tele, "location", [a1 - 10, a1 + 40], [6.0, 16.0], index=2, interp="BEZIER")
    util.animar(tele, "rotation_euler", [a1 + 20, a1 + 70], [0.0, math.radians(-35)], index=0, interp="BEZIER")
    luz = bpy.data.lights.new("estacao_luz", "POINT")
    luz.energy = 0
    luz.color = cor[:3]
    luz.use_shadow = False
    lo = util.objeto("estacao_luz", luz, col, (0, 0, 36))
    lo.parent = raiz
    util.animar(luz, "energy", [a1, a1 + 40], [0.0, 4.0e4])


# ---------- maio: naves pequenas que partem sozinhas ----------


def agentes_maio(ctx):
    col = ctx.col("agentes")
    F = ctx.rota.frame
    fps = ctx.cena["fps"]
    cor = ctx.cor("lugar2", VIOLETA)
    rnd = random.Random(21)
    for j in range(9):
        a = nave_agente(f"agente_mai_{j}", col, cor)
        sai = F("m05", 1.6 + 0.6 * j)
        fim = F("m05", 9.0)
        ang = math.radians(100 + 22 * j + rnd.uniform(-6, 6))
        d = Vector((math.cos(ang) * 0.9, math.sin(ang) * 0.6 + 0.25, rnd.uniform(0.35, 0.8))).normalized()
        ini = Vector((rnd.uniform(-1.5, 1.5), rnd.uniform(-6, 4), 4.6))
        fr = list(range(sai, fim + 1))
        locs, dirs = [], []
        for f in fr:
            t = (f - sai) / fps
            dist = 3 * t + 9 * t * t
            sobe = Vector((0, 0, 2.5 * min(t / 0.6, 1)))
            locs.append(ini + sobe + d * dist)
            dirs.append(d * min(1, t * 2) + Vector((0, 0, 1)) * max(0, 1 - t * 2))
        seguir(a, ctx, fr, locs, dirs)
        esconder_fora(a, sai, fim)


# ---------- outubro: planeta dos anéis (lugar 3), troca do motor, módulos (lugar 4) ----------


def planeta_aneis(ctx):
    col = ctx.col("lugar3")
    rota = ctx.rota
    F = rota.frame
    raio = 260.0
    cor = ctx.cor("lugar3", TURQUESA)
    # à frente e à esquerda: fica por trás dos motores no plano da troca (câmara atrás, à direita)
    centro = rota.mundo(F("m10", 4.0), (-1000, 1100, -150))
    m = bpy.data.materials.new("lugar3_planeta")
    nt = m.node_tree
    nos = Nos(nt)
    b = nt.nodes["Principled BSDF"]
    p = coords_unitarias(nos, raio)
    sep = nos.no("ShaderNodeSeparateXYZ")
    nos.liga(p, sep.inputs[0])
    ru = nos.no("ShaderNodeTexNoise")
    ru.inputs["Scale"].default_value = 2.5
    ru.inputs["Detail"].default_value = 6.0
    nos.liga(p, ru.inputs["Vector"])
    faixas = nos.math("SINE", nos.math("ADD", nos.math("MULTIPLY", sep.outputs["Z"], 14.0), nos.math("MULTIPLY", ru.outputs["Fac"], 4.0)))
    tons = nos.mix("RGBA", nos.math("MULTIPLY_ADD", faixas, 0.5, 0.5), hsv(cor, v=0.22), hsv(cor, s=0.65, v=0.72))
    nos.liga(tons, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.6
    o = esfera("planeta_aneis", raio, col, 128)
    o.data.materials.append(m)
    o.location = centro
    o.rotation_euler = (0.35, 0.15, 0)
    o.visible_shadow = False
    # anéis: coroa plana com riscas
    ma = bpy.data.materials.new("lugar3_aneis")
    ma.surface_render_method = "BLENDED"
    ma.use_backface_culling = False
    nt = ma.node_tree
    nos = Nos(nt)
    b = nt.nodes["Principled BSDF"]
    tc = nos.no("ShaderNodeTexCoord")
    d = nos.no("ShaderNodeVectorMath", operation="LENGTH")
    nos.liga(tc.outputs["Object"], d.inputs[0])
    ru = nos.no("ShaderNodeTexNoise")
    ru.inputs["Scale"].default_value = 1.0
    ru.inputs["Detail"].default_value = 2.0
    ru.noise_dimensions = "1D"
    nos.liga(nos.math("MULTIPLY", d.outputs["Value"], 0.12), ru.inputs["W"])
    riscas = nos.math("POWER", ru.outputs["Fac"], 2.5)
    nos.liga(nos.mix("RGBA", riscas, hsv(cor, s=0.55, v=0.62), hsv(cor, s=0.15, v=0.95)), b.inputs["Base Color"])
    nos.liga(nos.math("MULTIPLY", riscas, 1.3, clamp_=True), b.inputs["Alpha"])
    b.inputs["Roughness"].default_value = 0.8
    bm = bmesh.new()
    bmesh.ops.create_circle(bm, cap_ends=False, radius=520, segments=128)
    geom = bmesh.ops.extrude_edge_only(bm, edges=bm.edges[:])
    for v in geom["geom"]:
        if isinstance(v, bmesh.types.BMVert):
            v.co *= 350 / 520
    an = N.malha("planeta_aneis_aneis", bm, [ma], col, None)
    an.location = centro
    an.rotation_euler = (math.radians(72), math.radians(14), 0.4)
    an.visible_shadow = False


def troca_motor(ctx):
    """Outubro: o motor do centro recua, desaparece num clarão e volta novo, com a chama na cor do lugar 3."""
    F = ctx.rota.frame
    sai0, sai1, volta0, volta1 = F("m10", 2.6), F("m10", 3.6), F("m10", 4.6), F("m10", 5.8)
    troca = F("m10", 4.1)
    for nome in ("motor_centro", "bocal_centro", "chama_centro"):
        o = bpy.data.objects[nome]
        y = o.location.y
        util.animar(o, "location", [sai0, sai1, volta0, volta1], [y, y - 9.0, y - 9.0, y], index=1, interp="BEZIER")
    cor = ctx.cor("lugar3", TURQUESA)
    novo_a, novo_b = hsv(cor, s=0.45, v=1.0), hsv(cor, s=0.95, v=0.55)
    bocal_a, bocal_b = hsv(cor, s=0.95, v=0.45), hsv(cor, s=0.3, v=1.0)
    chama = bpy.data.materials["chama"].node_tree
    bocal = bpy.data.materials["motor_bocal"].node_tree
    for nt, (a_velho, b_velho), (a_novo, b_novo) in (
        (chama, ((0.5, 0.7, 1.0, 1), (0.15, 0.3, 1.0, 1)), (novo_a, novo_b)),
        (bocal, ((0.08, 0.18, 0.9, 1), (0.75, 0.88, 1.0, 1)), (bocal_a, bocal_b)),
    ):
        for ent, velho, novo in ((6, a_velho, a_novo), (7, b_velho, b_novo)):
            for k in range(3):
                util.animar(nt, f'nodes["Mix"].inputs[{ent}].default_value', [troca - 1, troca], [velho[k], novo[k]], index=k, interp="CONSTANT")
    for nome in ("luz_motor_centro", "luz_motor_esq", "luz_motor_dir"):
        luz = bpy.data.objects[nome].data
        for k, (v, n) in enumerate(zip((0.55, 0.7, 1.0), novo_a[:3])):
            util.animar(luz, "color", [troca - 1, troca], [v, n], index=k, interp="CONSTANT")
    # clarão na troca
    col = ctx.col("nave")
    flash = orbe("clarao_motor", col, hsv(cor, s=0.35, v=1.0), 1.0, 6.0)
    fr = list(range(troca - 3, troca + 12))
    seguir(flash, ctx, fr, [(0, -23, 0.2)] * len(fr))
    esc = [(max(0.0001, 3.2 * math.sin(math.pi * util.progresso(f, troca - 2, troca + 10))),) * 3 for f in fr]
    util.animar_vetor(flash, "scale", fr, esc)
    util.animar_vetor(flash, "scale", [0], [(0.0001,) * 3], interp="CONSTANT")


def modulos(ctx):
    """Outubro, segunda metade: módulos iguais, na cor do lugar 4, que se arrumam numa grelha 3x3."""
    col = ctx.col("modulos")
    F = ctx.rota.frame
    fps = ctx.cena["fps"]
    ini, fim = F("m10", 8.6), F("m11", 0)
    cor = ctx.cor("lugar4", AZUL)
    casco_mod = util.material("modulo", hsv(cor, s=0.5, v=0.85), rug=0.4, metal=0.25)
    luz = N.mat_emissao("modulo_luz", util.misturar(cor, (1.0, 1.0, 1.0, 1), 0.45), 18.0)
    centro = Vector((-60.0, 95.0, 14.0))
    rnd = random.Random(8)
    for i in range(3):
        for j in range(3):
            raiz = util.objeto(f"modulo_{i}{j}", None, col)
            bm = bmesh.new()
            bmesh.ops.create_cube(bm, size=8.0)
            bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.4, segments=2, affect="EDGES")
            N.malha(f"modulo_{i}{j}_corpo", bm, [casco_mod], col, raiz)
            bm = bmesh.new()
            bmesh.ops.create_cube(bm, size=1.0)
            fx = N.malha(f"modulo_{i}{j}_luz", bm, [luz], col, raiz)
            fx.scale = (8.2, 0.6, 0.6)
            fx.location = (0, 0, 2.0)
            alvo = centro + Vector(((i - 1) * 10.0, 0, (j - 1) * 10.0))
            solto = centro + Vector((rnd.uniform(-45, 45), rnd.uniform(-20, 30), rnd.uniform(-25, 30)))
            atraso = rnd.uniform(0, 1.2)
            fr = list(range(ini, fim))
            locs, rol = [], []
            for f in fr:
                u = util.ease_in_out_cubic(util.progresso(f, ini + int((0.6 + atraso) * fps), ini + int((2.6 + atraso) * fps)))
                locs.append(solto.lerp(alvo, u))
                rol.append((1 - u) * (i - j) * 0.5)
            seguir(raiz, ctx, fr, locs, None, rol)
            esconder_fora(raiz, ini, fim)


def riscas_recorde(ctx):
    """O mês com mais entregas (o primeiro, se houver empate): a poeira estica-se em riscas de velocidade."""
    por_mes = ctx.cena["porMes"]
    if not por_mes or max(por_mes) == 0:
        return
    F = ctx.rota.frame
    ids = [c["id"] for c in ctx.cena["cenas"]]
    mes = f"m{por_mes.index(max(por_mes)) + 1:02d}"
    seguinte = ids[ids.index(mes) + 1]
    ng = bpy.data.node_groups["gn_poeira"]
    fr = [F(mes, 0.5), F(mes, 3.5), F(seguinte, 0.0), F(seguinte, 2.5)]
    util.animar(ng, 'nodes["rasto"].outputs[0].default_value', fr, [0.0, 1.0, 1.0, 0.0], interp="BEZIER")


def so_entre(ctx, colecao, f0, f1):
    """Os objetos da coleção só entram no render entre f0 e f1 (o caminho curva e voltariam a ver-se)."""
    col = bpy.data.collections.get(colecao)
    if not col:
        return
    fr, vs = ([0, f1], [0.0, 1.0]) if f0 <= 0 else ([0, f0, f1], [1.0, 0.0, 1.0])
    for o in col.objects:
        util.animar(o, "hide_render", fr, vs, interp="CONSTANT")


# ---------- abril: balizas do lugar 5 ----------

N_BALIZAS = 10
BALIZAS = (10.0, 20.0)  # segundos da coreografia de abril em que a nave passa pela primeira e pela última
BALIZA_LADO = (-34.0, -6.0)  # à esquerda da rota (longe do painel de destaques) e um pouco abaixo
BALIZA_TAMANHO = 1.6


def balizas(ctx):
    """Abril: uma fila de balizas à esquerda da rota. Cada uma acende-se 2,5 s antes de a nave passar por ela
    e lança um raio de luz até à anterior: uma corrente de ligações que se acende à frente da nave."""
    col = ctx.col("balizas")
    rota = ctx.rota
    F = rota.frame
    fps = ctx.cena["fps"]
    cor = ctx.cor("lugar5", CORAL)
    branco = util.material("baliza_casco", (0.78, 0.79, 0.8, 1), rug=0.35, metal=0.5)
    raio_mat = N.mat_emissao("baliza_raio", util.misturar(cor, (1.0, 1.0, 1.0, 1), 0.3), 9.0)
    f0, f1 = F("m04", BALIZAS[0]), F("m04", BALIZAS[1])
    pontos, acende = [], []
    for i in range(N_BALIZAS):
        f = int(f0 + (f1 - f0) * i / (N_BALIZAS - 1))
        s = rota.s[min(rota.n - 1, f)]
        # sobe e desce um pouco, para a fila não parecer uma régua
        p = rota.no_caminho(s, lateral=BALIZA_LADO[0] - 4.0 * math.sin(i * 1.3), cima=BALIZA_LADO[1] + 5.0 * math.sin(i * 0.9))
        pontos.append(p)
        acende.append(f - int(2.5 * fps))
    for i, (p, fa) in enumerate(zip(pontos, acende)):
        raiz = util.objeto(f"baliza_{i}", None, col)
        raiz.location = p
        # cada baliza tem a sua luz, que se acende na sua vez
        luz = N.mat_emissao(f"baliza_luz_{i}", cor, 0.0)
        util.animar(luz.node_tree, 'nodes["Emission"].inputs[1].default_value', [fa - 1, fa + 2, fa + 6, fa + 12], [0.4, 40.0, 12.0, 16.0])
        # corpo: dois cones unidos pela base, como um pião, e um anel de luz à volta
        for k, sinal in enumerate((1, -1)):
            bm = bmesh.new()
            bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=1.6, radius2=0.0, depth=2.6)
            bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, 1.3))
            if sinal < 0:
                bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi, 3, "X"))
            N.malha(f"baliza_{i}_corpo_{k}", bm, [branco], col, raiz)
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=False, segments=32, radius1=2.4, radius2=2.4, depth=0.35)
        anel = N.malha(f"baliza_{i}_anel", bm, [luz], col, raiz)
        anel.rotation_euler = (0.25 * math.sin(i), 0.2 * math.cos(i), 0)
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=6, radius=0.45)
        topo = N.malha(f"baliza_{i}_topo", bm, [luz], col, raiz)
        topo.location = (0, 0, 2.9)
        raiz.rotation_euler = (0, 0, i * 0.7)
        raiz.scale = (BALIZA_TAMANHO,) * 3
        if i == 0:
            continue
        # raio até à anterior: cresce da anterior para esta em 0,5 s
        d = pontos[i] - pontos[i - 1]
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=0.3, radius2=0.3, depth=1.0)
        bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, 0.5))
        r = N.malha(f"baliza_{i}_raio", bm, [raio_mat], col, None)
        r.location = pontos[i - 1]
        r.rotation_mode = "QUATERNION"
        r.rotation_quaternion = d.normalized().to_track_quat("Z", "Y")
        r.visible_shadow = False
        fr = list(range(fa, fa + int(0.5 * fps) + 1))
        util.animar_vetor(r, "scale", [0, fa - 1] + fr, [(1, 1, 0.0001)] * 2 + [(1, 1, max(0.0001, d.length * util.ease_out_cubic(util.progresso(f, fa, fr[-1])))) for f in fr])
    ctx.balizas = pontos


def construir(ctx):
    cargueiros(ctx)
    riscas_recorde(ctx)
    agentes_fevereiro(ctx)
    estacao(ctx)
    balizas(ctx)
    agentes_maio(ctx)
    planeta_aneis(ctx)
    troca_motor(ctx)
    modulos(ctx)
    F = ctx.rota.frame
    so_entre(ctx, "lugar1", 0, F("m03", 0))
    so_entre(ctx, "nebulosa", F("m01", 10.0), F("m06", 0))
    so_entre(ctx, "estacao", F("m03", 0), F("m04", 0))
    so_entre(ctx, "balizas", F("m04", 0), F("m05", 4.0))
    so_entre(ctx, "lugar3", F("m09", 12.0), F("m11", 0))
