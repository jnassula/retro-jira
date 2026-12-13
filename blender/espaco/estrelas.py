# Uma estrela por entrega, na cor do seu grupo, a acender-se perto da nave no frame em que o contador a conta.
# Ficam para trás ao longo da rota: no fecho, vistas de longe, desenham o braço da galáxia do ano.
# Tudo num só objeto com geometry nodes: cada ponto guarda o frame em que acende e a cor.
# Não há posições contadas: com mil e quinhentas entregas são só mais pontos (cada um no seu sítio, ao acaso
# pela chave do Jira, à frente da nave no instante em que acende).

import hashlib
import math
import random

import bpy

from rc import util

RAIO = 1.7


def aleatorio(chave):
    h = int(hashlib.md5(chave.encode()).hexdigest()[:8], 16)
    return random.Random(h)


def posicoes(ctx):
    rota = ctx.rota
    pts = []
    for e in ctx.cena["entregas"]:
        r = aleatorio(e["chave"])
        f = e["frame"]
        lado = r.choice((-1, 1))
        local = (
            lado * r.uniform(28, 170),
            r.uniform(50, 260),
            r.uniform(-45, 70),
        )
        pts.append((rota.mundo(f, local), f, util.hex_rgb(ctx.cores[e["bairro"]])))
    return pts


def material():
    m = bpy.data.materials.new("estrela")
    nt = m.node_tree
    nt.nodes.clear()
    N, L = nt.nodes, nt.links
    out = N.new("ShaderNodeOutputMaterial")
    em = N.new("ShaderNodeEmission")
    L.new(em.outputs[0], out.inputs["Surface"])
    cor = N.new("ShaderNodeAttribute")
    cor.attribute_type = "INSTANCER"
    cor.attribute_name = "cor"
    br = N.new("ShaderNodeAttribute")
    br.attribute_type = "INSTANCER"
    br.attribute_name = "brilho"
    lw = N.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.5
    face = N.new("ShaderNodeMath")
    face.operation = "POWER"
    L.new(lw.outputs["Facing"], face.inputs[0])
    face.inputs[1].default_value = 1.0
    inv = N.new("ShaderNodeMath")
    inv.operation = "SUBTRACT"
    inv.inputs[0].default_value = 1.0
    L.new(face.outputs[0], inv.inputs[1])
    m1 = N.new("ShaderNodeMath")
    m1.operation = "MULTIPLY"
    L.new(br.outputs["Fac"], m1.inputs[0])
    m1.inputs[1].default_value = 22.0
    m2 = N.new("ShaderNodeMath")
    m2.operation = "MULTIPLY"
    L.new(m1.outputs[0], m2.inputs[0])
    L.new(inv.outputs[0], m2.inputs[1])
    L.new(m2.outputs[0], em.inputs["Strength"])
    # o centro puxa um pouco para branco, o resto fica com a cor do grupo
    tinta = N.new("ShaderNodeMath")
    tinta.operation = "MULTIPLY_ADD"
    tinta.use_clamp = True
    L.new(face.outputs[0], tinta.inputs[0])
    tinta.inputs[1].default_value = 1.6
    tinta.inputs[2].default_value = 0.45
    mix = N.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    L.new(tinta.outputs[0], mix.inputs[0])
    mix.inputs[6].default_value = (1.0, 0.97, 0.92, 1)
    L.new(cor.outputs["Color"], mix.inputs[7])
    L.new(mix.outputs[2], em.inputs["Color"])
    return m


def gn(mat):
    ng = bpy.data.node_groups.new("gn_estrelas", "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    N, L = ng.nodes, ng.links
    ent = N.new("NodeGroupInput")
    out = N.new("NodeGroupOutput")

    def m(op, a, b=None):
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

    tempo = N.new("GeometryNodeInputSceneTime")
    ac = N.new("GeometryNodeInputNamedAttribute")
    ac.data_type = "FLOAT"
    ac.inputs["Name"].default_value = "acende"
    idx = N.new("GeometryNodeInputIndex")
    t = m("SUBTRACT", tempo.outputs["Frame"], ac.outputs["Attribute"])
    vivo = m("GREATER_THAN", t, -0.5)
    tp = m("MAXIMUM", t, 0.0)
    cresce = m("POWER", m("MINIMUM", m("DIVIDE", tp, 4.0), 1.0), 0.5)
    pico = m("ADD", 1.0, m("MULTIPLY", 1.4, m("EXPONENT", m("DIVIDE", tp, -8.0))))
    cintila = m("ADD", 1.0, m("MULTIPLY", 0.08, m("SINE", m("ADD", m("MULTIPLY", tempo.outputs["Frame"], 0.13), m("MULTIPLY", idx.outputs[0], 1.7)))))
    # "ampliar": no fecho, vistas de muito longe, as estrelas crescem para a galáxia se ler (animado em galaxia.py)
    amp = N.new("ShaderNodeValue")
    amp.name = "ampliar"
    amp.outputs[0].default_value = 1.0
    escala = m("MULTIPLY", m("MULTIPLY", m("MULTIPLY", cresce, pico), cintila), m("MULTIPLY", m("MULTIPLY", vivo, RAIO), amp.outputs[0]))
    brilho = m("ADD", 1.0, m("MULTIPLY", 6.0, m("EXPONENT", m("DIVIDE", tp, -5.0))))

    ico = N.new("GeometryNodeMeshIcoSphere")
    ico.inputs["Radius"].default_value = 1.0
    ico.inputs["Subdivisions"].default_value = 2
    sm = N.new("GeometryNodeSetShadeSmooth")
    L.new(ico.outputs["Mesh"], sm.inputs["Geometry"])
    inst = N.new("GeometryNodeInstanceOnPoints")
    L.new(ent.outputs[0], inst.inputs["Points"])
    L.new(sm.outputs[0], inst.inputs["Instance"])
    L.new(escala, inst.inputs["Scale"])
    L.new(vivo, inst.inputs["Selection"])
    guarda = N.new("GeometryNodeStoreNamedAttribute")
    guarda.data_type = "FLOAT"
    guarda.domain = "INSTANCE"
    guarda.inputs["Name"].default_value = "brilho"
    L.new(inst.outputs[0], guarda.inputs["Geometry"])
    L.new(brilho, guarda.inputs["Value"])
    sm2 = N.new("GeometryNodeSetMaterial")
    sm2.inputs["Material"].default_value = mat
    L.new(guarda.outputs[0], sm2.inputs["Geometry"])
    L.new(sm2.outputs[0], out.inputs[0])
    return ng


def poeira(ctx):
    """Poeira fina à volta da rota: pontos muito ténues que passam pela câmara e dão a noção de velocidade."""
    rota = ctx.rota
    r = random.Random(11)
    me = bpy.data.meshes.new("poeira")
    vs, tg = [], []
    n = 9000
    for i in range(n):
        s = r.uniform(0, rota.comprimento)
        vs.append(tuple(rota.no_caminho(s, r.gauss(0, 140), r.gauss(0, 70), 0)))
        tg += list((rota.ponto(s + 4.0) - rota.ponto(s)).normalized())
    me.from_pydata(vs, [], [])
    at = me.attributes.new("tangente", "FLOAT_VECTOR", "POINT")
    at.data.foreach_set("vector", tg)
    o = util.objeto("poeira", me, ctx.col("estrelas"))
    ng = bpy.data.node_groups.new("gn_poeira", "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    N, L = ng.nodes, ng.links
    ent, out = N.new("NodeGroupInput"), N.new("NodeGroupOutput")
    ico = N.new("GeometryNodeMeshIcoSphere")
    ico.inputs["Radius"].default_value = 0.09
    ico.inputs["Subdivisions"].default_value = 1
    inst = N.new("GeometryNodeInstanceOnPoints")
    L.new(ent.outputs[0], inst.inputs["Points"])
    L.new(ico.outputs["Mesh"], inst.inputs["Instance"])
    # "rasto": no mês recorde a poeira estica-se ao longo da rota e vira riscas de velocidade (animado em meses.py)
    tg = N.new("GeometryNodeInputNamedAttribute")
    tg.data_type = "FLOAT_VECTOR"
    tg.inputs["Name"].default_value = "tangente"
    al = N.new("FunctionNodeAlignRotationToVector")
    al.axis = "Y"
    L.new(tg.outputs["Attribute"], al.inputs["Vector"])
    L.new(al.outputs[0], inst.inputs["Rotation"])
    rasto = N.new("ShaderNodeValue")
    rasto.name = "rasto"
    rasto.outputs[0].default_value = 0.0
    comp = N.new("ShaderNodeMath")
    comp.operation = "MULTIPLY_ADD"
    L.new(rasto.outputs[0], comp.inputs[0])
    comp.inputs[1].default_value = 60.0
    comp.inputs[2].default_value = 1.0
    xyz = N.new("ShaderNodeCombineXYZ")
    xyz.inputs["X"].default_value = 1.0
    xyz.inputs["Z"].default_value = 1.0
    L.new(comp.outputs[0], xyz.inputs["Y"])
    L.new(xyz.outputs[0], inst.inputs["Scale"])
    sm = N.new("GeometryNodeSetMaterial")
    from .nave import mat_emissao

    sm.inputs["Material"].default_value = mat_emissao("poeira", (0.75, 0.82, 1.0), 2.5)
    L.new(inst.outputs[0], sm.inputs["Geometry"])
    L.new(sm.outputs[0], out.inputs[0])
    md = o.modifiers.new("poeira", "NODES")
    md.node_group = ng
    o.visible_shadow = False


def construir(ctx):
    pts = posicoes(ctx)
    me = bpy.data.meshes.new("estrelas")
    me.from_pydata([tuple(p) for p, _, _ in pts], [], [])
    a = me.attributes.new("acende", "FLOAT", "POINT")
    a.data.foreach_set("value", [float(f) for _, f, _ in pts])
    c = me.attributes.new("cor", "FLOAT_COLOR", "POINT")
    flat = []
    for _, _, cor in pts:
        flat += list(cor[:3]) + [1.0]
    c.data.foreach_set("color", flat)
    o = util.objeto("estrelas", me, ctx.col("estrelas"))
    md = o.modifiers.new("estrelas", "NODES")
    md.node_group = gn(material())
    o.visible_shadow = False
    poeira(ctx)
    print(f"  {len(pts)} estrelas", flush=True)
