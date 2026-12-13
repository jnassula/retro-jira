# Acontecimentos do porto ao longo do ano (o que não pertence a um só edifício):
#   junho: a obra do lugar 6 abre (vedação, bate-estacas, gruas-torre a subir), Santos Populares;
#   o letreiro com o nome do grupo do lugar 6 sobe com o terminal, andar a andar;
#   outubro: a grua principal (lugar 3) é trocada por uma maior, trazida numa barcaça, sem parar o porto;
#   novembro: chuva no turno da noite; dezembro: luzes de Natal e festa à porta do terminal;
#   luzes da noite (postes) e o comboio de contentores.

import math
import random

import bpy
from mathutils import Vector

from comum import ceu as ceu_comum
from comum import entregas, mover
from comum.geo import Malha, mat, mat_luz, vazio
from rc import util

from . import contentores as C
from . import layout as L


# ---------------------------------------------------------------- grua principal (outubro: troca por uma maior)


def grua_principal(ctx):
    F = ctx.F
    velha = ctx.gruas["lugar3"][0]
    minhas = sorted(velha["minhas"], key=lambda e: e["frame"])
    rotulo = ctx.curto("lugar3").upper() if ctx.tem_grupo("lugar3") else ""
    nova = C.sts("grua_lugar3_nova", ctx.col("gruas"), ctx.cores["lugar3"], rotulo, escala=1.08)
    nova["z_carro"] = L.Z0 + nova["carro"].location.z
    nova["topo"] = velha["topo"]
    ctx.grua_nova = nova
    # a velha serve as entregas até ao fim da sua última descida antes da troca; a nova, as seguintes
    troca = F("m10", 7.6)
    da_velha = [e for e in minhas if e["frame"] <= troca]
    da_nova = [e for e in minhas if e["frame"] > troca]
    params = lambda e: (e["pos"].x, e["pos"].y)
    n = ctx.n
    saida = (troca, troca + round(2.2 * ctx.fps))  # a velha rola para oeste e fica estacionada
    parque_x = -112.0
    pt = ctx.patios["lugar3"]
    repouso = (L.STS_X, pt["y0"] + pt["filas"] * L.PASSO_Y / 2)

    def vag(f, base, folga):
        k = util.clamp(folga / 45.0)
        return (base[0] + math.sin(f / 80.0) * 5.0 * k, base[1] + (math.sin(f / 37.0) * 0.5 + 0.5) * -38.0 * k)

    valores = {}

    def guardar(nome):
        def aplicar(frames, vals, zs):
            valores[nome] = (frames, vals, zs)

        return aplicar

    # sem entregas, cada grua fica em repouso por cima do pátio (e o carro vai ao navio, a descarregar)
    C.animar_grua(ctx, da_velha, params, velha["topo"], guardar("velha"), vaguear=vag, repouso=repouso)
    C.animar_grua(ctx, da_nova, params, nova["topo"], guardar("nova"), vaguear=vag, repouso=repouso)
    fr, vv, zv = valores["velha"]
    _, vn, zn = valores["nova"]
    vv, zv, vn, zn = list(vv), list(zv), list(vn), list(zn)
    # velha: depois da troca rola até ao parque e fica com o carro recolhido
    x0 = vv[min(saida[0], n - 1)][0]
    for f in range(min(saida[0], n), n):
        u = util.ease_in_out_sine(util.clamp((f - saida[0]) / (saida[1] - saida[0])))
        vv[f] = (x0 + (parque_x - x0) * u, 12.0)
        zv[f] = velha["topo"]
    # nova: em cima da barcaça até atracar; rola para norte para o cais; depois para oeste, sempre a 19 m da velha
    rola = (F("m10", 3.8), F("m10", 6.4))
    pronta = da_nova[0]["frame"] - C.QUEDA - 2 if da_nova else rola[1] + 60
    pronta = min(max(pronta, rola[1] + 1), n - 1)
    xa = vn[pronta][0]
    ys = []
    for f in range(n):
        if f < rola[0]:
            pb, _ = ctx.barcaca_mov.em(f)
            pos = (pb.x, pb.y - 18.5)
            vn[f] = (pos[0], 12.0)
            zn[f] = nova["topo"]
            ys.append(pos[1])
        elif f < rola[1]:
            u = util.ease_in_out_sine((f - rola[0]) / (rola[1] - rola[0]))
            vn[f] = (L.BARCACA_X, 12.0)
            zn[f] = nova["topo"]
            ys.append(-39.5 * (1 - u))
        elif f < pronta:
            u = util.ease_in_out_sine(util.clamp((f - rola[1]) / (pronta - rola[1])))
            x = L.BARCACA_X + (xa - L.BARCACA_X) * u
            x = max(x, vv[f][0] + 19.0)
            vn[f] = (x, 12.0 + (vn[pronta][1] - 12.0) * u)
            zn[f] = nova["topo"]
            ys.append(0.0)
        else:
            ys.append(0.0)
    C.aplicar_portico(velha, 0.0, velha["z_carro"])(fr, vv, zv)
    C.aplicar_portico(nova, 0.0, nova["z_carro"])(fr, vn, zn)
    util.animar(nova["raiz"], "location", fr, ys, index=1)
    util.animar(nova["raiz"], "location", [0], [L.Z0], index=2)
    mover.visivel(nova["raiz"], F("m09", 12.9))
    ctx.troca = dict(rola=rola, saida=saida, pronta=pronta)


# ---------------------------------------------------------------- obra do lugar 6 (junho)


def obra(ctx):
    F = ctx.F
    abre = L.abre_obra(ctx)
    # vedação e gruas-torre: só a partir de junho; as gruas sobem (telescópicas) nos primeiros segundos
    mover.visivel(ctx.vedacao, abre)
    for i, g in enumerate(ctx.gruas["lugar6"]):
        f0, f1 = L.gruas_obra(ctx, i)
        r = g["raiz"]
        mover.visivel(r, f0)
        util.animar(r, "scale", [0, f0, f1], [0.001, 0.001, 1.0], index=2, interp="BEZIER")
    # bate-estacas: torre com um martelo que sobe e cai; trabalha em junho e sai no fim do mês
    col = ctx.col("obra")
    pt = ctx.patios["lugar6"]
    x, y = pt["x0"] + 16.0, 10.0
    raiz = vazio("bate_estacas", col, loc=(x, y, L.Z0))
    amarelo = mat("grua_#E8B92F", "#E8B92F", rug=0.45, metal=0.3)
    escuro = mat("grua_escuro", (0.1, 0.1, 0.11), rug=0.6, metal=0.4)
    g = Malha()
    g.bloco(-3.0, 3.0, -2.5, 2.5, 0.0, 1.6, escuro)
    g.bloco(-2.2, 1.6, -2.0, 2.0, 1.6, 4.0, amarelo)
    g.trelica((2.4, 0, 1.6), (2.4, 0, 22.0), 0.8, 0.8, amarelo, passo=1.6, r=0.05)
    g.tubo((-1.0, 0, 4.0), (2.4, 0, 18.0), 0.15, amarelo)
    g.cilindro((3.6, 0, 0), 0.35, 1.0, mat("estaca", (0.5, 0.5, 0.48), rug=0.8), seg=10)
    g.objeto("bate_estacas_m", col, raiz)
    martelo = Malha()
    martelo.bloco(-0.6, 0.6, -0.6, 0.6, 0.0, 2.4, escuro)
    m = martelo.objeto("bate_estacas_martelo", col, raiz, loc=(3.6, 0, 9.0))
    fs, zs = [], []
    f = abre
    while f < F("m07", 0.0):
        fs += [f, f + 16, f + 20]
        zs += [9.0, 9.0, 1.2]
        f += 24
    util.animar(m, "location", fs, zs, index=2)
    mover.visivel(raiz, abre, F("m07", 0.0))
    # estacas que vão ficando cravadas (marcam o chão do terminal)
    est = Malha()
    em = mat("estaca", (0.5, 0.5, 0.48), rug=0.8)
    for i in range(6):
        for j in range(3):
            est.cilindro((pt["x0"] + 3 + i * 6.0, 12.8 + j * 6.5, L.Z0 - 0.5), 0.35, 1.3, em, seg=8)
    eo = est.objeto("estacas", col)
    mover.visivel(eo, abre + 40)
    ctx.bate_estacas = Vector((x, y, L.Z0))


def letreiro_obra(ctx):
    """Letreiro com o nome do grupo do lugar 6 na fachada do terminal: aparece quando o primeiro andar fica
    completo e sobe andar a andar (fica sempre no andar completo mais alto); brilha mais à noite e no Natal."""
    if not ctx.tem_grupo("lugar6"):
        return
    col = ctx.col("marcos")
    pt = ctx.patios["lugar6"]
    lista = sorted(ctx.por_patio["lugar6"], key=lambda e: e["frame"])
    por_andar = pt["baias"] * pt["filas"]
    if len(lista) < por_andar:
        return
    from .marcos import malha_texto

    m = mat_luz("letreiro_obra", ctx.cores["lugar6"], 3.0)
    largura = pt["baias"] * L.PASSO_X
    me = malha_texto(ctx.curto("lugar6").upper(), 1.9, largura - 4.0, extr=0.12)
    me.materials.append(m)
    xc = pt["x0"] + largura / 2
    o = util.objeto("letreiro_obra", me, col, (xc, pt["y0"] + 0.06, L.Z0 + 0.3))
    o.rotation_euler = (math.pi / 2, 0, 0)
    # o andar k fica completo quando pousa a última das suas entregas
    fs, zs = [0], [L.Z0 + 0.3]
    for k in range(min(pt["camadas_max"], len(lista) // por_andar)):
        f = lista[(k + 1) * por_andar - 1]["frame"]
        z = L.Z0 + k * L.CH + 0.3
        if k > 0:
            fs += [f, f + 16]
            zs += [zs[-1], z]
    util.animar(o, "location", fs, zs, index=2, interp="BEZIER")
    mover.visivel(o, lista[por_andar - 1]["frame"] + 4)
    nt = m.node_tree
    nos = util.Nos(nt)
    ctl = util.controlo_no(nos)
    f = nos.math("MULTIPLY_ADD", ctl.outputs["noite"], 5.0, nos.math("MULTIPLY_ADD", ctl.outputs["natal"], 6.0, 2.5))
    nt.links.new(f, nt.nodes["Principled BSDF"].inputs["Emission Strength"])
    ctx.letreiro_obra = o


# ---------------------------------------------------------------- festas


def fio_de(pontos, n, flecha):
    """Pontos ao longo de fios pendurados entre postes (catenária simples)."""
    out = []
    for a, b in zip(pontos, pontos[1:]):
        a, b = Vector(a), Vector(b)
        for i in range(n):
            u = (i + 0.5) / n
            p = a.lerp(b, u)
            p.z -= flecha * 4 * u * (1 - u)
            out.append(p)
    return out


def santos_populares(ctx):
    """Junho: bandeirinhas coloridas em fios sobre o cais, junto à obra e à torre."""
    col = ctx.col("festas")
    cores = [(0.9, 0.15, 0.15), (0.1, 0.55, 0.9), (0.95, 0.8, 0.1), (0.15, 0.7, 0.3), (0.95, 0.45, 0.1), (0.9, 0.3, 0.7)]
    mats = [mat(f"bandeirinha_{i}", c, rug=0.7) for i, c in enumerate(cores)]
    fio = mat("fio", (0.1, 0.1, 0.1), rug=0.6)
    g = Malha()
    linhas = [
        [(-150, 46, 30), (-82, 35, 30), (-30, 36, 30), (2, 46, 30), (40, 34, 30), (72, 60, 30)],
        [(-160, 4, 9), (-140, 4, 8), (-120, 4, 9), (-100, 4, 8), (-80, 4, 9)],
        [(66, 2, 9), (80, 2, 8), (96, 2, 9), (112, 2, 8), (130, 2, 9)],
    ]
    k = 0
    for lin in linhas:
        for a, b in zip(lin, lin[1:]):
            g.tubo(a, b, 0.03, fio, seg=3)
        for p in fio_de(lin, 22, 2.2 if lin[0][2] < 20 else 5.0):
            m = mats[k % len(mats)]
            g.poligono([(p.x - 0.35, p.y, p.z), (p.x + 0.35, p.y, p.z), (p.x, p.y, p.z - 0.8)], m)
            g.poligono([(p.x + 0.35, p.y + 0.01, p.z), (p.x - 0.35, p.y + 0.01, p.z), (p.x, p.y + 0.01, p.z - 0.8)], m)
            k += 1
    # postes baixos para os fios junto ao cais
    for lin in linhas[1:]:
        for x, y, z in lin:
            g.cilindro((x, y, L.Z0), 0.12, z - L.Z0, mat("poste", (0.6, 0.6, 0.62), rug=0.5, metal=0.6), seg=6)
    o = g.objeto("santos_populares", col)
    mover.visivel(o, ctx.F("m06", 0.0), ctx.F("m07", 0.0))


def natal(ctx):
    """Dezembro e fecho: fios de lâmpadas nas gruas, no terminal e no navio, uma árvore de luzes no cais e a luz
    da festa à porta do terminal."""
    col = ctx.col("festas")
    cores = [(1.0, 0.25, 0.15), (1.0, 0.8, 0.3), (0.25, 0.9, 0.4), (0.3, 0.55, 1.0), (1.0, 0.95, 0.85)]
    mats = []
    for i, c in enumerate(cores):
        m = mat_luz(f"natal_{i}", c, 14.0, noite=True, base=0.0, global_="natal")
        mats.append(m)
    g = Malha()
    k = 0

    def lampadas(pts, n=10, flecha=0.6):
        nonlocal k
        for p in fio_de(pts, n, flecha):
            g.esfera(tuple(p), 0.15, mats[k % len(mats)], seg=6)
            k += 1

    # terminal do lugar 6: contorno do topo e beirais dos andares (altura em dezembro)
    pt = ctx.patios["lugar6"]
    if ctx.por_patio["lugar6"]:
        cam = pt["camadas"]
        zt = L.Z0 + cam * L.CH + 0.1
        x0, x1 = pt["x0"], pt["x0"] + pt["baias"] * L.PASSO_X
        y0, y1 = pt["y0"] + 0.15, pt["y0"] + pt["filas"] * L.PASSO_Y - 0.25
        for a, b in (((x0, y0, zt), (x1, y0, zt)), ((x1, y0, zt), (x1, y1, zt)), ((x0, y0, zt), (x0, y1, zt))):
            lampadas([a, b], n=24, flecha=0.05)
        for andar in range(1, cam):
            z = L.Z0 + andar * L.CH
            lampadas([(x0, y0 - 0.2, z), (x1, y0 - 0.2, z)], n=22, flecha=0.4)
    # grua nova: lança
    sx = L.STS_X
    for dx in (-3.3, 3.3):
        lampadas([(sx + dx, -48.0, L.Z0 + 47.0), (sx + dx, 48.0, L.Z0 + 47.0)], n=50, flecha=0.1)
    # gruas-torre da obra: fio do topo da lança até ao chão (forma de árvore)
    for gr in ctx.gruas["lugar6"]:
        b = gr["raiz"].location
        h = gr["altura"]
        for ang in range(0, 360, 45):
            a = math.radians(ang)
            lampadas([(b.x, b.y, L.Z0 + h + 9), (b.x + 9 * math.cos(a), b.y + 9 * math.sin(a), L.Z0 + 0.5)], n=18, flecha=0.0)
    # árvore de luzes no cais, a oeste da obra (fora do caminho das carrinhas)
    cx, cy = 60.0, 12.0
    for i in range(220):
        u = i / 220
        a = u * 2 * math.pi * 9
        r = 4.6 * (1 - u)
        g.esfera((cx + r * math.cos(a), cy + r * math.sin(a), L.Z0 + 0.6 + u * 15.0), 0.2, mats[i % len(mats)], seg=6)
    g.esfera((cx, cy, L.Z0 + 16.2), 0.7, mat_luz("natal_estrela", (1.0, 0.85, 0.4), 30.0, noite=True, global_="natal"), seg=10)
    o = g.objeto("natal", col)
    mover.visivel(o, ctx.F("m11", 20.0))
    # navio D com luzes de proa a popa
    gn = Malha()
    k = 0
    for p in fio_de([(0, 62, 16), (0, -45, 26)], 60, 1.5):
        gn.esfera(tuple(p), 0.3, mats[k % len(mats)], seg=6)
        k += 1
    on = gn.objeto("natal_navio", col)
    on.parent = ctx.navio_d.children[0]
    mover.visivel(on, ctx.F("m11", 20.0))
    # luz quente da festa à porta do terminal (dezembro)
    d0 = ctx.F("m12", 0.0)
    luz = bpy.data.lights.new("luz_festa", "POINT")
    luz.color = (1.0, 0.78, 0.55)
    luz.shadow_soft_size = 3.0
    lo = util.objeto("luz_festa", luz, col, (L.ENTRADA_OBRA.x + 1.0, 4.0, L.Z0 + 6.5))
    util.animar(luz, "energy", [0, d0 - 1, d0 + 20], [0.0, 0.0, 2500.0], interp="BEZIER")


# ---------------------------------------------------------------- noite, chuva, comboio


def luzes_noite(ctx):
    """Energia das luzes reais (postes) a seguir o valor 'noite' do céu."""
    am = ctx.amostras_look
    fs = [a[0] for a in am]
    noite = [ceu_comum.valor(a, b, t, "noite") for _, a, b, t in am]
    for ld, e in ctx.luzes_noite:
        util.animar(ld, "energy", fs, [e * v for v in noite])


def chuva(ctx):
    """Novembro: chuva (riscos finos que caem) à volta do porto, com geometry nodes."""
    r = random.Random(5)
    n = 14000
    pts = []
    for i in range(n):
        x = r.uniform(-170, 150)
        y = r.uniform(-70, 100)
        pts.append((x, y, r.uniform(0, 1)))
    me = bpy.data.meshes.new("chuva")
    me.from_pydata([(x, y, 0) for x, y, _ in pts], [], [])
    a = me.attributes.new("fase", "FLOAT", "POINT")
    a.data.foreach_set("value", [f for _, _, f in pts])
    o = util.objeto("chuva", me, ctx.col("clima"))
    ng = bpy.data.node_groups.new("gn_chuva", "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    N, Lk = ng.nodes, ng.links
    ent, out = N.new("NodeGroupInput"), N.new("NodeGroupOutput")

    def m(op, x, y=None):
        nd = N.new("ShaderNodeMath")
        nd.operation = op
        for i, v in enumerate((x, y)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                nd.inputs[i].default_value = v
            else:
                Lk.new(v, nd.inputs[i])
        return nd.outputs[0]

    t = N.new("GeometryNodeInputSceneTime").outputs["Seconds"]
    fa = N.new("GeometryNodeInputNamedAttribute")
    fa.data_type = "FLOAT"
    fa.inputs["Name"].default_value = "fase"
    H = 70.0
    z = m("MULTIPLY", m("FLOORED_MODULO", m("ADD", m("MULTIPLY", fa.outputs["Attribute"], 1.0), m("MULTIPLY", t, -0.2)), 1.0), H)
    xyz = N.new("ShaderNodeCombineXYZ")
    Lk.new(z, xyz.inputs["Z"])
    sp = N.new("GeometryNodeSetPosition")
    Lk.new(ent.outputs[0], sp.inputs["Geometry"])
    Lk.new(xyz.outputs[0], sp.inputs["Offset"])
    risco = N.new("GeometryNodeMeshCube")
    risco.inputs["Size"].default_value = (0.025, 0.025, 1.4)
    inst = N.new("GeometryNodeInstanceOnPoints")
    Lk.new(sp.outputs[0], inst.inputs["Points"])
    Lk.new(risco.outputs[0], inst.inputs["Instance"])
    rot = N.new("ShaderNodeCombineXYZ")
    rot.inputs["X"].default_value = math.radians(8)
    er = N.new("FunctionNodeEulerToRotation")
    Lk.new(rot.outputs[0], er.inputs[0])
    Lk.new(er.outputs[0], inst.inputs["Rotation"])
    sm = N.new("GeometryNodeSetMaterial")
    mm = bpy.data.materials.new("chuva")
    mm.surface_render_method = "BLENDED"
    nt = mm.node_tree
    nt.nodes.clear()
    nos = util.Nos(nt)
    saida = nos.no("ShaderNodeOutputMaterial")
    em = nos.no("ShaderNodeEmission")
    em.inputs["Color"].default_value = (0.75, 0.82, 0.95, 1)
    em.inputs["Strength"].default_value = 0.6
    tr = nos.no("ShaderNodeBsdfTransparent")
    mix = nos.no("ShaderNodeMixShader")
    mix.inputs[0].default_value = 0.4
    nos.liga(tr.outputs[0], mix.inputs[1])
    nos.liga(em.outputs[0], mix.inputs[2])
    nos.liga(mix.outputs[0], saida.inputs["Surface"])
    sm.inputs["Material"].default_value = mm
    Lk.new(inst.outputs[0], sm.inputs["Geometry"])
    Lk.new(sm.outputs[0], out.inputs[0])
    md = o.modifiers.new("chuva", "NODES")
    md.node_group = ng
    o.visible_shadow = False
    mover.visivel(o, ctx.F("m11", 0.0), ctx.F("m12", 0.0))


def comboio(ctx):
    """Comboio de contentores na linha de trás: passa em novembro (e uma vez em setembro)."""
    col = ctx.col("vida")
    raiz = vazio("comboio", col)
    loco = mat("locomotiva", (0.85, 0.3, 0.08), rug=0.45, metal=0.3)
    g = Malha()
    g.bloco(-9, 9, -1.4, 1.4, L.Z0 + 0.8, L.Z0 + 4.4, loco)
    g.bloco(5, 8.8, -1.45, 1.45, L.Z0 + 2.6, L.Z0 + 3.8, mat("vidro_carro", (0.05, 0.07, 0.09), rug=0.05))
    g.esfera((9.05, 0, L.Z0 + 3.0), 0.25, mat_luz("farol_comboio", (1, 0.95, 0.8), 30.0, noite=True, base=3.0))
    r = random.Random(9)
    mats = [mat(f"carga_{i}", c, rug=0.6, metal=0.3) for i, c in enumerate([(0.45, 0.16, 0.1), (0.14, 0.2, 0.32), (0.5, 0.5, 0.5), (0.82, 0.82, 0.8), (0.18, 0.28, 0.2)])]
    for k in range(14):
        x = -12 - k * 14.0
        g.bloco(x - 6.6, x + 6.6, -1.2, 1.2, L.Z0 + 0.8, L.Z0 + 1.4, mat("grua_escuro", (0.1, 0.1, 0.11)))
        for d in (-3.2, 3.2):
            g.caixa((x + d, 0, L.Z0 + 1.4 + 1.3), (6.06, 2.44, 2.59), r.choice(mats))
    g.objeto("comboio_m", col, raiz)
    y = L.FERROVIA_Y
    F = ctx.F
    fs, xs = [0], [-700.0]
    for f0, f1 in ((F("m09", 2.0), F("m09", 15.0)), (F("m11", 1.0), F("m11", 11.0)), (F("m11", 11.5), F("m11", 21.0))):
        fs += [f0, f1]
        xs += [-700.0, 760.0]
    util.animar(raiz, "location", fs, xs, index=0)
    raiz.location.y = y


def construir(ctx):
    grua_principal(ctx)
    obra(ctx)
    letreiro_obra(ctx)
    santos_populares(ctx)
    natal(ctx)
    luzes_noite(ctx)
    chuva(ctx)
    comboio(ctx)
