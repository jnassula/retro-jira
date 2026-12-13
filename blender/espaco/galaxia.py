# Fecho: depois de atravessar o portal, a câmara recua até se ver a galáxia do ano.
# As estrelas das entregas ficaram ao longo da rota, que é um braço de espiral; aqui juntam-se-lhes
# um segundo braço e um núcleo, ténues, para a forma ler como galáxia. Tudo aparece só no fecho.

import math
import random

import bmesh
import bpy
from mathutils import Vector

from rc import util

from .lugares import aditivo
from .rota import CENTRO, K, R0

REVELA = (7.0, 14.0)  # segundos do fecho: a câmara já vai longe da nave


def pontos_galaxia(perto, n=24000):
    """Dois braços estreitos e um bojo; sem pontos a menos de 200 m de onde a nave para (`perto`), porque
    a câmara arranca dali e um ponto muito perto apareceria enorme."""
    rnd = random.Random(26)
    pts = []
    for i in range(n):
        braco = i % 2
        # o braço 0 é a própria rota (r = R0 + K·θ); o braço 1 é o mesmo, rodado meia volta
        th = rnd.uniform(-1.2 * math.pi, 2.5 * math.pi)
        r = R0 + K * th
        th += braco * math.pi
        largura = 45 + 0.05 * r
        p = CENTRO + Vector((r * math.cos(th), r * math.sin(th), 0)) + Vector((rnd.gauss(0, largura), rnd.gauss(0, largura), rnd.gauss(0, 30)))
        if (p - perto).length > 200:
            pts.append(p)
    # bojo do núcleo
    for i in range(n // 4):
        r = abs(rnd.gauss(0, 420))
        a = rnd.uniform(0, 2 * math.pi)
        pts.append(CENTRO + Vector((r * math.cos(a), r * math.sin(a), rnd.gauss(0, 120 * math.exp(-r / 600)))))
    return pts


def construir(ctx):
    col = ctx.col("galaxia")
    F = ctx.rota.frame
    a, b = F("fecho", REVELA[0]), F("fecho", REVELA[1])
    pts = pontos_galaxia(ctx.rota.ponto(ctx.rota.s[-1]))
    me = bpy.data.meshes.new("galaxia")
    me.from_pydata([tuple(p) for p in pts], [], [])
    rnd = random.Random(7)
    cor = me.attributes.new("cor", "FLOAT_COLOR", "POINT")
    flat = []
    for p in pts:
        k = rnd.random()
        c = (0.65, 0.75, 1.0) if k < 0.5 else ((1.0, 0.95, 0.88) if k < 0.85 else (1.0, 0.75, 0.55))
        flat += [*c, 1.0]
    cor.data.foreach_set("color", flat)
    o = util.objeto("galaxia", me, col)
    o.visible_shadow = False

    # material: emissão com a cor do ponto (atributo do instanciador)
    m = bpy.data.materials.new("galaxia_ponto")
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    at = nt.nodes.new("ShaderNodeAttribute")
    at.attribute_type = "INSTANCER"
    at.attribute_name = "cor"
    nt.links.new(at.outputs["Color"], em.inputs["Color"])
    em.inputs["Strength"].default_value = 1.6
    nt.links.new(em.outputs[0], out.inputs["Surface"])

    ng = bpy.data.node_groups.new("gn_galaxia", "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    Nn, L = ng.nodes, ng.links
    ent, sai = Nn.new("NodeGroupInput"), Nn.new("NodeGroupOutput")
    ico = Nn.new("GeometryNodeMeshIcoSphere")
    ico.inputs["Radius"].default_value = 1.0
    ico.inputs["Subdivisions"].default_value = 1
    val = Nn.new("ShaderNodeValue")
    val.name = "escala"
    val.outputs[0].default_value = 0.0
    alea = Nn.new("FunctionNodeRandomValue")
    alea.data_type = "FLOAT"
    alea.inputs["Min"].default_value = 2.5
    alea.inputs["Max"].default_value = 7.0
    mul = Nn.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    L.new(alea.outputs["Value"], mul.inputs[0])
    L.new(val.outputs[0], mul.inputs[1])
    inst = Nn.new("GeometryNodeInstanceOnPoints")
    L.new(ent.outputs[0], inst.inputs["Points"])
    L.new(ico.outputs["Mesh"], inst.inputs["Instance"])
    L.new(mul.outputs[0], inst.inputs["Scale"])
    guarda = Nn.new("GeometryNodeStoreNamedAttribute")
    guarda.data_type = "FLOAT_COLOR"
    guarda.domain = "INSTANCE"
    guarda.inputs["Name"].default_value = "cor"
    lc = Nn.new("GeometryNodeInputNamedAttribute")
    lc.data_type = "FLOAT_COLOR"
    lc.inputs["Name"].default_value = "cor"
    L.new(inst.outputs[0], guarda.inputs["Geometry"])
    L.new(lc.outputs["Attribute"], guarda.inputs["Value"])
    sm = Nn.new("GeometryNodeSetMaterial")
    sm.inputs["Material"].default_value = m
    L.new(guarda.outputs[0], sm.inputs["Geometry"])
    L.new(sm.outputs[0], sai.inputs[0])
    md = o.modifiers.new("galaxia", "NODES")
    md.node_group = ng
    util.animar(ng, 'nodes["escala"].outputs[0].default_value', [a, b], [0.0, 1.0], interp="BEZIER")

    # núcleo: um disco no plano da galáxia com brilho radial suave (sem contorno, ao contrário de uma esfera
    # achatada, que de cima parecia um ovo opaco); só ganha força quando a câmara já vai alta
    mat, nos, emn = aditivo("galaxia_nucleo")
    mat.use_backface_culling = False
    tc = nos.no("ShaderNodeTexCoord")
    dist = nos.no("ShaderNodeVectorMath", operation="LENGTH")
    nos.liga(tc.outputs["Object"], dist.inputs[0])
    centro = nos.math("POWER", nos.math("SUBTRACT", 1.0, nos.math("MINIMUM", dist.outputs["Value"], 1.0)), 3.0)
    emn.inputs["Color"].default_value = (1.0, 0.86, 0.68, 1)
    v = nos.no("ShaderNodeValue")
    v.name = "forca"
    nos.liga(nos.math("MULTIPLY", centro, nos.math("MULTIPLY", v.outputs[0], 0.9)), emn.inputs["Strength"])
    bm = bmesh.new()
    bmesh.ops.create_circle(bm, cap_ends=True, radius=1.0, segments=64)
    me_n = bpy.data.meshes.new("galaxia_nucleo")
    bm.to_mesh(me_n)
    bm.free()
    me_n.materials.append(mat)
    nucleo = util.objeto("galaxia_nucleo", me_n, col)
    nucleo.location = CENTRO
    nucleo.scale = (900, 900, 1)
    nucleo.visible_shadow = False
    a_n = F("fecho", REVELA[0] + 4.0)
    util.animar(mat.node_tree, 'nodes["forca"].outputs[0].default_value', [0, a_n, b + 30], [0.0, 0.0, 1.0], interp="BEZIER")
    util.animar_vetor(nucleo, "scale", [0, a_n - 1, a_n], [(0.001,) * 3, (0.001,) * 3, (900, 900, 1)], interp="CONSTANT")
    # as estrelas das entregas crescem, para se verem de longe
    util.animar(bpy.data.node_groups["gn_estrelas"], 'nodes["ampliar"].outputs[0].default_value', [a, b], [1.0, 12.0], interp="BEZIER")
    ctx.galaxia_revela = (a, b)
