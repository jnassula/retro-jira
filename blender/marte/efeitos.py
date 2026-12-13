# Pequenas animações partilhadas pelos módulos da colónia: surgir (cresce com um ressalto), crescer (sobe num
# eixo, como uma obra), oscilar (sobe e desce para sempre), a emissão animada de um material, os letreiros em 3D
# (com o nome curto do grupo do lugar) e as luzes reais que seguem a noite.

import math

from comum import ceu as ceu_comum
from comum import mover
from rc import util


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


def crescer(obj, f0, f1, eixo=2):
    """Escala de 0 a 1 num eixo entre f0 e f1 (obra a subir)."""
    util.animar(obj, "scale", [0, f0, f1], [0.001, 0.001, 1.0], index=eixo, interp="BEZIER")
    mover.visivel(obj, f0)


def emissao(m, frames, valores, interp="BEZIER"):
    """Anima a força da emissão de um material (desliga o que estiver ligado a ela)."""
    b = m.node_tree.nodes["Principled BSDF"]
    for l in list(m.node_tree.links):
        if l.to_socket == b.inputs["Emission Strength"]:
            m.node_tree.links.remove(l)
    util.animar(m.node_tree, 'nodes["Principled BSDF"].inputs["Emission Strength"].default_value', frames, valores, interp=interp)


def texto(nome, s, col, loc, tam, material, peso=800, extr=0.12, rot_z=0.0, pai=None, alinhar="CENTER", largura=None):
    """Letras em pé viradas para -y (para sul, para a câmara), base em loc. Com `largura`, encolhe o texto para
    não passar dessa largura (os nomes dos grupos têm tamanhos muito diferentes)."""
    me = util.texto_malha(s, util.fonte(peso), tamanho=tam, extrusao=extr, alinhar=alinhar)
    if largura and me.vertices:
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
    """O que se escreve no letreiro de um lugar: o nome curto do grupo, em maiúsculas; None se não há grupo."""
    if not ctx.tem_grupo(lugar):
        return None
    s = (ctx.curto(lugar) or ctx.nome(lugar) or "").strip()
    return s.upper() or None


def luzes_noite(ctx):
    """Energia das luzes reais (holofotes) a seguir o valor 'noite' do céu."""
    am = ctx.amostras_look
    fs = [a[0] for a in am]
    noite = [ceu_comum.valor(a, b, t, "noite") for _, a, b, t in am]
    for ld, e in getattr(ctx, "luzes_noite", []):
        util.animar(ld, "energy", fs, [e * v for v in noite])
