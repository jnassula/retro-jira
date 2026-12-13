# Uma peça por entrega (contentor, módulo, lâmpada...), num só objeto com geometry nodes.
# Cada ponto guarda: o frame em que a peça assenta (o mesmo em que o contador a conta), a altura de onde desce,
# a rotação, a cor do projeto e o tipo de peça. A peça aparece `QUEDA` frames antes, no alto, desce com
# aceleração suave e assenta; ao assentar dá um brilho curto na cor do projeto (atributo "brilho").

import bpy

from rc import util

QUEDA = 14  # frames de descida (igual a landFrame - dropFrame em src/data.ts)


def descida(f, chega, queda, frames=QUEDA):
    """Altura acima do lugar final no frame f (a mesma conta dos geometry nodes)."""
    u = util.clamp((f - (chega - frames)) / frames)
    e = u * u * (3 - 2 * u)
    return queda * (1 - e)


def _gn(nome, modelos, frames, aparece):
    ng = bpy.data.node_groups.new(f"gn_{nome}", "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    N, L = ng.nodes, ng.links
    ent = N.new("NodeGroupInput")
    out = N.new("NodeGroupOutput")

    def m(op, a, b=None, c=None, clamp=False):
        nd = N.new("ShaderNodeMath")
        nd.operation = op
        nd.use_clamp = clamp
        for i, v in enumerate((a, b, c)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                nd.inputs[i].default_value = v
            else:
                L.new(v, nd.inputs[i])
        return nd.outputs[0]

    def attr(nomeattr, tipo="FLOAT"):
        a = N.new("GeometryNodeInputNamedAttribute")
        a.data_type = tipo
        a.inputs["Name"].default_value = nomeattr
        return a.outputs["Attribute"]

    tempo = N.new("GeometryNodeInputSceneTime").outputs["Frame"]
    t = m("SUBTRACT", tempo, attr("chega"))  # < 0 antes de assentar
    vivo = m("GREATER_THAN", t, -float(frames) - 0.5)
    u = m("DIVIDE", m("ADD", t, float(frames)), float(frames), clamp=True)
    e = m("MULTIPLY", m("MULTIPLY", u, u), m("SUBTRACT", 3.0, m("MULTIPLY", 2.0, u)))
    dz = m("MULTIPLY", attr("queda"), m("SUBTRACT", 1.0, e))
    # aparece em `aparece` frames (cresce de 0 a 1) no alto, antes de descer
    esc = m("POWER", m("DIVIDE", m("ADD", t, float(frames) + 1.0), float(aparece), clamp=True), 0.5)
    tp = m("MAXIMUM", t, 0.0)
    brilho = m("MULTIPLY", m("GREATER_THAN", t, -0.5), m("EXPONENT", m("DIVIDE", tp, -7.0)))

    xyz = N.new("ShaderNodeCombineXYZ")
    L.new(dz, xyz.inputs["Z"])
    sp = N.new("GeometryNodeSetPosition")
    L.new(ent.outputs[0], sp.inputs["Geometry"])
    L.new(xyz.outputs[0], sp.inputs["Offset"])
    guarda = N.new("GeometryNodeStoreNamedAttribute")
    guarda.data_type = "FLOAT"
    guarda.domain = "POINT"
    guarda.inputs["Name"].default_value = "brilho"
    L.new(sp.outputs[0], guarda.inputs["Geometry"])
    L.new(brilho, guarda.inputs["Value"])

    rot = N.new("ShaderNodeCombineXYZ")
    L.new(attr("rot"), rot.inputs["Z"])
    er = N.new("FunctionNodeEulerToRotation")
    L.new(rot.outputs[0], er.inputs[0])
    junta = N.new("GeometryNodeJoinGeometry")
    tipo = attr("tipo", "INT")
    # uma instância de geometria (não de objeto) por tipo: assim o material lê os atributos do ponto
    for k, mo in enumerate(modelos):
        oi = N.new("GeometryNodeObjectInfo")
        oi.inputs["Object"].default_value = mo
        oi.transform_space = "ORIGINAL"
        inst = N.new("GeometryNodeInstanceOnPoints")
        L.new(guarda.outputs[0], inst.inputs["Points"])
        L.new(oi.outputs["Geometry"], inst.inputs["Instance"])
        L.new(er.outputs[0], inst.inputs["Rotation"])
        L.new(esc, inst.inputs["Scale"])
        igual = N.new("FunctionNodeCompare")
        igual.data_type = "INT"
        igual.operation = "EQUAL"
        L.new(tipo, igual.inputs["A"])
        igual.inputs["B"].default_value = k
        sel = N.new("FunctionNodeBooleanMath")
        sel.operation = "AND"
        L.new(vivo, sel.inputs[0])
        L.new(igual.outputs[0], sel.inputs[1])
        L.new(sel.outputs[0], inst.inputs["Selection"])
        L.new(inst.outputs[0], junta.inputs[0])
    L.new(junta.outputs[0], out.inputs[0])
    return ng


def construir(ctx, nome, itens, modelos, col, frames=QUEDA, aparece=4):
    """`itens`: dicts com pos (x, y, z do lugar final), chega (frame), queda (m), rot (rad), cor (rgb), tipo (int).
    `modelos`: objetos a instanciar (o tipo é o índice; ficam numa coleção escondida, por ordem de nome)."""
    oculta = bpy.data.collections.new(f"modelos_{nome}")
    bpy.context.scene.collection.children.link(oculta)
    oculta.hide_render = True
    oculta.hide_viewport = True
    for i, mo in enumerate(modelos):
        for c in list(mo.users_collection):
            c.objects.unlink(mo)
        oculta.objects.link(mo)
        mo.name = f"{nome}_{i:02d}_{mo.name}"
        mo.location = (0, 0, 0)
    me = bpy.data.meshes.new(nome)
    me.from_pydata([tuple(it["pos"]) for it in itens], [], [])
    for chave, tipo, campo in (("chega", "FLOAT", "value"), ("queda", "FLOAT", "value"), ("rot", "FLOAT", "value"), ("tipo", "INT", "value"), ("var", "FLOAT", "value")):
        a = me.attributes.new(chave, tipo, "POINT")
        padrao = {"rot": 0.0, "tipo": 0, "var": 0.0, "queda": 0.0}.get(chave, 0.0)
        vals = [it.get(chave, padrao) for it in itens]
        a.data.foreach_set(campo, [int(v) for v in vals] if tipo == "INT" else [float(v) for v in vals])
    c = me.attributes.new("cor", "FLOAT_COLOR", "POINT")
    flat = []
    for it in itens:
        flat += list(it["cor"][:3]) + [1.0]
    c.data.foreach_set("color", flat)
    o = util.objeto(nome, me, col)
    md = o.modifiers.new(nome, "NODES")
    md.node_group = _gn(nome, modelos, frames, aparece)
    return o


def no_cor(nos, nome="cor"):
    """Nó que lê um atributo por instância (cor, brilho, var) no material."""
    a = nos.no("ShaderNodeAttribute")
    a.attribute_type = "INSTANCER"
    a.attribute_name = nome
    return a
