# Céu do espaço (estrelas ao fundo e a Via Láctea, tudo no shader do mundo), o sol e a composição
# (brilho das luzes fortes).

import math

import bpy
from mathutils import Vector

from rc import util
from rc.util import Nos

# Direção do sol por cena, no referencial da nave (x direita, y frente, z cima), a meio da cena.
# Na abertura nasce à frente, rasante ao horizonte da Terra; depois fica de lado e um pouco à frente,
# para a nave ter luz de recorte e volume.
SOL_POR_CENA = {
    "abertura": (0.25, 1.0, 0.06),
    "m01": (0.85, 0.55, 0.35),
    "m02": (0.85, 0.4, 0.45),
    "m03": (0.8, 0.6, 0.3),
    "m04": (0.9, 0.25, 0.4),
    "m05": (0.85, 0.5, 0.35),
}
SOL_PADRAO = (0.85, 0.5, 0.35)


def ceu():
    w = bpy.data.worlds.new("espaco")
    bpy.context.scene.world = w
    nt = w.node_tree
    nt.nodes.clear()
    nos = Nos(nt)
    out = nos.no("ShaderNodeOutputWorld")
    bg = nos.no("ShaderNodeBackground")
    nos.liga(bg.outputs[0], out.inputs["Surface"])
    tc = nos.no("ShaderNodeTexCoord")
    dirc = tc.outputs["Generated"]

    def camada(escala, raio, expoente, ganho, semente):
        vor = nos.no("ShaderNodeTexVoronoi", voronoi_dimensions="4D", feature="F1")
        vor.inputs["Scale"].default_value = escala
        vor.inputs["W"].default_value = semente
        vor.inputs["Randomness"].default_value = 1.0
        nos.liga(dirc, vor.inputs["Vector"])
        ponto = nos.math("POWER", nos.math("SUBTRACT", 1.0, nos.math("DIVIDE", vor.outputs["Distance"], raio), clamp_=True), 3.0)
        sep = nos.no("ShaderNodeSeparateColor")
        nos.liga(vor.outputs["Color"], sep.inputs[0])
        brilho = nos.math("MULTIPLY", nos.math("POWER", sep.outputs[0], expoente), ganho)
        return nos.math("MULTIPLY", ponto, brilho), sep.outputs[2]

    s1, tom1 = camada(160.0, 0.2, 7.0, 9.0, 1.3)
    s2, _ = camada(420.0, 0.24, 5.0, 2.2, 7.9)
    s3, _ = camada(900.0, 0.28, 3.0, 0.7, 3.1)
    estrelas = nos.math("ADD", nos.math("ADD", s1, s2), s3)

    # Via Láctea: uma faixa inclinada com nuvens de ruído
    plano = Vector((0.25, -0.35, 0.9)).normalized()
    dp = nos.no("ShaderNodeVectorMath", operation="DOT_PRODUCT")
    nos.liga(dirc, dp.inputs[0])
    dp.inputs[1].default_value = plano
    faixa = nos.math("EXPONENT", nos.math("MULTIPLY", nos.math("POWER", dp.outputs["Value"], 2.0), -14.0))
    ru = nos.no("ShaderNodeTexNoise")
    ru.inputs["Scale"].default_value = 3.2
    ru.inputs["Detail"].default_value = 9.0
    ru.inputs["Roughness"].default_value = 0.62
    nos.liga(dirc, ru.inputs["Vector"])
    nuvem = nos.math("POWER", nos.math("MULTIPLY_ADD", ru.outputs["Fac"], 1.6, -0.45, clamp_=True), 1.8)
    via = nos.math("MULTIPLY", faixa, nuvem)
    # as estrelas ficam mais densas na faixa
    estrelas = nos.math("MULTIPLY", estrelas, nos.math("ADD", 0.45, nos.math("MULTIPLY", faixa, 1.4)))

    cor_estrela = nos.mix("RGBA", tom1, (1.0, 0.82, 0.62, 1), (0.7, 0.82, 1.0, 1))
    c_est = nos.no("ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY")
    c_est.inputs[0].default_value = 1.0
    nos.liga(cor_estrela, c_est.inputs[6])
    comb = nos.no("ShaderNodeCombineColor")
    for i in range(3):
        nos.liga(estrelas, comb.inputs[i])
    nos.liga(comb.outputs[0], c_est.inputs[7])

    cor_via = nos.mix("RGBA", ru.outputs["Fac"], (0.32, 0.22, 0.45, 1), (0.85, 0.66, 0.5, 1))
    c_via = nos.no("ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY")
    c_via.inputs[0].default_value = 1.0
    nos.liga(cor_via, c_via.inputs[6])
    comb2 = nos.no("ShaderNodeCombineColor")
    v2 = nos.math("MULTIPLY", via, 0.05)
    for i in range(3):
        nos.liga(v2, comb2.inputs[i])
    nos.liga(comb2.outputs[0], c_via.inputs[7])

    soma = nos.no("ShaderNodeMix", data_type="RGBA", blend_type="ADD")
    soma.inputs[0].default_value = 1.0
    nos.liga(c_est.outputs[2], soma.inputs[6])
    nos.liga(c_via.outputs[2], soma.inputs[7])
    # um fundo quase preto, azulado, para o espaço não ser um buraco
    fundo = nos.no("ShaderNodeMix", data_type="RGBA", blend_type="ADD")
    fundo.inputs[0].default_value = 1.0
    nos.liga(soma.outputs[2], fundo.inputs[6])
    fundo.inputs[7].default_value = (0.0012, 0.0016, 0.0032, 1)
    nos.liga(fundo.outputs[2], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = 1.0
    return w


def sol(ctx):
    """Luz principal (uma estrela próxima) e uma luz de enchimento fria, fraca, do lado oposto."""
    col = ctx.col("luz")
    d = bpy.data.lights.new("sol", "SUN")
    d.energy = 4.2
    d.color = (1.0, 0.94, 0.86)
    d.angle = math.radians(0.6)
    sol = util.objeto("sol", d, col)
    d2 = bpy.data.lights.new("enchimento", "SUN")
    d2.energy = 0.22
    d2.color = (0.55, 0.66, 1.0)
    d2.angle = math.radians(20)
    d2.use_shadow = False
    ench = util.objeto("enchimento", d2, col)
    rota = ctx.rota
    frames, rots, rots2 = [], [], []
    for c in ctx.cena["cenas"]:
        meio = (c["inicio"] + c["fim"]) // 2
        _, m = rota.quadro(meio)
        local = Vector(SOL_POR_CENA.get(c["id"], SOL_PADRAO)).normalized()
        direcao = (m @ local).normalized()
        # o sol aponta -z local da luz na direção da luz que chega: rodar -z para -direcao
        q = (-direcao).to_track_quat("-Z", "Y")
        q2 = (direcao).to_track_quat("-Z", "Y")
        for f in (c["inicio"], c["fim"] - 1):
            frames.append(f)
            rots.append(q)
            rots2.append(q2)
    for o, rr in ((sol, rots), (ench, rots2)):
        o.rotation_mode = "QUATERNION"
        util.animar_vetor(o, "rotation_quaternion", frames, [tuple(q) for q in rr], interp="CONSTANT")
    ctx.sol = sol
    ctx.sol_local = SOL_POR_CENA


def disco_do_sol(ctx):
    """O disco do sol, visível na abertura a nascer atrás do horizonte da Terra."""
    col = ctx.col("luz")
    rota = ctx.rota
    c = ctx.cena["cenas"][0]
    _, m = rota.quadro((c["inicio"] + c["fim"]) // 2)
    direcao = (m @ Vector(SOL_POR_CENA["abertura"]).normalized()).normalized()
    me = bpy.data.meshes.new("disco_sol")
    import bmesh

    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=180.0)
    bm.to_mesh(me)
    bm.free()
    mat = bpy.data.materials.new("disco_sol")
    nt = mat.node_tree
    nt.nodes.clear()
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (1.0, 0.9, 0.75, 1)
    em.inputs["Strength"].default_value = 220.0
    o2 = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(em.outputs[0], o2.inputs["Surface"])
    me.materials.append(mat)
    o = util.objeto("disco_sol", me, col, rota.quadro(0)[0] + direcao * 16000.0)
    o.visible_shadow = False


def composicao():
    sc = bpy.context.scene
    ng = bpy.data.node_groups.new("Composição", "CompositorNodeTree")
    ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    sc.compositing_node_group = ng
    N, L = ng.nodes, ng.links
    rl = N.new("CompositorNodeRLayers")
    out = N.new("NodeGroupOutput")
    g = N.new("CompositorNodeGlare")
    g.inputs["Type"].default_value = "Bloom"
    g.inputs["Quality"].default_value = "Medium"
    g.inputs["Threshold"].default_value = 1.2
    g.inputs["Smoothness"].default_value = 0.2
    g.inputs["Strength"].default_value = 0.55
    g.inputs["Size"].default_value = 0.7
    L.new(rl.outputs["Image"], g.inputs["Image"])
    L.new(g.outputs["Image"], out.inputs[0])


def construir(ctx):
    ceu()
    sol(ctx)
    disco_do_sol(ctx)
    composicao()
