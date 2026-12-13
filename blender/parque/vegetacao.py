# Árvores do Poly Haven já simplificadas (blender/assets/cache/vegetacao.blend, feito por
# `npm run blender:vegetacao`), com as estações nos materiais: folhas que ficam laranja no outono e rareiam,
# neve nas copas e na madeira. Só a encosta da vila as usa; sem a cache, a encosta fica só com relva.

import os

import bpy

from rc import util


def carregar():
    caminho = os.path.join(util.ASSETS, "cache", "vegetacao.blend")
    with bpy.data.libraries.load(caminho, link=False) as (src, dst):
        dst.collections = list(src.collections)
    cols = {c.name: c for c in dst.collections}
    for c in cols.values():
        for o in c.all_objects:
            for slot in o.material_slots:
                m = slot.material
                if m and not m.get("estacoes"):
                    # folhas com transparência "dithered": mais rápida que "blended" e sem erros de ordenação
                    if m.surface_render_method == "BLENDED":
                        m.surface_render_method = "DITHERED"
                    estacoes(m, folhas="folhas" in o.name, perene=c.name == "pinheiro")
    return cols


def estacoes(mat, folhas, perene):
    """Folhas: ficam laranja no outono e rareiam; neve nas copas e na madeira."""
    mat["estacoes"] = True
    nt = mat.node_tree
    b = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if b is None:
        return
    nos = util.Nos(nt)
    ctl = util.controlo_no(nos)
    oi = nos.no("ShaderNodeObjectInfo")
    cor_link = next((l for l in nt.links if l.to_socket == b.inputs["Base Color"]), None)
    cor = cor_link.from_socket if cor_link else b.inputs["Base Color"].default_value[:]
    if folhas and not perene:
        # outono: cada árvore muda de cor com o seu ritmo
        ritmo = nos.math("MULTIPLY_ADD", oi.outputs["Random"], 0.5, 0.6)
        out = nos.math("MULTIPLY", ctl.outputs["outono"], ritmo, clamp_=True)
        tom = nos.mix("RGBA", oi.outputs["Random"], (0.75, 0.28, 0.04, 1), (0.85, 0.55, 0.08, 1))
        cor = nos.mix("RGBA", out, cor, nos.mix("RGBA", 0.65, cor, tom, blend="OVERLAY"))
        # inverno: folhas caem (neve) e no fim do outono rareiam (folhas a cair)
        geo = nos.no("ShaderNodeTexCoord")
        ruido = nos.no("ShaderNodeTexNoise")
        ruido.inputs["Scale"].default_value = 3.0
        nos.liga(geo.outputs["Object"], ruido.inputs["Vector"])
        nu = nos.math("MAXIMUM", nos.math("MULTIPLY", ctl.outputs["neve"], 1.15), nos.math("MULTIPLY", ctl.outputs["folhas"], 0.35))
        fica = nos.math("GREATER_THAN", ruido.outputs[0], nos.math("MULTIPLY_ADD", nu, 0.9, 0.08))
        a_link = next((l for l in nt.links if l.to_socket == b.inputs["Alpha"]), None)
        a = a_link.from_socket if a_link else 1.0
        nos.liga(nos.math("MULTIPLY", a, fica), b.inputs["Alpha"])
    # neve por cima (madeira e pinheiros)
    if not folhas or perene:
        geo = nos.no("ShaderNodeNewGeometry")
        sep = nos.no("ShaderNodeSeparateXYZ")
        nos.liga(geo.outputs["Normal"], sep.inputs[0])
        f = nos.math("MULTIPLY", nos.math("GREATER_THAN", sep.outputs[2], 0.45), ctl.outputs["neve"])
        cor = nos.mix("RGBA", nos.math("MULTIPLY", f, 0.85), cor, (0.85, 0.88, 0.92, 1))
    if not isinstance(cor, tuple):
        nos.liga(cor, b.inputs["Base Color"])
