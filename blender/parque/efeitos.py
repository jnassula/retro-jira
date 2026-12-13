# Ajudas pequenas usadas por todo o parque: aparecer, crescer, sumir, girar, oscilar, acender um material
# e letreiros de texto (com o nome curto do grupo de um lugar, que pode ser comprido).

import math

from comum import mover
from rc import util


def texto(nome, s, col, loc, tam, material, peso=800, extr=0.12, rot_z=0.0, pai=None, alinhar="CENTER", largura=None):
    """Letras em pé viradas para -y, base em loc. Com `largura` (m), encolhe para caber nessa largura."""
    me = util.texto_malha(s, util.fonte(peso), tamanho=tam, extrusao=extr, alinhar=alinhar)
    if largura and len(me.vertices):
        xs = [v.co.x for v in me.vertices]
        w = max(xs) - min(xs)
        if w > largura:
            k = largura / w
            for v in me.vertices:
                v.co.x *= k
                v.co.y *= k
    me.materials.append(material)
    o = util.objeto(nome, me, col, loc)
    o.rotation_euler = (math.pi / 2, 0, rot_z)
    if pai:
        o.parent = pai
    return o


def letreiro(ctx, lugar):
    """Texto para o letreiro de um lugar: o nome curto do grupo, em maiúsculas; vazio se o lugar não tem grupo."""
    return ctx.curto(lugar).upper() if ctx.tem_grupo(lugar) else ""


def crescer(obj, f0, f1, eixo=2):
    """Escala de 0 a 1 num eixo entre f0 e f1 (obra a subir)."""
    util.animar(obj, "scale", [0, f0, f1], [0.001, 0.001, 1.0], index=eixo, interp="BEZIER")
    mover.visivel(obj, f0)


def emissao(m, frames, valores, interp="BEZIER"):
    """Anima a força da emissão de um material (desliga o que a ligava à noite)."""
    b = m.node_tree.nodes["Principled BSDF"]
    for l in list(m.node_tree.links):
        if l.to_socket == b.inputs["Emission Strength"]:
            m.node_tree.links.remove(l)
    util.animar(m.node_tree, 'nodes["Principled BSDF"].inputs["Emission Strength"].default_value', frames, valores, interp=interp)


def girar(obj, f0, f1, periodo, index=2, sentido=1):
    """Roda `obj` à volta de um eixo a velocidade constante entre f0 e f1 (parado antes)."""
    ang = sentido * 2 * math.pi * (f1 - f0) / periodo
    util.animar(obj, "rotation_euler", [0, f0, f1], [0.0, 0.0, ang], index=index, interp="LINEAR")


def oscilar(obj, path, index, base, amp, periodo, fase=0.0):
    """Sobe e desce para sempre (seno aproximado por chaves Bezier e um modificador Cycles)."""
    f0 = -fase * periodo
    fs = [f0, f0 + periodo / 2, f0 + periodo]
    fc = util.animar(obj, path, fs, [base - amp, base + amp, base - amp], index=index, interp="BEZIER")
    fc.modifiers.new("CYCLES")
    return fc


def surgir(obj, f0, dur=12, ate=None):
    """Aparece a crescer (escala 0 → 1 com um pequeno ressalto)."""
    fs = [0, f0, f0 + dur * 0.7, f0 + dur]
    vs = [0.001, 0.001, 1.08, 1.0]
    for i in range(3):
        util.animar(obj, "scale", fs, vs, index=i, interp="BEZIER")
    mover.visivel(obj, f0, ate, recursivo=False)


def sumir(obj, f0, dur=10):
    fs = [f0, f0 + dur]
    for i in range(3):
        util.animar(obj, "scale", fs, [obj.scale[i], 0.001], index=i, interp="BEZIER")
    mover.visivel(obj, 0, f0 + dur, recursivo=False)
