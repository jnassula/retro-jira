# Um módulo por entrega, na zona do seu lugar e na cor do grupo, no frame em que o contador a conta: desce uns
# metros, assenta e acende a faixa de luz (clarão curto). As entregas do lugar 6 são painéis hexagonais que se
# encaixam na cúpula, de baixo para cima e da frente para trás; as que chegam antes de a estrutura estar de pé
# (de janeiro ao meio de junho) encaixam-se logo a seguir, umas atrás das outras.
# Onde pousa cada módulo é decidido em layout.distribuir (ctx.pos_modulos, calculado em construir.py).

import math

import bpy

from comum import entregas
from comum.geo import Malha, mat
from rc import util

from . import layout as L

LUGARES = ("lugar1", "lugar2", "lugar3", "lugar4", "lugar5")


def material_faixa():
    m = bpy.data.materials.get("modulo_faixa")
    if m:
        return m
    m = bpy.data.materials.new("modulo_faixa")
    nt = m.node_tree
    nos = util.Nos(nt)
    b = nt.nodes["Principled BSDF"]
    cor = entregas.no_cor(nos, "cor")
    brilho = entregas.no_cor(nos, "brilho")
    ctl = util.controlo_no(nos)
    nos.liga(cor.outputs["Color"], b.inputs["Base Color"])
    nos.liga(cor.outputs["Color"], b.inputs["Emission Color"])
    forca = nos.math("MULTIPLY_ADD", ctl.outputs["noite"], 6.0, 3.0)
    forca = nos.math("ADD", forca, nos.math("MULTIPLY", brilho.outputs["Fac"], 30.0))
    nos.liga(forca, b.inputs["Emission Strength"])
    b.inputs["Roughness"].default_value = 0.3
    return m


def material_painel():
    m = bpy.data.materials.get("painel_cupula")
    if m:
        return m
    m = bpy.data.materials.new("painel_cupula")
    nt = m.node_tree
    nos = util.Nos(nt)
    b = nt.nodes["Principled BSDF"]
    cor = entregas.no_cor(nos, "cor")
    brilho = entregas.no_cor(nos, "brilho")
    ctl = util.controlo_no(nos)
    vidro = nos.mix("RGBA", 0.55, cor.outputs["Color"], (0.75, 0.9, 0.85, 1))
    nos.liga(vidro, b.inputs["Base Color"])
    nos.liga(cor.outputs["Color"], b.inputs["Emission Color"])
    forca = nos.math("MULTIPLY_ADD", ctl.outputs["noite"], 0.9, 0.12)
    forca = nos.math("ADD", forca, nos.math("MULTIPLY", brilho.outputs["Fac"], 14.0))
    nos.liga(forca, b.inputs["Emission Strength"])
    b.inputs["Roughness"].default_value = 0.12
    b.inputs["Metallic"].default_value = 0.35
    b.inputs["Coat Weight"].default_value = 0.8
    return m


def modelos(aneis, raio_painel):
    faixa = material_faixa()
    painel = material_painel()
    casco = mat("modulo_casco", (0.86, 0.85, 0.82), rug=0.45, metal=0.2)
    escuro = mat("modulo_base", (0.25, 0.25, 0.27), rug=0.6, metal=0.5)
    out = []
    # 0: módulo de habitação (cilindro com cúpula, faixa de luz e porta)
    g = Malha()
    g.cilindro((0, 0, 0.0), 1.6, 0.35, escuro, seg=16)
    g.cilindro((0, 0, 0.35), 1.45, 1.6, casco, seg=20)
    g.cilindro((0, 0, 1.25), 1.47, 0.3, faixa, seg=20)
    g.esfera((0, 0, 1.95), 1.45, casco, seg=16, esc=(1.0, 1.0, 0.55))
    g.bloco(-0.45, 0.45, -1.62, -1.3, 0.35, 1.5, escuro)
    out.append(g.objeto("modulo_hab", bpy.context.scene.collection))
    # 1: módulo baixo, comprido (armazém de caixas), com faixa
    g = Malha()
    g.bloco(-1.9, 1.9, -1.1, 1.1, 0.0, 1.3, casco)
    g.bloco(-1.92, 1.92, -1.12, 1.12, 0.9, 1.08, faixa)
    g.cilindro((0, 0, 1.3), 1.08, 3.8, casco, seg=12, eixo="X")
    out.append(g.objeto("modulo_comprido", bpy.context.scene.collection))
    # 2..: um painel hexagonal da cúpula por anel, já inclinado para a elevação do anel (o rot dá o azimute)
    for k, (el_g, _) in enumerate(aneis):
        el = math.radians(el_g)
        g = Malha()
        pts = []
        for i in range(6):
            a = i * math.pi / 3
            # no plano tangente: u na horizontal (y), v a subir pela cúpula, ao longo de (-sin el, 0, cos el)
            u, v = raio_painel * math.cos(a), raio_painel * math.sin(a)
            pts.append((-v * math.sin(el), u, v * math.cos(el)))
        g.poligono(pts, painel)
        g.poligono(list(reversed(pts)), painel)
        out.append(g.objeto(f"painel_cupula_{k:02d}", bpy.context.scene.collection))
    return out


def construir(ctx):
    col = ctx.col("modulos")
    aneis, raio_painel = ctx.aneis_cupula, ctx.raio_painel
    ms = modelos(aneis, raio_painel)
    itens_todos = {}
    for lugar in LUGARES:
        es = ctx.entregas(lugar)
        if not es:
            continue
        pos = ctx.pos_modulos[lugar]
        cor = ctx.cor(lugar)[:3]
        c = L.ZONAS[lugar][0]
        itens = []
        for i, (e, p) in enumerate(zip(es, pos)):
            rumo = math.atan2(c.y - p.y, c.x - p.x) - math.pi / 2  # a porta (−y local) virada para o centro da zona
            tipo = 1 if (lugar == "lugar1" and i % 3 == 1) else 0
            itens.append(dict(pos=tuple(p), chega=e["frame"], queda=7.0, rot=rumo, cor=cor, tipo=tipo))
        itens_todos[lugar] = itens
    # lugar 6: painéis da cúpula; antes de a estrutura estar de pé não há onde os encaixar
    es = ctx.entregas("lugar6")
    if es:
        pn = L.paineis_cupula(len(es), aneis)
        cor = ctx.cor("lugar6")[:3]
        de_pe = ctx.F("m06", 13.6)
        cedo = sum(1 for e in es if e["frame"] < de_pe)
        passo = max(1.0, min(3.0, 6.0 * ctx.fps / max(1, cedo)))
        itens = []
        k_cedo = 0
        for e, (p, nrm, k) in zip(es, pn):
            chega = e["frame"]
            if chega < de_pe:
                chega = de_pe + round(k_cedo * passo)
                k_cedo += 1
            az = math.atan2(nrm.y, nrm.x)
            itens.append(dict(pos=tuple(p + nrm * 0.12), chega=chega, queda=0.0, rot=az, cor=cor, tipo=2 + k))
        itens_todos["lugar6"] = itens
    for lugar, itens in itens_todos.items():
        mods = []
        for mo in ms:
            c = mo.copy()
            bpy.context.scene.collection.objects.link(c)
            mods.append(c)
        entregas.construir(ctx, f"modulos_{lugar}", itens, mods, col, frames=1 if lugar == "lugar6" else 14, aparece=6)
    for mo in ms:
        bpy.data.objects.remove(mo)
