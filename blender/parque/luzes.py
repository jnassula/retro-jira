# Uma lâmpada por entrega, na diversão do seu grupo e na cor do grupo, no frame em que o contador a conta.
# As lâmpadas da roda e do carrossel estão presas ao rotor e giram com ele. Ao acender dão um clarão curto.
# Antes de haver torre (março), as entregas do lugar 4 acendem-se nos fios por cima dos geradores; as do lugar 6
# que chegam antes de a roda estar montada (junho) esperam por ela e acendem-se de seguida quando o aro fecha.

import bpy

from comum import entregas
from comum.geo import Malha
from rc import util

from . import layout as L
from .diversoes import roda_pronta


def material_lampada():
    m = bpy.data.materials.get("lampada")
    if m:
        return m
    m = bpy.data.materials.new("lampada")
    nt = m.node_tree
    nos = util.Nos(nt)
    b = nt.nodes["Principled BSDF"]
    cor = entregas.no_cor(nos, "cor")
    brilho = entregas.no_cor(nos, "brilho")
    ctl = util.controlo_no(nos)
    nos.liga(cor.outputs["Color"], b.inputs["Base Color"])
    nos.liga(cor.outputs["Color"], b.inputs["Emission Color"])
    forca = nos.math("MULTIPLY_ADD", ctl.outputs["noite"], 7.0, 5.0)
    forca = nos.math("ADD", forca, nos.math("MULTIPLY", brilho.outputs["Fac"], 40.0))
    nos.liga(forca, b.inputs["Emission Strength"])
    b.inputs["Roughness"].default_value = 0.2
    return m


def modelos():
    m = material_lampada()
    out = []
    for nome, r in (("lampada_pequena", 0.2), ("lampada_grande", 0.34)):
        g = Malha()
        g.esfera((0, 0, 0), r, m, seg=10)
        out.append(g.objeto(nome, bpy.context.scene.collection))
    return out


def torre_feita(ctx):
    """A partir daqui as entregas do lugar 4 acendem-se na torre (antes, nos geradores)."""
    return ctx.F("m03", 6.0)


def entregas_geradores(ctx):
    return [e for e in ctx.entregas("lugar4") if e["frame"] < torre_feita(ctx)]


def lugares_e_frames(ctx, bairro):
    """(entrega, lugar da lâmpada, frame em que se acende) para cada entrega do lugar."""
    es = ctx.entregas(bairro)
    if bairro == "lugar4":
        antes = entregas_geradores(ctx)
        depois = [e for e in es if e["frame"] >= torre_feita(ctx)]
        pos = L.lampadas_geradores(len(antes)) + L.lampadas_torre(len(depois))
        return [(e, p, e["frame"]) for e, p in zip(antes + depois, pos)]
    if bairro == "lugar6":
        # as que chegam antes do aro completo acendem-se uma a uma logo que ele fecha
        _, pronta = roda_pronta(ctx)
        pos = L.lampadas_roda(len(es))
        out, k = [], 0
        for e, p in zip(es, pos):
            f = e["frame"]
            if f < pronta:
                f = pronta + 4 + 2 * k
                k += 1
            out.append((e, p, f))
        return out
    funcoes = {"lugar1": L.lampadas_comboio, "lugar2": L.lampadas_casa, "lugar3": L.lampadas_carrossel, "lugar5": L.lampadas_palco}
    return [(e, p, e["frame"]) for e, p in zip(es, funcoes[bairro](len(es)))]


def construir(ctx):
    col = ctx.col("luzes_entregas")
    ms = modelos()
    for bairro in ("lugar6", "lugar3", "lugar1", "lugar2", "lugar5", "lugar4"):
        lista = lugares_e_frames(ctx, bairro)
        if not lista:
            continue
        cor = ctx.cor(bairro)[:3]
        itens = [dict(pos=tuple(p), chega=f, queda=0.0, cor=cor, tipo=1 if bairro == "lugar6" else 0) for _, p, f in lista]
        # cópias dos modelos para cada objeto (cada um esconde os seus numa coleção própria)
        mods = []
        for mo in ms:
            c = mo.copy()
            bpy.context.scene.collection.objects.link(c)
            mods.append(c)
        o = entregas.construir(ctx, f"luzes_{bairro}", itens, mods, col, frames=1, aparece=5)
        pai = ctx.pais.get(bairro)
        if pai is not None:
            o.parent = pai
    for mo in ms:
        bpy.data.objects.remove(mo)
