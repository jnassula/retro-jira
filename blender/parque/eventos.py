# Clima e festas: serpentinas de Carnaval (fevereiro), folhas no chão (outubro e novembro), chuva (novembro),
# luzes da noite e o fogo de artifício do fecho, com o último foguete a desenhar o ano seguinte no céu.

import math
import random
import zlib

import bpy
from mathutils import Vector

from comum import ceu as ceu_comum
from comum import mover
from comum.geo import Malha, mat, mat_luz
from rc import util

from . import layout as L

CORES_FOGO = [(1.0, 0.35, 0.2), (1.0, 0.8, 0.3), (0.3, 1.0, 0.5), (0.35, 0.6, 1.0), (0.8, 0.45, 1.0), (1.0, 0.95, 0.85), (0.2, 0.9, 0.85)]


def carnaval(ctx):
    F = ctx.F
    col = ctx.col("festas")
    cores = [(0.95, 0.3, 0.6), (0.3, 0.8, 0.95), (0.98, 0.85, 0.2), (0.4, 0.9, 0.4), (0.95, 0.5, 0.2)]
    mats = [mat(f"serp_carnaval_{i}", c, rug=0.5) for i, c in enumerate(cores)]
    r = random.Random(2)
    g = Malha()
    pr = L.PRACA
    for k in range(14):
        a = 2 * math.pi * k / 14
        topo = pr + Vector((16 * math.cos(a), 16 * math.sin(a), 6.0))
        g.cilindro((topo.x, topo.y, L.Z0), 0.08, 6.0, mat("poste_fio", (0.3, 0.3, 0.32)), seg=6)
        alvo = pr + Vector((0, 0, 8.0))
        n = 30
        m = mats[k % len(mats)]
        pts = []
        for i in range(n + 1):
            u = i / n
            p = topo.lerp(alvo, u)
            p.z -= 2.2 * 4 * u * (1 - u)
            p += Vector((0.25 * math.sin(u * 40), 0.25 * math.cos(u * 40), 0.0))
            pts.append(p)
        for p, q in zip(pts, pts[1:]):
            g.tubo(p, q, 0.05, m, seg=4)
    # papelinhos no chão
    for i in range(700):
        x, y = pr.x + r.uniform(-18, 18), pr.y + r.uniform(-18, 18)
        g.caixa((x, y, L.Z0 + 0.04), (0.12, 0.12, 0.01), mats[i % len(mats)], rot=r.uniform(0, 3))
    o = g.objeto("carnaval", col)
    mover.visivel(o, F("m02", 0.0), F("m03", 0.0))


def folhas(ctx):
    F = ctx.F
    col = ctx.col("festas")
    cores = [(0.75, 0.38, 0.08), (0.85, 0.55, 0.12), (0.6, 0.25, 0.08), (0.9, 0.7, 0.2)]
    mats = [mat(f"folha_{i}", c, rug=0.8) for i, c in enumerate(cores)]
    r = random.Random(14)
    g = Malha()
    for i in range(3200):
        x, y = r.uniform(-120, 120), r.uniform(-75, 112)
        a = r.uniform(0, 6.28)
        s = r.uniform(0.12, 0.22)
        p = [(x + s * math.cos(a + k * math.pi / 2) * (1.6 if k % 2 == 0 else 0.7), y + s * math.sin(a + k * math.pi / 2) * (1.6 if k % 2 == 0 else 0.7), L.Z0 + 0.05) for k in range(4)]
        g.poligono(p, mats[i % len(mats)])
    o = g.objeto("folhas_chao", col)
    mover.visivel(o, F("m10", 0.0), F("m12", 0.0))


def _gn_fogo():
    """Rebentamento: cada ponto (direção unitária) afasta-se do centro e cai um pouco. Os parâmetros vêm de
    atributos dos pontos (inicio, raio, gravidade, tamanho), escritos por rebentamento()."""
    ng = bpy.data.node_groups.get("gn_fogo")
    if ng:
        return ng
    ng = bpy.data.node_groups.new("gn_fogo", "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    N, Lk = ng.nodes, ng.links
    ent, out = N.new("NodeGroupInput"), N.new("NodeGroupOutput")

    def m(op, a, b=None):
        nd = N.new("ShaderNodeMath")
        nd.operation = op
        for i, v in enumerate((a, b)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                nd.inputs[i].default_value = v
            else:
                Lk.new(v, nd.inputs[i])
        return nd.outputs[0]

    def attr(nome):
        nd = N.new("GeometryNodeInputNamedAttribute")
        nd.data_type = "FLOAT"
        nd.inputs["Name"].default_value = nome
        return nd.outputs["Attribute"]

    t = m("SUBTRACT", N.new("GeometryNodeInputSceneTime").outputs["Frame"], attr("inicio"))
    tc = m("MAXIMUM", t, 0.0)
    # expansão rápida que abranda: r = R (1 - e^(-t/7))
    e = m("SUBTRACT", 1.0, m("EXPONENT", m("DIVIDE", m("MULTIPLY", tc, -1.0), 7.0)))
    pos = N.new("GeometryNodeInputPosition").outputs[0]
    esc = N.new("ShaderNodeVectorMath")
    esc.operation = "SCALE"
    Lk.new(pos, esc.inputs[0])
    Lk.new(m("MULTIPLY", e, attr("raio")), esc.inputs["Scale"])
    queda = N.new("ShaderNodeCombineXYZ")
    Lk.new(m("MULTIPLY", m("MULTIPLY", tc, tc), m("MULTIPLY", attr("gravidade"), -0.0015)), queda.inputs["Z"])
    soma = N.new("ShaderNodeVectorMath")
    soma.operation = "ADD"
    Lk.new(esc.outputs[0], soma.inputs[0])
    Lk.new(queda.outputs[0], soma.inputs[1])
    sp = N.new("GeometryNodeSetPosition")
    Lk.new(ent.outputs[0], sp.inputs["Geometry"])
    Lk.new(soma.outputs[0], sp.inputs["Position"])
    bola = N.new("GeometryNodeMeshIcoSphere")
    bola.inputs["Subdivisions"].default_value = 1
    bola.inputs["Radius"].default_value = 1.0
    inst = N.new("GeometryNodeInstanceOnPoints")
    Lk.new(sp.outputs[0], inst.inputs["Points"])
    Lk.new(bola.outputs["Mesh"], inst.inputs["Instance"])
    Lk.new(attr("tamanho"), inst.inputs["Scale"])
    # só existe depois de rebentar
    Lk.new(m("GREATER_THAN", t, -0.5), inst.inputs["Selection"])
    mt = N.new("GeometryNodeSetMaterial")
    Lk.new(inst.outputs[0], mt.inputs["Geometry"])
    mt.inputs["Material"].default_value = material_fogo()
    Lk.new(mt.outputs[0], out.inputs[0])
    return ng


def material_fogo():
    m = bpy.data.materials.get("fogo")
    if m:
        return m
    m = bpy.data.materials.new("fogo")
    nt = m.node_tree
    nos = util.Nos(nt)
    b = nt.nodes["Principled BSDF"]
    info = nos.no("ShaderNodeObjectInfo")
    nos.liga(info.outputs["Color"], b.inputs["Base Color"])
    nos.liga(info.outputs["Color"], b.inputs["Emission Color"])
    nos.liga(nos.math("MULTIPLY", info.outputs["Alpha"], 60.0), b.inputs["Emission Strength"])
    return m


def rebentamento(ctx, nome, centro, inicio, cor, raio=14.0, n=140, pontos=None, gravidade=1.0, tamanho=0.16, dura=55):
    col = ctx.col("fogo")
    r = random.Random(zlib.crc32(nome.encode()) & 0xFFFF)  # o mesmo em cada construção
    if pontos is None:
        pontos = []
        for i in range(n):
            z = r.uniform(-1, 1)
            a = r.uniform(0, 2 * math.pi)
            s = math.sqrt(1 - z * z)
            k = r.uniform(0.85, 1.0)
            pontos.append((s * math.cos(a) * k, s * math.sin(a) * k, z * k))
    me = bpy.data.meshes.new(nome)
    me.from_pydata(pontos, [], [])
    for k, v in (("inicio", inicio), ("raio", raio), ("gravidade", gravidade), ("tamanho", tamanho)):
        at = me.attributes.new(k, "FLOAT", "POINT")
        at.data.foreach_set("value", [float(v)] * len(pontos))
    o = util.objeto(nome, me, col, tuple(centro))
    md = o.modifiers.new("fogo", "NODES")
    md.node_group = _gn_fogo()
    o.color = (*cor, 1.0)
    util.animar(o, "color", [inicio - 1, inicio, inicio + dura * 0.35, inicio + dura], [0.0, 1.0, 0.7, 0.0], index=3, interp="BEZIER")
    mover.visivel(o, inicio - 1, inicio + dura + 2)
    # foguete a subir até ao ponto do rebentamento
    g = Malha()
    g.esfera((0, 0, 0), 0.25, mat_luz("foguete", (1.0, 0.85, 0.6), 30.0), seg=6)
    f = g.objeto(f"{nome}_foguete", col)
    base = Vector((centro.x + r.uniform(-6, 6), centro.y + 10, L.Z0))
    util.animar_vetor(f, "location", [inicio - 24, inicio], [tuple(base), tuple(centro)], interp="BEZIER")
    mover.visivel(f, inicio - 24, inicio)
    # clarão
    luz = bpy.data.lights.new(f"{nome}_luz", "POINT")
    luz.color = cor
    luz.shadow_soft_size = 4.0
    lo = bpy.data.objects.new(f"{nome}_luz", luz)
    col.objects.link(lo)
    lo.location = tuple(centro)
    util.animar(luz, "energy", [inicio - 1, inicio, inicio + 6, inicio + 30], [0.0, 400000.0, 180000.0, 0.0], interp="BEZIER")
    return o


def fogo_de_artificio(ctx):
    F = ctx.F
    r = random.Random(27)
    tempos = [0.8, 1.3, 1.6, 2.3, 2.6, 3.1, 3.8, 4.2, 4.6, 5.5, 5.8, 6.3, 7.4, 7.7, 8.2, 9.1, 9.4, 9.9, 10.7, 11.0, 11.4, 12.1, 12.4, 12.7,
              15.6, 16.0, 16.6, 17.5, 17.9, 18.6, 19.5, 19.8, 20.4, 21.2, 21.5]
    for k, t in enumerate(tempos):
        c = Vector((r.uniform(-40, 120), r.uniform(70, 125), r.uniform(75, 125)))
        rebentamento(ctx, f"fogo_{k:02d}", c, F("fecho", t), CORES_FOGO[k % len(CORES_FOGO)], raio=r.uniform(14, 22), n=r.randint(180, 260), tamanho=0.2)
    # o último foguete desenha o ano seguinte no céu
    me = util.texto_malha(str(ctx.ano + 1), util.fonte(800), tamanho=26.0, extrusao=0.0)
    pts = []
    vs = [v.co.copy() for v in me.vertices]
    for e in me.edges:
        a, b = vs[e.vertices[0]], vs[e.vertices[1]]
        d = (b - a).length
        n = max(1, int(d / 0.9))
        for i in range(n):
            p = a.lerp(b, i / n)
            pts.append(p)
    bpy.data.meshes.remove(me)
    # o texto está no plano xy: põe-se de pé (plano xz), virado para a câmara
    cx = sum(p.x for p in pts) / len(pts)
    cy = sum(p.y for p in pts) / len(pts)
    pts = [(p.x - cx, 0.0, p.y - cy) for p in pts]
    escala = max(abs(p[0]) for p in pts)
    pts = [(x / escala, y, z / escala) for x, y, z in pts]
    centro = Vector((44.0, 120.0, 105.0))
    rebentamento(ctx, "fogo_ano_novo", centro, F("fecho", 13.9), (1.0, 0.85, 0.45), raio=escala, pontos=pts, gravidade=0.05, tamanho=0.32, dura=200)


def luzes_noite(ctx):
    """Energia das luzes reais (postes) a seguir o valor 'noite' do céu."""
    am = ctx.amostras_look
    fs = [a[0] for a in am]
    noite = [ceu_comum.valor(a, b, t, "noite") for _, a, b, t in am]
    for ld, e in ctx.luzes_noite:
        util.animar(ld, "energy", fs, [e * v for v in noite])


def chuva(ctx):
    """Novembro: chuva (riscos finos que caem) sobre o parque, com geometry nodes."""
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


def construir(ctx):
    carnaval(ctx)
    folhas(ctx)
    chuva(ctx)
    fogo_de_artificio(ctx)


def luzes(ctx):
    luzes_noite(ctx)
