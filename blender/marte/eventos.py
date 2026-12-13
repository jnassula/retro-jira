# O que acontece no céu e no chão de Marte: a nuvem de pó quando a nave pousa; remoinhos de poeira ao longe;
# a tempestade de poeira de novembro; as luzes da noite; e no fecho um enxame de drones que sobe da colónia e
# desenha no céu o ano que vem.

import math
import random

import bpy
from mathutils import Vector

from comum import mover
from comum.geo import Malha, mat_luz
from rc import util

from . import layout as L
from .efeitos import luzes_noite
from .terreno import altura


def material_po(nome, cor=(0.62, 0.36, 0.2), alpha=0.35):
    m = bpy.data.materials.get(nome)
    if m:
        return m
    m = util.material(nome, (*cor, 1), rug=1.0, alpha=alpha)
    m.surface_render_method = "BLENDED"
    m.use_backface_culling = False
    return m


def nuvem_aterragem(ctx):
    """Abertura: anel de pó que se espalha quando a nave pousa, e desaparece."""
    col = ctx.col("clima")
    m = material_po("po_aterragem", alpha=0.6)
    r = random.Random(2)
    g = Malha()
    for k in range(40):
        a = 2 * math.pi * k / 40 + r.uniform(-0.05, 0.05)
        rr = r.uniform(3.0, 4.2)
        g.esfera((rr * math.cos(a), rr * math.sin(a), r.uniform(0.6, 1.4)), r.uniform(1.0, 1.8), m, seg=8, esc=(1.4, 1.4, 0.8))
    o = g.objeto("nuvem_aterragem", col, loc=tuple(L.NAVE))
    pousa = ctx.nave_pousa
    fs = [0, pousa - 10, pousa + 30, pousa + 110]
    util.animar_vetor(o, "scale", fs, [(0.3, 0.3, 0.3), (0.5, 0.5, 0.6), (3.2, 3.2, 2.0), (5.5, 5.5, 2.8)], interp="BEZIER")
    util.animar(m.node_tree, 'nodes["Principled BSDF"].inputs["Alpha"].default_value', [0, pousa - 12, pousa + 10, pousa + 130], [0.0, 0.0, 0.6, 0.0], interp="BEZIER")
    mover.visivel(o, pousa - 14, pousa + 135)


def remoinhos(ctx):
    """Remoinhos de poeira ao longe, no fundo da cratera (em vários meses)."""
    F = ctx.F
    col = ctx.col("clima")
    m = material_po("po_remoinho", cor=(0.7, 0.42, 0.24), alpha=0.22)
    quando = [("m02", 0.0, "m03", 6.0), ("m03", 8.0, "m05", 0.0), ("m06", 0.0, "m07", 0.0), ("m09", 0.0, "m10", 0.0)]
    caminhos = [[(-150, 60), (-120, 110), (-80, 140)], [(140, -40), (150, 20), (120, 80)], [(-120, -110), (-60, -140), (10, -150)], [(100, 140), (40, 160), (-20, 165)]]
    for k, ((m0, s0, m1, s1), pts) in enumerate(zip(quando, caminhos)):
        raiz = bpy.data.objects.new(f"remoinho_{k}", None)
        col.objects.link(raiz)
        g = Malha()
        for i in range(6):
            z = i * 7.0
            g.cilindro((0, 0, z), 1.2 + i * 1.3, 7.5, m, seg=16, raio_topo=1.2 + (i + 1) * 1.3, tampa=False)
        cone = g.objeto(f"remoinho_{k}_m", col, raiz)
        fc = util.animar(cone, "rotation_euler", [0, 40], [0.0, 2 * math.pi], index=2)
        fc.modifiers.new("CYCLES")
        a, b = F(m0, s0), F(m1, s1)
        mover.ao_longo(raiz, [Vector((x, y, altura(x, y))) for x, y in pts], a, b, passo=6, ease=False, rumo=False)
        mover.visivel(raiz, a, b)


def tempestade(ctx):
    """Novembro: riscos de poeira a correr de oeste para leste, por toda a colónia (geometry nodes)."""
    F = ctx.F
    r = random.Random(7)
    n = 9000
    pts = [(r.uniform(-200, 200), r.uniform(-110, 200), r.uniform(0.3, 45.0)) for _ in range(n)]
    me = bpy.data.meshes.new("tempestade")
    me.from_pydata([(0.0, y, z) for _, y, z in pts], [], [])
    a = me.attributes.new("fase", "FLOAT", "POINT")
    a.data.foreach_set("value", [(x + 200) / 400 for x, _, _ in pts])
    o = util.objeto("tempestade", me, ctx.col("clima"))
    ng = bpy.data.node_groups.new("gn_tempestade", "GeometryNodeTree")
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
    x = m("SUBTRACT", m("MULTIPLY", m("FLOORED_MODULO", m("ADD", fa.outputs["Attribute"], m("MULTIPLY", t, 0.09)), 1.0), 400.0), 200.0)
    xyz = N.new("ShaderNodeCombineXYZ")
    Lk.new(x, xyz.inputs["X"])
    sp = N.new("GeometryNodeSetPosition")
    Lk.new(ent.outputs[0], sp.inputs["Geometry"])
    Lk.new(xyz.outputs[0], sp.inputs["Offset"])
    risco = N.new("GeometryNodeMeshCube")
    risco.inputs["Size"].default_value = (5.0, 0.16, 0.16)
    inst = N.new("GeometryNodeInstanceOnPoints")
    Lk.new(sp.outputs[0], inst.inputs["Points"])
    Lk.new(risco.outputs[0], inst.inputs["Instance"])
    mt = N.new("GeometryNodeSetMaterial")
    Lk.new(inst.outputs[0], mt.inputs["Geometry"])
    mt.inputs["Material"].default_value = material_po("po_tempestade", cor=(0.9, 0.6, 0.36), alpha=0.7)
    Lk.new(mt.outputs[0], out.inputs[0])
    md = o.modifiers.new("tempestade", "NODES")
    md.node_group = ng
    mover.visivel(o, F("m11", 0.0), F("m11", 19.0))


def _gn_drones():
    """Cada ponto vai da posição de partida (atributos px, py, pz) até ao seu lugar no desenho (a posição do ponto),
    entre os frames t0 e t1 (atributos)."""
    ng = bpy.data.node_groups.new("gn_drones", "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    N, Lk = ng.nodes, ng.links
    ent, out = N.new("NodeGroupInput"), N.new("NodeGroupOutput")

    def m(op, a, b=None, clamp=False):
        nd = N.new("ShaderNodeMath")
        nd.operation = op
        nd.use_clamp = clamp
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

    fr = N.new("GeometryNodeInputSceneTime").outputs["Frame"]
    u = m("DIVIDE", m("SUBTRACT", fr, attr("t0")), m("SUBTRACT", attr("t1"), attr("t0")), clamp=True)
    e = m("MULTIPLY", m("MULTIPLY", u, u), m("SUBTRACT", 3.0, m("MULTIPLY", 2.0, u)))
    ini = N.new("ShaderNodeCombineXYZ")
    for k, c in zip("XYZ", ("px", "py", "pz")):
        Lk.new(attr(c), ini.inputs[k])
    mix = N.new("ShaderNodeMix")
    mix.data_type = "VECTOR"
    Lk.new(e, mix.inputs[0])
    Lk.new(ini.outputs[0], mix.inputs[4])
    Lk.new(N.new("GeometryNodeInputPosition").outputs[0], mix.inputs[5])
    sp = N.new("GeometryNodeSetPosition")
    Lk.new(ent.outputs[0], sp.inputs["Geometry"])
    Lk.new(mix.outputs[1], sp.inputs["Position"])
    bola = N.new("GeometryNodeMeshIcoSphere")
    bola.inputs["Subdivisions"].default_value = 1
    bola.inputs["Radius"].default_value = 0.55
    inst = N.new("GeometryNodeInstanceOnPoints")
    Lk.new(sp.outputs[0], inst.inputs["Points"])
    Lk.new(bola.outputs["Mesh"], inst.inputs["Instance"])
    Lk.new(m("GREATER_THAN", fr, m("SUBTRACT", attr("t0"), 1.0)), inst.inputs["Selection"])
    mt = N.new("GeometryNodeSetMaterial")
    Lk.new(inst.outputs[0], mt.inputs["Geometry"])
    mt.inputs["Material"].default_value = mat_luz("drone", (1.0, 0.85, 0.55), 40.0)
    Lk.new(mt.outputs[0], out.inputs[0])
    return ng


def drones_ano(ctx):
    """Fecho: drones sobem da colónia e desenham o ano que vem por cima da cúpula."""
    F = ctx.F
    me = util.texto_malha(str(ctx.ano + 1), util.fonte(800), tamanho=1.0, extrusao=0.0)
    pts = []
    vs = [v.co.copy() for v in me.vertices]
    for e in me.edges:
        a, b = vs[e.vertices[0]], vs[e.vertices[1]]
        n = max(1, int((b - a).length / 0.022))
        for i in range(n):
            pts.append(a.lerp(b, i / n))
    bpy.data.meshes.remove(me)
    cx = sum(p.x for p in pts) / len(pts)
    cy = sum(p.y for p in pts) / len(pts)
    larg = max(abs(p.x - cx) for p in pts)
    escala = 60.0 / larg
    centro = Vector((22.0, 170.0, 110.0))
    destino = [centro + Vector(((p.x - cx) * escala, 0.0, (p.y - cy) * escala)) for p in pts]
    r = random.Random(20)
    t1 = F("fecho", 13.6)
    me = bpy.data.meshes.new("drones")
    me.from_pydata([tuple(d) for d in destino], [], [])
    origem = []
    t0s = []
    for d in destino:
        a = r.uniform(0, 2 * math.pi)
        rr = r.uniform(10, 110)
        origem.append((22.0 + rr * math.cos(a), 30.0 + rr * math.sin(a) * 0.8, 0.5))
        t0s.append(F("fecho", 6.5) + r.uniform(0, 60))
    for nome, vals in (("px", [o[0] for o in origem]), ("py", [o[1] for o in origem]), ("pz", [o[2] for o in origem]), ("t0", t0s), ("t1", [t1 + r.uniform(-8, 8) for _ in destino])):
        at = me.attributes.new(nome, "FLOAT", "POINT")
        at.data.foreach_set("value", vals)
    o = util.objeto("drones_ano", me, ctx.col("fecho"))
    md = o.modifiers.new("drones", "NODES")
    md.node_group = _gn_drones()
    print(f"  {len(destino)} drones", flush=True)


def construir(ctx):
    nuvem_aterragem(ctx)
    remoinhos(ctx)
    tempestade(ctx)
    drones_ano(ctx)


def luzes(ctx):
    luzes_noite(ctx)
