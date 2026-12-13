# Neve a cair (inverno e dezembro) e folhas a cair (outono): pontos guiados pelo tempo (geometry nodes),
# com a quantidade animada pelas estações (mundo.LOOKS: queda_neve, folhas).

import bmesh
import bpy

from . import util
from .mundo import valor

AREA = 80.0
TOPO = 24.0


def gn_queda(nome, n, vel, balanco, proto, rodar, semente):
    ng = bpy.data.node_groups.new(nome, "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    sock = ng.interface.new_socket("quantidade", in_out="INPUT", socket_type="NodeSocketFloat")
    N, L = ng.nodes, ng.links
    ent = N.new("NodeGroupInput")
    out = N.new("NodeGroupOutput")
    pts = N.new("GeometryNodePoints")
    pts.inputs["Count"].default_value = n
    idx = N.new("GeometryNodeInputIndex")
    tempo = N.new("GeometryNodeInputSceneTime")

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

    def aleatorio(k):
        wn = N.new("ShaderNodeTexWhiteNoise")
        wn.noise_dimensions = "1D"
        L.new(m("ADD", m("MULTIPLY", idx.outputs[0], 1.37), float(semente * 1000 + k * 97)), wn.inputs["W"])
        return wn.outputs["Value"]

    t = tempo.outputs["Seconds"]
    rx, ry, rz, ph = aleatorio(1), aleatorio(2), aleatorio(3), aleatorio(4)
    queda = m("MULTIPLY", t, m("MULTIPLY", vel, m("ADD", 0.7, m("MULTIPLY", ph, 0.6))))
    z = m("FLOORED_MODULO", m("SUBTRACT", m("MULTIPLY", rz, TOPO), queda), TOPO)
    x = m("ADD", m("MULTIPLY", m("SUBTRACT", rx, 0.5), AREA), m("MULTIPLY", m("SINE", m("ADD", m("MULTIPLY", t, 0.8), m("MULTIPLY", ph, 10.0))), balanco))
    y = m("ADD", m("MULTIPLY", m("SUBTRACT", ry, 0.5), AREA), m("MULTIPLY", m("COSINE", m("ADD", m("MULTIPLY", t, 0.6), m("MULTIPLY", ph, 7.0))), balanco))
    comb = N.new("ShaderNodeCombineXYZ")
    for i, v in enumerate((x, y, z)):
        L.new(v, comb.inputs[i])
    L.new(comb.outputs[0], pts.inputs["Position"])
    # só uma fração dos pontos, conforme a quantidade
    apagar = N.new("GeometryNodeDeleteGeometry")
    apagar.domain = "POINT"
    L.new(pts.outputs[0], apagar.inputs["Geometry"])
    L.new(m("GREATER_THAN", ph, ent.outputs["quantidade"]), apagar.inputs["Selection"])
    oi = N.new("GeometryNodeObjectInfo")
    oi.inputs["Object"].default_value = proto
    inst = N.new("GeometryNodeInstanceOnPoints")
    L.new(apagar.outputs[0], inst.inputs["Points"])
    L.new(oi.outputs["Geometry"], inst.inputs["Instance"])
    L.new(m("ADD", 0.6, m("MULTIPLY", rx, 0.8)), inst.inputs["Scale"])
    if rodar:
        rot = N.new("ShaderNodeCombineXYZ")
        L.new(m("ADD", m("MULTIPLY", t, 2.3), m("MULTIPLY", rx, 20.0)), rot.inputs[0])
        L.new(m("ADD", m("MULTIPLY", t, 1.7), m("MULTIPLY", ry, 20.0)), rot.inputs[1])
        L.new(m("MULTIPLY", rz, 6.28), rot.inputs[2])
        L.new(rot.outputs[0], inst.inputs["Rotation"])
    L.new(inst.outputs[0], out.inputs[0])
    return ng, sock.identifier


def proto_floco(col):
    me = bpy.data.meshes.new("floco")
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.022)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(util.material("floco", (0.95, 0.96, 1.0, 1), rug=0.5, emissao=(0.9, 0.93, 1.0, 1), forca=0.6))
    o = util.objeto("floco_proto", me, col)
    o.hide_render = o.hide_viewport = True
    return o


def proto_folha(col):
    me = bpy.data.meshes.new("folha")
    bm = bmesh.new()
    s = 0.035
    vs = [bm.verts.new(p) for p in ((-s, 0, 0), (0, -s * 0.6, 0), (s, 0, 0.004), (0, s * 0.6, 0))]
    bm.faces.new(vs)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(util.material("folha_caida", util.hex_rgb("#c8641e"), rug=0.7, **{"Subsurface Weight": 0.3}))
    o = util.objeto("folha_proto", me, col)
    o.hide_render = o.hide_viewport = True
    return o


def construir(ctx):
    col = ctx.col("clima")
    amostras = ctx.amostras_look
    frames = [a[0] for a in amostras]
    for nome, n, vel, bal, proto, rodar, chave, semente in (
        ("neve", 14000, 1.6, 0.5, proto_floco(col), False, "queda_neve", 1),
        ("folhas", 2500, 0.9, 1.4, proto_folha(col), True, "folhas", 2),
    ):
        ng, sid = gn_queda(f"gn_{nome}", n, vel, bal, proto, rodar, semente)
        o = util.objeto(nome, bpy.data.meshes.new(nome), col)
        md = o.modifiers.new(nome, "NODES")
        md.node_group = ng
        util.animar(o, f'modifiers["{nome}"]["{sid}"]', frames, [valor(a, b, t, chave) for _, a, b, t in amostras])
