# Um contentor por entrega, na cor do grupo, pousado por uma grua do pátio do seu lugar no frame em que o
# contador o conta. As gruas (pórticos nos pátios, a grua principal do lugar 3, gruas-torre na obra do lugar 6)
# movem-se de lugar em lugar ao ritmo das entregas e, nas pausas longas, continuam a trabalhar devagar.
# Com o pátio cheio, o contentor que ocupava o lugar encolhe e sai quando a grua traz o novo (atributo "sai").

import math

import bpy
from mathutils import Vector

from comum import entregas
from comum.geo import Malha, mat, mat_luz, vazio
from rc import util

from . import layout as L

QUEDA = 14
SOBE = 10  # frames para o spreader voltar ao alto depois de pousar


# ---------------------------------------------------------------- modelos


def material_contentor():
    m = bpy.data.materials.get("contentor")
    if m:
        return m
    m = bpy.data.materials.new("contentor")
    nt = m.node_tree
    nos = util.Nos(nt)
    b = nt.nodes["Principled BSDF"]
    cor = entregas.no_cor(nos, "cor")
    var = entregas.no_cor(nos, "var")
    brilho = entregas.no_cor(nos, "brilho")
    # tom ligeiramente diferente de contentor para contentor, e sujidade em baixo
    tom = nos.math("MULTIPLY_ADD", var.outputs["Fac"], 0.3, 0.78)
    esc = nos.no("ShaderNodeVectorMath", operation="SCALE")
    nos.liga(cor.outputs["Color"], esc.inputs[0])
    nos.liga(tom, esc.inputs["Scale"])
    base = esc.outputs[0]
    pos = nos.no("ShaderNodeTexCoord")
    sep = nos.no("ShaderNodeSeparateXYZ")
    nos.liga(pos.outputs["Object"], sep.inputs[0])
    sujo = nos.math("SUBTRACT", 1.0, nos.math("DIVIDE", sep.outputs["Z"], 1.2, clamp_=True))
    ruido = nos.no("ShaderNodeTexNoise")
    ruido.inputs["Scale"].default_value = 3.0
    nos.liga(pos.outputs["Object"], ruido.inputs["Vector"])
    sujo = nos.math("MULTIPLY", sujo, nos.math("MULTIPLY_ADD", ruido.outputs["Fac"], 0.6, 0.0))
    final = nos.mix("RGBA", nos.math("MULTIPLY", sujo, 0.5), base, (0.12, 0.1, 0.08, 1))
    nos.liga(final, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.55
    b.inputs["Metallic"].default_value = 0.35
    nos.liga(cor.outputs["Color"], b.inputs["Emission Color"])
    nos.liga(nos.math("MULTIPLY", brilho.outputs["Fac"], 6.0), b.inputs["Emission Strength"])
    return m


def modelo_contentor(nome, janela=False):
    """Contentor de 20 pés com a base no centro da origem: nervuras nos lados, cantos e portas em +x."""
    mc = material_contentor()
    ms = mat("contentor_ferragens", (0.12, 0.12, 0.13), rug=0.5, metal=0.6)
    g = Malha()
    hx, hy = L.CL / 2, L.CW / 2
    g.bloco(-hx + 0.08, hx - 0.08, -hy + 0.04, hy - 0.04, 0.1, L.CH - 0.08, mc)
    # nervuras dos lados compridos
    n = 22
    for i in range(n):
        x = -hx + 0.25 + (L.CL - 0.5) * (i + 0.5) / n
        for sy in (-1, 1):
            if janela and sy < 0 and abs(x) < hx - 0.6:
                continue
            g.caixa((x, sy * (hy - 0.02), L.CH / 2), (0.1, 0.06, L.CH - 0.3), mc)
    # cantos, vigas de cima e de baixo
    for sx in (-1, 1):
        for sy in (-1, 1):
            g.caixa((sx * (hx - 0.08), sy * (hy - 0.08), L.CH / 2), (0.17, 0.17, L.CH), mc)
    for z in (0.08, L.CH - 0.06):
        for sy in (-1, 1):
            g.caixa((0, sy * (hy - 0.06), z), (L.CL, 0.12, 0.16), mc)
        for sx in (-1, 1):
            g.caixa((sx * (hx - 0.06), 0, z), (0.12, L.CW, 0.16), mc)
    # portas: duas folhas e quatro barras de fecho
    g.caixa((hx - 0.03, 0, L.CH / 2), (0.05, L.CW - 0.3, L.CH - 0.35), mc)
    for yy in (-0.75, -0.3, 0.3, 0.75):
        g.cilindro((hx + 0.03, yy, 0.25), 0.025, L.CH - 0.5, ms, seg=6)
    if janela:
        # módulo do terminal: uma janela corrida virada a sul (−y), com luz lá dentro
        vidro = mat("modulo_vidro", (0.05, 0.08, 0.1), rug=0.05, metal=0.0, **{"Coat Weight": 1.0})
        luz = mat_luz("modulo_interior", (1.0, 0.82, 0.55), 2.2, noite=True, base=0.35)
        g.caixa((0, -hy + 0.01, 1.35), (L.CL - 1.2, 0.04, 1.6), vidro)
        g.caixa((0, -hy + 0.25, 1.35), (L.CL - 1.3, 0.02, 1.5), luz)
        g.caixa((0, -hy - 0.02, 0.5), (L.CL - 1.0, 0.1, 0.12), ms)
        g.caixa((0, -hy - 0.02, 2.2), (L.CL - 1.0, 0.1, 0.12), ms)
    col = bpy.context.scene.collection
    return g.objeto(nome, col)


def construir_contentores(ctx, por_patio):
    itens = []
    for b, lista in por_patio.items():
        cor = ctx.cor(b)
        for e in lista:
            g = ctx.gruas[b][e["grua"]]
            # as entregas do lugar 6 de antes da obra aparecem já no chão (sem grua): não descem
            queda = g["topo"] - L.CH - e["pos"].z if e["grua_pousa"] else 0.0
            h = abs(hash(e["chave"])) % 1000 / 1000.0
            itens.append(
                dict(
                    pos=e["pos"],
                    chega=e["frame"],
                    queda=queda,
                    rot=math.pi if (e["fila"] + e["camada"]) % 2 and b != "lugar6" else 0.0,
                    cor=cor,
                    tipo=1 if b == "lugar6" else 0,
                    var=h,
                    sai=e.get("sai"),
                )
            )
    modelos = [modelo_contentor("contentor"), modelo_contentor("modulo", janela=True)]
    o = entregas.construir(ctx, "contentores", itens, modelos, ctx.col("contentores"), frames=QUEDA)
    saem = sum(1 for it in itens if it["sai"] is not None)
    if saem:
        com_saida(o, itens)
    print(f"  {len(itens)} contentores" + (f" ({saem} despachados com o pátio cheio)" if saem else ""), flush=True)
    return o


def com_saida(o, itens, frames=6):
    """Acrescenta aos geometry nodes dos contentores o frame em que cada um sai (pátio cheio): encolhe nos
    `frames` anteriores e desaparece."""
    a = o.data.attributes.new("sai", "FLOAT", "POINT")
    a.data.foreach_set("value", [float(it["sai"]) if it["sai"] is not None else 1e9 for it in itens])
    ng = o.modifiers[0].node_group
    N, Lk = ng.nodes, ng.links
    tempo = N.new("GeometryNodeInputSceneTime").outputs["Frame"]
    at = N.new("GeometryNodeInputNamedAttribute")
    at.data_type = "FLOAT"
    at.inputs["Name"].default_value = "sai"

    def m(op, x, y, clamp=False):
        nd = N.new("ShaderNodeMath")
        nd.operation = op
        nd.use_clamp = clamp
        for i, v in enumerate((x, y)):
            if isinstance(v, (int, float)):
                nd.inputs[i].default_value = v
            else:
                Lk.new(v, nd.inputs[i])
        return nd.outputs[0]

    resta = m("SUBTRACT", at.outputs["Attribute"], tempo)
    k = m("DIVIDE", resta, float(frames), clamp=True)
    fica = m("GREATER_THAN", resta, 0.0)
    for inst in [n for n in N if n.bl_idname == "GeometryNodeInstanceOnPoints"]:
        le = next(l for l in ng.links if l.to_socket == inst.inputs["Scale"])
        Lk.new(m("MINIMUM", le.from_socket, k), inst.inputs["Scale"])
        ls = next(l for l in ng.links if l.to_socket == inst.inputs["Selection"])
        e = N.new("FunctionNodeBooleanMath")
        e.operation = "AND"
        Lk.new(ls.from_socket, e.inputs[0])
        Lk.new(fica, e.inputs[1])
        Lk.new(e.outputs[0], inst.inputs["Selection"])


# ---------------------------------------------------------------- gruas


def _mats_grua(cor_hex):
    return dict(
        cor=mat(f"grua_{cor_hex}", cor_hex, rug=0.45, metal=0.3),
        branco=mat("grua_branco", (0.85, 0.86, 0.87), rug=0.45, metal=0.3),
        escuro=mat("grua_escuro", (0.1, 0.1, 0.11), rug=0.6, metal=0.4),
        cabo=mat("grua_cabo", (0.05, 0.05, 0.05), rug=0.4, metal=0.8),
        vidro=mat("grua_vidro", (0.1, 0.14, 0.18), rug=0.05, **{"Coat Weight": 1.0}),
        luz=mat_luz("grua_luz", (1.0, 0.75, 0.35), 12.0, noite=True, base=0.0),
        aviso=mat_luz("grua_aviso", (1.0, 0.15, 0.08), 18.0, noite=True, base=2.0),
    )


def spreader(nome, col, pai, m):
    g = Malha()
    g.bloco(-L.CL / 2 - 0.1, L.CL / 2 + 0.1, -L.CW / 2, L.CW / 2, 0.0, 0.35, m["cor"])
    g.bloco(-1.0, 1.0, -0.6, 0.6, 0.35, 0.9, m["escuro"])
    for sx in (-1, 1):
        for sy in (-1, 1):
            g.cilindro((sx * (L.CL / 2 - 0.1), sy * (L.CW / 2 - 0.1), -0.08), 0.06, 0.1, m["escuro"], seg=6)
    return g.objeto(nome, col, pai)


def cabo(nome, col, pai, m, dx=(-0.7, 0.7)):
    """Cabos do carro ao spreader: malha de comprimento 1 a descer da origem (escala z = comprimento)."""
    g = Malha()
    for x in dx:
        for y in (-0.4, 0.4):
            g.tubo((x, y, 0), (x, y, -1), 0.03, m["cabo"], seg=4)
    return g.objeto(nome, col, pai)


def rtg(nome, col, largura_y, altura, cor_hex, robo=False):
    """Pórtico de pátio: duas pernas de cada lado (em y), vigas em cima ao longo de y, carro e spreader.
    Origem: centro, ao nível do cais. Anda em x; o carro anda em y; o spreader sobe e desce."""
    m = _mats_grua(cor_hex)
    raiz = vazio(nome, col)
    g = Malha()
    hy = largura_y / 2
    for sy in (-1, 1):
        y = sy * hy
        for sx in (-1, 1):
            x = sx * 3.6
            g.caixa((x, y, altura / 2), (0.7, 0.9, altura), m["cor"])
            # rodas (pneus) ou carris
            g.cilindro((x - 0.6, y, 0.55), 0.55, 1.2, m["escuro"], seg=10, eixo="X") if not robo else g.caixa((x, y, 0.3), (1.6, 1.0, 0.6), m["escuro"])
        g.caixa((0, y, 1.5), (7.9, 0.8, 0.8), m["cor"])
        g.caixa((0, y, altura - 0.4), (8.0, 1.0, 1.0), m["cor"])
    for sx in (-1, 1):
        g.caixa((sx * 2.4, 0, altura + 0.45), (0.6, largura_y + 1.0, 1.3), m["branco"] if not robo else m["cor"])
    # casa das máquinas num dos lados e luzes de trabalho
    g.caixa((0, hy + 0.2, altura + 1.6), (3.2, 2.4, 2.2), m["branco"])
    g.caixa((0, hy - 1.2, altura + 0.3), (0.6, 0.2, 0.2), m["luz"])
    g.caixa((0, -hy + 1.2, altura + 0.3), (0.6, 0.2, 0.2), m["luz"])
    g.esfera((0, hy + 0.2, altura + 2.85), 0.18, m["aviso"])
    if robo:
        # faixa de luz violeta (grua automática, sem cabine)
        g.caixa((0, -hy - 0.47, altura - 0.4), (7.0, 0.06, 0.25), mat_luz(f"robo_{cor_hex}", cor_hex, 6.0))
        g.caixa((0, hy + 0.47, altura - 0.4), (7.0, 0.06, 0.25), mat_luz(f"robo_{cor_hex}", cor_hex, 6.0))
    g.objeto(f"{nome}_estrutura", col, raiz)
    carro = vazio(f"{nome}_carro", col, raiz, (0, 0, altura - 0.2))
    gc = Malha()
    gc.bloco(-2.9, 2.9, -1.4, 1.4, 0.0, 1.5, m["branco"])
    if not robo:
        gc.bloco(-2.9, -1.4, -1.6, -0.2, -1.6, 0.0, m["branco"])  # cabine do operador
        gc.bloco(-2.85, -1.45, -1.65, -0.3, -1.4, -0.2, m["vidro"])
    gc.objeto(f"{nome}_carro_m", col, carro)
    cb = cabo(f"{nome}_cabo", col, carro, m)
    sp = vazio(f"{nome}_spreader", col, carro, (0, 0, -3))
    spreader(f"{nome}_spreader_m", col, sp, m)
    return dict(raiz=raiz, carro=carro, cabo=cb, spreader=sp, topo=altura - 0.2 - 1.2)


def sts(nome, col, cor_hex, rotulo, escala=1.0):
    """Grua principal (ship-to-shore): pórtico alto sobre dois carris (y = STS_TRILHOS), lança sobre a água.
    Origem: entre as pernas do lado de mar, ao nível do cais. Anda em x; o carro anda em y ao longo da lança.
    `rotulo`: letreiro na casa das máquinas (o nome curto do grupo; vazio = sem letreiro)."""
    m = _mats_grua(cor_hex)
    raiz = vazio(nome, col)
    g = Malha()
    y0, y1 = L.STS_TRILHOS
    alt = 38.0 * escala  # vigas do pórtico
    lanca = alt + 4.0
    for y in (y0, y1):
        for sx in (-1, 1):
            g.caixa((sx * 8.0, y, alt / 2), (1.4, 1.4, alt), m["cor"])
            g.caixa((sx * 8.0, y, 0.6), (3.2, 2.2, 1.2), m["escuro"])
        g.caixa((0, y, alt), (17.4, 1.6, 2.0), m["cor"])
        g.caixa((0, y, 9.0), (16.0, 1.0, 1.0), m["cor"])
        # contraventamento em X entre as pernas do mesmo carril (o vão entre os carris fica livre por cima do pátio)
        g.tubo((-8.0, y, 9.5), (8.0, y, alt - 1), 0.35, m["cor"])
        g.tubo((8.0, y, 9.5), (-8.0, y, alt - 1), 0.35, m["cor"])
    for sx in (-1, 1):
        g.caixa((sx * 8.0, (y0 + y1) / 2, alt), (1.6, y1 - y0, 2.0), m["cor"])
    # lança: duas vigas desde o mar (y = -48) até atrás (y = +48)
    for sx in (-1, 1):
        g.caixa((sx * 3.2, 0.0, lanca), (1.6, 96.0 * escala, 2.4), m["branco"])
    for yy in range(-46, 47, 8):
        g.caixa((0, yy * escala, lanca + 1.1), (6.4, 0.4, 0.3), m["branco"])
    # cavalete em A e tirantes para a ponta da lança
    apice = (0, y0 + 6, lanca + 22 * escala)
    for sx in (-1, 1):
        g.tubo((sx * 8.0, y0, alt), apice, 0.5, m["cor"])
        g.tubo((sx * 8.0, y1, alt), apice, 0.5, m["cor"])
        g.tubo((sx * 3.2, -46 * escala, lanca + 1), apice, 0.18, m["branco"])
        g.tubo((sx * 3.2, -24 * escala, lanca + 1), apice, 0.18, m["branco"])
        g.tubo((sx * 3.2, 44 * escala, lanca + 1), apice, 0.18, m["branco"])
    # casa das máquinas
    g.bloco(-5.5, 5.5, y1 - 2, y1 + 12, lanca + 1.2, lanca + 7.5, m["branco"])
    g.esfera(apice, 0.6, m["aviso"])
    for yy in (-44, -20, 20):
        g.caixa((0, yy * escala, lanca - 1.4), (1.2, 0.4, 0.3), m["luz"])
    g.objeto(f"{nome}_estrutura", col, raiz)
    t = None
    if rotulo:
        from .marcos import malha_texto

        letreiro = mat(f"letreiro_{cor_hex}", cor_hex, rug=0.4)
        me = malha_texto(rotulo, 4.2 * escala, 10.0 * escala, extr=0.15)
        t = util.objeto(f"{nome}_letreiro", me, col, (0, y1 - 2.2, lanca + 2.4))
        t.rotation_euler = (math.pi / 2, 0, 0)
        t.data.materials.append(letreiro)
        t.parent = raiz
    carro = vazio(f"{nome}_carro", col, raiz, (0, 0, lanca - 1.4))
    gc = Malha()
    gc.bloco(-2.8, 2.8, -2.2, 2.2, -1.0, 0.8, m["branco"])
    gc.bloco(-1.3, 1.3, -2.0, 0.2, -3.0, -1.0, m["branco"])
    gc.bloco(-1.25, 1.25, -2.05, -0.4, -2.8, -1.2, m["vidro"])
    gc.objeto(f"{nome}_carro_m", col, carro)
    cb = cabo(f"{nome}_cabo", col, carro, m)
    sp = vazio(f"{nome}_spreader", col, carro, (0, 0, -6))
    spreader(f"{nome}_spreader_m", col, sp, m)
    return dict(raiz=raiz, carro=carro, cabo=cb, spreader=sp, topo=lanca - 1.4 - 1.5, letreiro=t)


def torre(nome, col, altura, lanca, cor_hex):
    """Grua-torre da obra: mastro em treliça, lança que roda, carro ao longo da lança, gancho.
    Origem: pé do mastro. Roda em z (lança em +x); o carro anda em x; o gancho sobe e desce."""
    m = _mats_grua(cor_hex)
    amarelo = m["cor"]
    raiz = vazio(nome, col)
    g = Malha()
    g.bloco(-2.5, 2.5, -2.5, 2.5, 0.0, 1.2, mat("betao_claro", (0.55, 0.54, 0.52), rug=0.9))
    g.trelica((0, 0, 1.2), (0, 0, altura), 1.8, 1.8, amarelo, passo=2.2, r=0.06)
    g.objeto(f"{nome}_mastro", col, raiz)
    topo = vazio(f"{nome}_topo", col, raiz, (0, 0, altura))
    gt = Malha()
    gt.bloco(-1.3, 1.3, -1.3, 1.3, 0.0, 2.0, amarelo)
    gt.bloco(-2.2, -0.4, -1.4, 1.4, 0.3, 2.6, m["branco"])  # cabine
    gt.bloco(-2.25, -1.3, -1.45, 1.45, 1.2, 2.4, m["vidro"])
    gt.trelica((0, 0, 3.0), (lanca, 0, 3.0), 1.4, 1.6, amarelo, passo=2.4, r=0.05)
    gt.trelica((-lanca * 0.3, 0, 3.0), (0, 0, 3.0), 1.4, 1.2, amarelo, passo=2.4, r=0.05)
    gt.bloco(-lanca * 0.3, -lanca * 0.3 + 3.5, -1.0, 1.0, 1.2, 3.6, mat("betao_claro", (0.55, 0.54, 0.52), rug=0.9))
    gt.trelica((0, 0, 2.0), (0, 0, 9.0), 1.0, 1.0, amarelo, passo=1.8, r=0.05)
    for x in (lanca * 0.45, lanca * 0.95):
        gt.tubo((0, 0, 9.0), (x, 0, 3.8), 0.05, m["cabo"], seg=4)
    gt.tubo((0, 0, 9.0), (-lanca * 0.28, 0, 3.6), 0.05, m["cabo"], seg=4)
    gt.esfera((0, 0, 9.3), 0.3, m["aviso"])
    gt.esfera((lanca, 0, 3.9), 0.25, m["aviso"])
    gt.objeto(f"{nome}_lanca", col, topo)
    carro = vazio(f"{nome}_carro", col, topo, (lanca * 0.6, 0, 2.2))
    gc = Malha()
    gc.bloco(-0.8, 0.8, -0.9, 0.9, -0.3, 0.4, amarelo)
    gc.objeto(f"{nome}_carro_m", col, carro)
    cb = cabo(f"{nome}_cabo", col, carro, m, dx=(-0.15, 0.15))
    sp = vazio(f"{nome}_gancho", col, carro, (0, 0, -6))
    gg = Malha()
    gg.bloco(-0.4, 0.4, -0.3, 0.3, 0.0, 0.9, amarelo)
    # quatro lingas até aos cantos do contentor
    for sx in (-1, 1):
        for sy in (-1, 1):
            gg.tubo((0, 0, 0.0), (sx * (L.CL / 2 - 0.2), sy * (L.CW / 2 - 0.2), -3.2), 0.025, m["cabo"], seg=4)
    gg.objeto(f"{nome}_gancho_m", col, sp)
    return dict(raiz=raiz, topo_obj=topo, carro=carro, cabo=cb, spreader=sp, topo=altura + 2.2 - 3.6 - 2.0, altura=altura, lanca=lanca)


# ---------------------------------------------------------------- animação das gruas
#
# g["topo"] é sempre a altura (mundo) do topo de um contentor içado: é daí que cada contentor desce.


def animar_grua(ctx, lista, params, alto, aplicar, vaguear=None, repouso=None):
    """Anima uma grua a servir as suas entregas. params(e) → valores das juntas para pousar a entrega e;
    aplicar(frames, valores, z_topo_contentor) grava as chaves. Entre entregas desliza de um lugar para o
    seguinte; nas pausas longas, vaguear(f, base, folga) dá um vaivém lento (a grua continua a trabalhar).
    Sem entregas, fica o ano todo em `repouso` (valores das juntas), a vaguear."""
    frames = list(range(0, ctx.n))
    if not lista:
        if repouso is not None:
            vals = [vaguear(f, repouso, 1e9) if vaguear else repouso for f in frames]
            aplicar(frames, vals, [alto] * len(frames))
        return
    lista = sorted(lista, key=lambda e: e["frame"])
    P = [params(e) for e in lista]
    vals, zs = [], []
    k = -1
    for f in frames:
        while k + 1 < len(lista) and lista[k + 1]["frame"] - QUEDA <= f:
            k += 1
        if k < 0:
            base = P[0]
            if vaguear:
                base = vaguear(f, base, lista[0]["frame"] - QUEDA - f)
            vals.append(base)
            zs.append(alto)
            continue
        e = lista[k]
        L_ = e["frame"]
        topo_c = e["pos"].z + L.CH
        if f <= L_:
            vals.append(P[k])
            zs.append(topo_c + entregas.descida(f, L_, alto - topo_c, QUEDA))
            continue
        r = util.ease_in_out_sine(util.clamp((f - L_) / SOBE))
        zs.append(topo_c + (alto - topo_c) * r)
        if k + 1 < len(lista):
            a = L_ + SOBE // 2
            b = lista[k + 1]["frame"] - QUEDA
            if b - a < 2:
                a = b - 2
            u = util.ease_in_out_sine(util.clamp((f - a) / (b - a)))
            base = tuple(p0 + (p1 - p0) * u for p0, p1 in zip(P[k], P[k + 1]))
            if vaguear and b - a > 90:
                base = vaguear(f, base, min(f - L_, b - f))
        else:
            base = P[k]
            if vaguear:
                base = vaguear(f, base, f - L_)
        vals.append(base)
    aplicar(frames, vals, zs)


def aplicar_portico(g, y_ref, z_carro):
    """Pórtico (pátio ou grua principal): raiz anda em x, carro em y, spreader em z (origem = base do spreader)."""

    def aplicar(frames, vals, zs):
        util.animar(g["raiz"], "location", frames, [v[0] for v in vals], index=0)
        util.animar(g["carro"], "location", frames, [v[1] - y_ref for v in vals], index=1)
        loc = [z - z_carro for z in zs]
        util.animar(g["spreader"], "location", frames, loc, index=2)
        util.animar(g["cabo"], "scale", frames, [max(0.01, -z - 0.9) for z in loc], index=2)

    return aplicar


def construir_gruas(ctx, por_patio):
    """Cria as gruas de cada pátio (ctx.gruas[bairro] = [dict])."""
    col = ctx.col("gruas")
    ctx.gruas = {}
    pt = ctx.patios["lugar6"]
    torres = ((pt["x0"] + 4.0, 40.0), (pt["x0"] + 29.0, 40.0), (pt["x0"] + 42.0, 22.0))
    for b, p in ctx.patios.items():
        cam = p["camadas"] + 1  # folga por cima do contentor mais alto
        cor = ctx.cores[b]
        largura = p["filas"] * L.PASSO_Y + 3.0
        yc = p["y0"] + p["filas"] * L.PASSO_Y / 2
        gs = []
        for i, baias in enumerate(L.setores(p)):
            nome = f"grua_{b}_{i}"
            if p["grua"] in ("rtg", "asc"):
                alt = (cam + 1.6) * L.CH + 2.0
                g = rtg(nome, col, largura, alt, cor, robo=p["grua"] == "asc")
                g["raiz"].location = (p["x0"] + (baias[0] + 0.5) * L.PASSO_X, yc, L.Z0)
                g["z_carro"] = L.Z0 + g["carro"].location.z
                g["topo"] = g["z_carro"] - 1.55
                g["y_ref"] = yc
            elif p["grua"] == "sts":
                g = sts(nome, col, cor, ctx.curto(b).upper() if ctx.tem_grupo(b) else "")
                g["raiz"].location = (L.STS_X, 0.0, L.Z0)
                g["z_carro"] = L.Z0 + g["carro"].location.z
                g["topo"] = g["z_carro"] - 1.55 - 4.0
                g["y_ref"] = 0.0
            else:
                alt = (cam + 4) * L.CH + 14.0 + i * 4.5
                g = torre(nome, col, alt, 34.0, "#E8B92F")
                x, y = torres[i]
                g["raiz"].location = (x, y, L.Z0)
                g["z_carro"] = L.Z0 + alt + 2.2
                g["topo"] = g["z_carro"] - 2.0 - 3.2
            g["baias"] = baias
            gs.append(g)
        ctx.gruas[b] = gs
    return ctx.gruas


def animar_gruas(ctx, por_patio):
    for b, p in ctx.patios.items():
        # só as entregas que uma grua pousa (as do lugar 6 de antes da obra já aparecem no chão)
        lista = [e for e in por_patio[b] if e["grua_pousa"]]
        for i, g in enumerate(ctx.gruas[b]):
            minhas = [e for e in lista if e["grua"] == i]
            if p["grua"] in ("rtg", "asc"):
                yc = g["y_ref"]
                xs = [p["x0"] + (bb + 0.5) * L.PASSO_X for bb in g["baias"]]

                def vag(f, base, folga, xs=xs, i=i):
                    # nas pausas: vaivém lento ao longo do setor
                    k = util.clamp(folga / 45.0)
                    dx = math.sin(f / 70.0 + i * 1.7) * (xs[-1] - xs[0] + 4) * 0.25 * k
                    dy = math.sin(f / 41.0 + i) * 2.5 * k
                    return (base[0] + dx, base[1] + dy)

                repouso = ((xs[0] + xs[-1]) / 2, yc)
                animar_grua(ctx, minhas, lambda e: (e["pos"].x, e["pos"].y), g["topo"], aplicar_portico(g, yc, g["z_carro"]), vaguear=vag, repouso=repouso)
            elif p["grua"] == "sts":
                g["minhas"] = minhas  # a grua principal é animada em eventos.py (troca de outubro)
            else:
                animar_torre(ctx, g, minhas)


def animar_torre(ctx, g, minhas):
    base = g["raiz"].location.copy()

    def params(e):
        d = e["pos"] - base
        return (math.atan2(d.y, d.x), max(4.0, min(g["lanca"] - 1.0, d.xy.length)))

    def aplicar(frames, vals, zs):
        angs = []
        prev = None
        for v in vals:
            a = v[0]
            if prev is not None:
                while a - prev > math.pi:
                    a -= 2 * math.pi
                while a - prev < -math.pi:
                    a += 2 * math.pi
            prev = a
            angs.append(a)
        util.animar(g["topo_obj"], "rotation_euler", frames, angs, index=2)
        util.animar(g["carro"], "location", frames, [v[1] for v in vals], index=0)
        loc = [z + 3.2 - g["z_carro"] for z in zs]  # o gancho fica 3,2 m acima do topo do contentor (lingas)
        util.animar(g["spreader"], "location", frames, loc, index=2)
        util.animar(g["cabo"], "scale", frames, [max(0.01, -z) for z in loc], index=2)

    def vag(f, b, folga):
        k = util.clamp(folga / 45.0)
        return (b[0] + math.sin(f / 90.0 + base.x) * 0.5 * k, b[1] + math.sin(f / 53.0) * 6 * k)

    # sem entregas: a lança aponta para o meio do terreno do terminal
    pt = ctx.patios["lugar6"]
    meio = Vector((pt["x0"] + pt["baias"] * L.PASSO_X / 2, pt["y0"] + pt["filas"] * L.PASSO_Y / 2, 0.0)) - base
    repouso = (math.atan2(meio.y, meio.x), max(4.0, min(g["lanca"] - 1.0, meio.xy.length)))
    animar_grua(ctx, minhas, params, g["topo"], aplicar, vaguear=vag, repouso=repouso)
