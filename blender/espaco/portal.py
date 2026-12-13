# O portal estelar (lugar 6): um anel enorme, construído do zero a partir de junho, na cor do grupo do lugar 6.
# O primeiro segmento, o de baixo, chega em junho; os outros 23 chegam ao ritmo das entregas do lugar 6
# (cada um quando o contador conta a entrega que o completa), sempre a partir de baixo e alternando os lados.
# De junho a novembro voa em formação com a nave; em julho acende-se, no segmento de baixo, o letreiro com o nome
# curto do grupo; em setembro as luzes do anel acendem-se pela primeira vez, numa onda; em dezembro fica parado
# à frente, na rota, abre-se com uma luz no centro, e no fecho a nave atravessa-o.
#
# Referencial do anel: y é o eixo (aponta para longe da nave), o anel fica no plano xz, de raio R.

import colorsys
import math

import bmesh
import bpy
from mathutils import Matrix, Vector

from rc import util
from rc.util import Nos

from . import nave as N

R = 90.0  # raio do anel (m)
LARGURA = 7.0  # radial
FUNDO = 5.0  # axial
SEGMENTOS = 24
VERDE = util.hex_rgb("#2FBF71")  # quando o lugar 6 não tem grupo
# Em formação: centro do anel no referencial da nave, à frente, à esquerda e um pouco acima
# (à esquerda para ficar longe do painel de destaques, no terço direito do ecrã)
FORMACAO = Vector((-150.0, 320.0, 70.0))
# Momentos da coreografia (cena, segundos)
PRIMEIRO = ("m06", 10.4)  # chega o primeiro segmento
LETREIRO = ("m07", 7.5)  # acende-se o letreiro
ACENDE = ("m09", 3.0)  # as luzes do anel acendem-se pela primeira vez
FECHO_ATRAVESSA = 2.0  # segundos do fecho em que a nave passa o anel
# Letreiro: na face do segmento de baixo virada para a nave (-y do anel), no referencial do segmento
LETREIRO_LARG, LETREIRO_ALT = 17.0, 3.4


def tons(cor):
    """Cor forte (borda do portal) e cor clara (centro), a partir da cor do grupo."""
    h, s, v = colorsys.rgb_to_hsv(*cor[:3])
    forte = colorsys.hsv_to_rgb(h, max(s, 0.6), 0.85)
    clara = util.misturar(forte, (1.0, 1.0, 1.0), 0.55)
    return (*forte, 1), (*clara, 1)


def ordem_segmentos():
    """De baixo para cima, alternando os lados: 0, +1, -1, +2, -2, …"""
    base = SEGMENTOS * 3 // 4  # o segmento centrado em -90°
    out = [base]
    for k in range(1, SEGMENTOS):
        d = (k + 1) // 2 * (1 if k % 2 else -1)
        out.append((base + d) % SEGMENTOS)
    return out[:SEGMENTOS]


def angulo(i):
    return 2 * math.pi * i / SEGMENTOS


def base_formacao():
    """Matriz 3x3 (anel→nave) em formação: o eixo y aponta da nave para o anel."""
    y = FORMACAO.normalized()
    x = y.cross(Vector((0, 0, 1))).normalized()
    z = x.cross(y).normalized()
    return Matrix((x, y, z)).transposed()


def mat_anel():
    m = bpy.data.materials.new("anel_casco")
    nt = m.node_tree
    nos = Nos(nt)
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.4, 0.43, 0.46, 1)
    b.inputs["Metallic"].default_value = 0.5
    b.inputs["Roughness"].default_value = 0.35
    return m


def mat_luz(cor):
    """Faixa de luz na cor do grupo: a força vem da cor do objeto (Object Info → Color.r), animada por segmento."""
    m = bpy.data.materials.new("anel_luz")
    nt = m.node_tree
    nt.nodes.clear()
    nos = Nos(nt)
    out = nos.no("ShaderNodeOutputMaterial")
    mix = nos.no("ShaderNodeMixShader")
    b = nos.no("ShaderNodeBsdfPrincipled")
    b.inputs["Base Color"].default_value = (0.05, 0.12, 0.08, 1)
    b.inputs["Roughness"].default_value = 0.3
    em = nos.no("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*cor[:3], 1)
    info = nos.no("ShaderNodeObjectInfo")
    sep = nos.no("ShaderNodeSeparateColor")
    nos.liga(info.outputs["Color"], sep.inputs[0])
    nos.liga(nos.math("MULTIPLY", sep.outputs[0], 18.0), em.inputs["Strength"])
    add = nos.no("ShaderNodeAddShader")
    nos.liga(b.outputs[0], add.inputs[0])
    nos.liga(em.outputs[0], add.inputs[1])
    nos.liga(add.outputs[0], out.inputs["Surface"])
    return m


def segmento(nome, i, col, pai, mats):
    """Troço do anel entre os ângulos do segmento i (com uma pequena folga), secção retangular boleada."""
    folga = math.radians(0.5)
    a0, a1 = angulo(i) + folga - math.pi / SEGMENTOS, angulo(i) - folga + math.pi / SEGMENTOS
    meio = angulo(i)
    bm = bmesh.new()
    n = 10
    perfil = [(-1, -1), (1, -1), (1, 1), (-1, 1)]  # (radial, axial) em unidades de meia-largura/meio-fundo
    aneis = []
    for k in range(n + 1):
        a = a0 + (a1 - a0) * k / n
        c, s = math.cos(a), math.sin(a)
        vs = []
        for pr, pa in perfil:
            r = R + pr * LARGURA / 2
            vs.append(bm.verts.new((r * c, pa * FUNDO / 2, r * s)))
        aneis.append(vs)
    for k in range(n):
        for j in range(4):
            f = bm.faces.new((aneis[k][j], aneis[k][(j + 1) % 4], aneis[k + 1][(j + 1) % 4], aneis[k + 1][j]))
            # face de dentro (raio menor, j=3→0) leva a faixa de luz
            f.material_index = 1 if j == 3 else 0
    bm.faces.new(list(reversed(aneis[0])))
    bm.faces.new(aneis[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.35, segments=2, affect="EDGES", profile=0.5)
    # pôr a origem no centro do segmento, para poder voar até ao lugar
    centro = Vector((R * math.cos(meio), 0, R * math.sin(meio)))
    bmesh.ops.translate(bm, verts=bm.verts, vec=-centro)
    o = N.malha(nome, bm, mats, col, pai, liso=False)
    o.location = centro
    o.visible_shadow = True
    return o, centro


def andaime(col, pai, cor):
    """Contorno do anel inteiro, fino e ténue: mostra desde junho a forma do que vai ser construído."""
    m = N.mat_emissao("anel_andaime", cor, 0.6)
    cu = bpy.data.curves.new("anel_andaime", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = 0.3
    cu.bevel_resolution = 2
    n = 192
    for raio in (R - LARGURA / 2, R + LARGURA / 2):
        for y in (-FUNDO / 2, FUNDO / 2):
            sp = cu.splines.new("POLY")
            sp.points.add(n - 1)
            for k in range(n):
                a = 2 * math.pi * k / n
                sp.points[k].co = (raio * math.cos(a), y, raio * math.sin(a), 1)
            sp.use_cyclic_u = True
    cu.materials.append(m)
    o = util.objeto("anel_andaime", cu, col)
    o.parent = pai
    o.visible_shadow = False
    return o


def letreiro(ctx, col, pai, cor):
    """Letreiro com o nome curto do grupo do lugar 6, na face do segmento de baixo virada para a nave,
    entre dois faróis. Filho do segmento de baixo (origem no centro do segmento), para chegar com ele.
    Sem grupo no lugar 6, só os faróis."""
    escura = util.material("letreiro_fundo", (0.02, 0.025, 0.03, 1), rug=0.3, metal=0.5)
    letras = N.mat_emissao("letreiro_letras", util.misturar(cor, (1.0, 1.0, 1.0, 1), 0.35), 0.0)
    farol = N.mat_emissao("letreiro_farol", cor, 0.0)
    y = -FUNDO / 2
    pecas = []
    texto = ctx.curto("lugar6").strip() if ctx.tem_grupo("lugar6") else ""
    largura = 0.0
    if texto:
        me = util.texto_malha(texto, util.fonte(700), tamanho=1.0, extrusao=0.03)
        xs = [v.co.x for v in me.vertices] or [0.0]
        ys = [v.co.y for v in me.vertices] or [0.0]
        w, h = max(xs) - min(xs), max(ys) - min(ys)
        k = min(LETREIRO_LARG / max(w, 0.01), LETREIRO_ALT / max(h, 0.01))
        largura = w * k
        me.materials.append(letras)
        tx = util.objeto("letreiro_texto", me, col)
        tx.parent = pai
        tx.rotation_euler = (math.radians(90), 0, 0)
        tx.scale = (k, k, k)
        # centrado na face: o texto tem a base em y = 0 da malha
        tx.location = (-(min(xs) + max(xs)) / 2 * k, y - 0.08, -(min(ys) + max(ys)) / 2 * k)
        pecas.append(tx)
        bm = bmesh.new()
        bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5)
        bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(90), 3, "X"))
        fundo = N.malha("letreiro_fundo", bm, [escura], col, pai)
        fundo.location = (0, y - 0.04, 0)
        fundo.scale = (largura + 1.6, 1, LETREIRO_ALT + 1.2)
        pecas.append(fundo)
    # faróis dos dois lados (ou ao centro, juntos, se não houver letreiro)
    meio = max(largura / 2 + 2.2, 1.6)
    for lado in (-1, 1):
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=8, radius=0.7)
        o = N.malha(f"letreiro_farol_{lado}", bm, [farol], col, pai)
        o.location = (lado * meio, y - 0.6, 0)
        pecas.append(o)
    # luz suave diante do letreiro: a face do anel virada para a nave fica na sombra do sol
    lz = bpy.data.lights.new("letreiro_luz", "AREA")
    lz.energy = 2200
    lz.size = 14
    lz.color = util.misturar(cor[:3], (1.0, 1.0, 1.0), 0.75)
    lz.use_shadow = False
    o = util.objeto("letreiro_luz", lz, col)
    o.parent = pai
    o.location = Vector((0.0, -16.0, 6.0))
    o.rotation_euler = Vector((0, 1, -0.45)).to_track_quat("-Z", "Y").to_euler()
    return pecas, letras, farol


def membrana(col, pai, cor):
    """Luz no centro do anel, que se abre em dezembro e que a nave atravessa no fecho.

    Acende-se a partir da borda (valor "preenche", 0 → 1) e roda em espiral; o centro fica translúcido,
    para se ver o espaço do outro lado: assim lê-se como portal e não como uma lua."""
    m = bpy.data.materials.new("portal_luz")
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
    d = nos.no("ShaderNodeVectorMath", operation="LENGTH")
    nos.liga(tc.outputs["Object"], d.inputs[0])
    r = nos.math("MINIMUM", d.outputs["Value"], 1.0)
    # espiral: roda as coordenadas em torno do eixo do anel, mais perto do centro
    tempo = nos.no("ShaderNodeValue")
    tempo.name = "tempo"
    rot = nos.no("ShaderNodeVectorRotate", rotation_type="Y_AXIS")
    nos.liga(tc.outputs["Object"], rot.inputs["Vector"])
    nos.liga(nos.math("ADD", nos.math("MULTIPLY", nos.math("SUBTRACT", 1.0, r), 5.0), tempo.outputs[0]), rot.inputs["Angle"])
    ru = nos.no("ShaderNodeTexNoise")
    ru.noise_dimensions = "4D"
    ru.inputs["Scale"].default_value = 2.2
    ru.inputs["Detail"].default_value = 4.0
    nos.liga(rot.outputs[0], ru.inputs["Vector"])
    nos.liga(nos.math("MULTIPLY", tempo.outputs[0], 0.15), ru.inputs["W"])
    faixas = nos.no("ShaderNodeMapRange")
    faixas.inputs["From Min"].default_value = 0.42
    faixas.inputs["From Max"].default_value = 0.72
    nos.liga(ru.outputs["Fac"], faixas.inputs["Value"])
    # corpo: ténue no centro, mais forte para fora; borda: um anel de luz junto aos segmentos
    corpo = nos.math("MULTIPLY", faixas.outputs["Result"], nos.math("MULTIPLY_ADD", nos.math("POWER", r, 2.0), 0.85, 0.15))
    borda = nos.math("MULTIPLY", nos.math("POWER", r, 10.0), 2.5)
    # preenche: a luz entra da borda para o centro
    pre = nos.no("ShaderNodeValue")
    pre.name = "preenche"
    mascara = nos.math("DIVIDE", nos.math("SUBTRACT", r, nos.math("SUBTRACT", 1.0, nos.math("MULTIPLY", pre.outputs[0], 1.2))), 0.18, clamp_=True)
    val = nos.no("ShaderNodeValue")
    val.name = "abertura"
    val.outputs[0].default_value = 0.0
    forca = nos.math("MULTIPLY", nos.math("MULTIPLY", nos.math("ADD", corpo, borda), mascara), nos.math("MULTIPLY", val.outputs[0], 0.75))
    # clarão: luz uniforme em todo o disco, só no instante em que a câmara o atravessa
    clarao = nos.no("ShaderNodeValue")
    clarao.name = "clarao"
    nos.liga(nos.math("ADD", forca, clarao.outputs[0]), em.inputs["Strength"])
    forte, clara = tons(cor)
    nos.liga(nos.mix("RGBA", nos.math("POWER", r, 1.5), clara, forte), em.inputs["Color"])
    bm = bmesh.new()
    bmesh.ops.create_circle(bm, cap_ends=True, radius=1.0, segments=96)
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(90), 3, "X"))
    o = N.malha("portal_luz", bm, [m], col, pai)
    o.visible_shadow = False
    return o, m


def chegadas(ctx):
    """Frame em que cada segmento encaixa no anel, pela ordem de construção."""
    F = ctx.rota.frame
    fps = ctx.cena["fps"]
    primeiro = F(*PRIMEIRO)
    obra = sorted(e["frame"] for e in ctx.cena["entregas"] if e["bairro"] == "lugar6")
    resto = SEGMENTOS - 1
    if obra:
        # um segmento por cada len(obra)/23 entregas: chega quando o contador conta a última delas
        por_seg = len(obra) / resto
        fs = [obra[min(len(obra) - 1, int(math.ceil(k * por_seg)) - 1)] for k in range(1, SEGMENTOS)]
    else:
        # lugar 6 sem entregas: o anel faz-se ao ritmo de um calendário, até ao fim de novembro
        fim = ctx.rota.cenas["m11"]["fim"]
        fs = [int(primeiro + (fim - primeiro) * k / resto) for k in range(1, SEGMENTOS)]
    # nunca antes do primeiro (as entregas de antes de junho chegam quando a obra começa), com pelo menos
    # 0,3 s entre dois segmentos (quando uma entrega completa vários) e todos antes de a nave o atravessar
    out = [primeiro]
    limite = F("fecho", FECHO_ATRAVESSA) - int(0.5 * fps)
    for f in fs:
        out.append(min(max(f, out[-1] + int(0.3 * fps)), limite))
    return out


def construir(ctx):
    col = ctx.col("portal")
    rota = ctx.rota
    cena = ctx.cena
    fps = cena["fps"]
    n = cena["totalFrames"]
    F = rota.frame
    cor = ctx.cor("lugar6", VERDE)
    raiz = util.objeto("anel", None, col)
    raiz.empty_display_size = 20
    raiz.rotation_mode = "QUATERNION"

    # ---------- onde está o anel em cada frame ----------
    jun = F("m06", 0)
    dez = F("m12", 0)
    s_passa = rota.s[F("fecho", FECHO_ATRAVESSA)]
    p_fixo = rota.ponto(s_passa)
    tang = (rota.ponto(s_passa + 4) - p_fixo).normalized()
    xf = tang.cross(Vector((0, 0, 1))).normalized()
    m_fixo = Matrix((xf, tang, xf.cross(tang).normalized())).transposed()
    q_fixo = m_fixo.to_quaternion()
    m_form = base_formacao()
    frames, locs, rots = [], [], []
    quadros = {}
    prev = None
    for f in range(jun - 1, n):
        if f < dez:
            p, m = rota.quadro(f)
            t = f / fps
            bob = Vector((0, 0, 1.5 * math.sin(t * 0.4)))
            loc = p + m @ (FORMACAO + bob)
            q = (m @ m_form).to_quaternion()
        else:
            loc, q = p_fixo, q_fixo.copy()
        if prev is not None and prev.dot(q) < 0:
            q.negate()
        prev = q
        frames.append(f)
        quadros[f] = (loc.copy(), q.to_matrix())
        locs.append(tuple(loc))
        rots.append(tuple(q))
    util.animar_vetor(raiz, "location", frames, locs)
    util.animar_vetor(raiz, "rotation_quaternion", frames, rots)
    util.animar_vetor(raiz, "scale", [0, jun - 1, jun], [(0.0001,) * 3, (0.0001,) * 3, (1, 1, 1)], interp="CONSTANT")

    # ---------- segmentos ----------
    casco, luz = mat_anel(), mat_luz(cor)
    ordem = ordem_segmentos()
    segs = []
    for k, (i, chega) in enumerate(zip(ordem, chegadas(ctx))):
        o, centro = segmento(f"anel_seg_{k:02d}", i, col, raiz, [casco, luz])
        # voa de fora para o lugar e cresce, em 1,2 s
        fora = centro * 1.35 + Vector((0, -40, 0))
        d = int(1.2 * fps)
        fr = list(range(chega - d - 1, chega + 1))
        vals = []
        for f in fr:
            u = util.ease_out_cubic(util.progresso(f, chega - d, chega))
            vals.append(tuple(fora.lerp(centro, u)))
        util.animar_vetor(o, "location", fr, vals)
        util.animar_vetor(o, "scale", [0, chega - d - 1, chega - d], [(0.0001,) * 3, (0.0001,) * 3, (1, 1, 1)], interp="CONSTANT")
        segs.append((o, chega))
    # luz de cada segmento (cor do objeto, canal r): fraca quando chega; os que já lá estão em setembro acendem-se
    # numa onda, pela ordem de construção; os que chegam depois acendem-se logo; tudo no máximo em dezembro
    acende_tudo = F(*ACENDE)
    pleno = dez + int(8 * fps)
    for k, (o, chega) in enumerate(segs):
        acende = acende_tudo + int(k * 0.06 * fps) if chega < acende_tudo else chega + int(0.4 * fps)
        chaves = [(0, 0.0), (chega, 0.03), (acende, 0.03), (acende + int(0.4 * fps), 2.2), (acende + int(1.5 * fps), 0.8)]
        if pleno > chaves[-1][0]:
            chaves.append((pleno, 1.0))
        util.animar(o, "color", [f for f, _ in chaves], [v for _, v in chaves], index=0)
    andaime(col, raiz, cor)

    # ---------- letreiro (julho) ----------
    pecas, mat_letras, mat_farol = letreiro(ctx, col, segs[0][0], cor)
    pf = max(F(*LETREIRO), segs[0][1] + int(1.5 * fps))
    # aparece de repente, como uma placa que se encaixa, e acende-se logo a seguir
    a = pf - int(0.45 * fps)
    for o in pecas:
        e0 = Vector(o.scale)
        fr = [0, a - 1] + list(range(a, a + 13))
        vs = [(0.0001,) * 3, (0.0001,) * 3] + [tuple(e0 * max(0.0001, util.ease_out_back(util.progresso(f, a, a + 12)))) for f in range(a, a + 13)]
        util.animar_vetor(o, "scale", fr, vs)
    util.animar(mat_letras.node_tree, 'nodes["Emission"].inputs[1].default_value', [pf - 1, pf + 3, pf + 6, pf + 9, pf + 16], [0.0, 14.0, 3.0, 12.0, 7.0])
    # os faróis piscam devagar depois de acesos
    fr, vs = [pf - 1, pf + 2], [0.0, 30.0]
    for f in range(pf + int(1.0 * fps), n, int(1.6 * fps)):
        fr += [f, f + 4, f + 10]
        vs += [30.0, 6.0, 30.0]
    util.animar(mat_farol.node_tree, 'nodes["Emission"].inputs[1].default_value', fr, vs)

    # ---------- luz do centro ----------
    mem, mat_mem = membrana(col, raiz, cor)
    mem.scale = (R - LARGURA / 2, 1, R - LARGURA / 2)
    # abre-se em dezembro, da borda para o centro; no fecho a nave atravessa-a (2 s) e a câmara logo a seguir
    # (entre 2,2 s e 2,4 s): um clarão curto quando o disco enche o ecrã, e depois só um brilho ténue
    fr = [0, F("m12", 2.0), F("m12", 11.0), F("fecho", 2.4), F("fecho", 3.0)]
    util.animar(mat_mem.node_tree, 'nodes["abertura"].outputs[0].default_value', fr, [0.0, 0.0, 1.0, 1.0, 0.3])
    fe = F("fecho", FECHO_ATRAVESSA)
    util.animar(mat_mem.node_tree, 'nodes["clarao"].outputs[0].default_value', [0, fe, fe + 5, fe + 12, fe + 16], [0.0, 0.0, 10.0, 10.0, 0.0])
    util.animar(mat_mem.node_tree, 'nodes["preenche"].outputs[0].default_value', [F("m12", 2.0), F("m12", 11.0)], [0.0, 1.0], interp="BEZIER")
    util.animar(mat_mem.node_tree, 'nodes["tempo"].outputs[0].default_value', [dez, n - 1], [0.0, 0.35 * (n - 1 - dez) / fps], interp="LINEAR")
    util.animar_vetor(mem, "scale", [0, F("m12", 1.9)], [(0.001, 1, 0.001), (R - 4, 1, R - 4)], interp="CONSTANT")
    ctx.anel = raiz
    primeiro = jun - 1

    def anel_mundo(f, local):
        """Ponto no referencial do anel (y = eixo, para longe da nave) em coordenadas do mundo."""
        loc, m = quadros[int(min(max(f, primeiro), n - 1))]
        return loc + m @ Vector(local)

    def anel_rot(f):
        return quadros[int(min(max(f, primeiro), n - 1))][1]

    ctx.anel_mundo = anel_mundo
    ctx.anel_rot = anel_rot
