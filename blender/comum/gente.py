# Pessoas: figuras simples e estilizadas (estilizadas, com poucas peças), numa só malha
# por modelo, para haver muitas sem pesar. Andam em circuitos (comum/mover.py) ou ficam paradas em grupos.

import math
import random

import bmesh
import bpy
from mathutils import Matrix, Vector

from rc import util

PELES = [(0.78, 0.56, 0.43), (0.55, 0.38, 0.27), (0.9, 0.72, 0.6), (0.36, 0.24, 0.17)]


def _mat(nome, cor, rug=0.7, emissao=0.0):
    m = bpy.data.materials.get(nome)
    if m:
        return m
    return util.material(nome, (*cor[:3], 1), rug=rug, **({"Emission Color": (*cor[:3], 1), "Emission Strength": emissao} if emissao else {}))


def _peca(bm, tipo, loc, esc, mat_i, seg=10):
    if tipo == "esfera":
        r = bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=max(4, seg // 2), radius=0.5)
    else:
        r = bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=0.5, radius2=0.5, depth=1.0)
    vs = r["verts"]
    bmesh.ops.scale(bm, vec=esc, verts=vs)
    bmesh.ops.translate(bm, vec=loc, verts=vs)
    for f in {f for v in vs for f in v.link_faces}:
        f.material_index = mat_i
        f.smooth = True


def modelo(nome, roupa, calcas, pele, chapeu=None, colete=False, altura=1.75, braco_d=True):
    """Uma figura de pé (pés em z=0, frente +y). `chapeu`: cor de um capacete/boné; `colete`: refletor."""
    mats = [_mat(f"g_roupa_{nome}", roupa), _mat(f"g_calcas_{nome}", calcas), _mat(f"g_pele_{nome}", pele, rug=0.5)]
    if chapeu:
        mats.append(_mat(f"g_chapeu_{nome}", chapeu, rug=0.4))
    if colete:
        mats.append(_mat("g_colete", (1.0, 0.55, 0.05), rug=0.5, emissao=0.0))
    k = altura / 1.75
    bm = bmesh.new()
    for sx in (-1, 1):
        _peca(bm, "cil", (sx * 0.1, 0, 0.42), (0.15, 0.17, 0.84), 1)
        _peca(bm, "esfera", (sx * 0.1, 0.04, 0.04), (0.15, 0.24, 0.1), 1)
        if sx < 0 or braco_d:
            _peca(bm, "cil", (sx * 0.27, 0, 1.12), (0.11, 0.12, 0.58), 0)
            _peca(bm, "esfera", (sx * 0.27, 0, 0.8), (0.1, 0.1, 0.1), 2)
    _peca(bm, "cil", (0, 0, 1.12), (0.44, 0.27, 0.66), 0, seg=12)
    _peca(bm, "esfera", (0, 0, 1.44), (0.44, 0.28, 0.2), 0, seg=12)
    if colete:
        _peca(bm, "cil", (0, 0, 1.15), (0.46, 0.29, 0.5), len(mats) - 1, seg=12)
    _peca(bm, "esfera", (0, 0, 1.62), (0.26, 0.26, 0.3), 2, seg=14)
    if chapeu:
        _peca(bm, "esfera", (0, 0, 1.71), (0.29, 0.3, 0.2), 3, seg=14)
    bmesh.ops.scale(bm, vec=(k, k, k), verts=bm.verts)
    me = bpy.data.meshes.new(f"pessoa_{nome}")
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    return me


def variedade(semente, n=8, trabalho=False, colete_cor=None, roupas=None):
    """Lista de malhas de pessoas variadas (roupa, pele, capacete)."""
    rnd = random.Random(semente)
    roupas = roupas or [(0.2, 0.35, 0.6), (0.75, 0.2, 0.2), (0.9, 0.85, 0.75), (0.25, 0.5, 0.35), (0.95, 0.75, 0.2), (0.15, 0.15, 0.18), (0.6, 0.4, 0.7), (0.85, 0.45, 0.3)]
    calcas = [(0.12, 0.15, 0.25), (0.25, 0.22, 0.2), (0.35, 0.35, 0.38), (0.1, 0.1, 0.1)]
    out = []
    for i in range(n):
        roupa = rnd.choice(roupas)
        out.append(
            modelo(
                f"{semente}_{i}",
                (0.9, 0.5, 0.1) if trabalho else roupa,
                rnd.choice(calcas),
                rnd.choice(PELES),
                chapeu=((1.0, 0.85, 0.1) if rnd.random() < 0.6 else (0.95, 0.95, 0.95)) if trabalho else None,
                colete=trabalho,
                altura=rnd.uniform(1.62, 1.85),
            )
        )
    return out


def braco(nome, me_pessoa, col, pai, altura=1.75):
    """Braço direito solto (para acenar): pende de um vazio no ombro; roda em y para subir de lado."""
    k = altura / 1.75
    ombro = bpy.data.objects.new(f"{nome}_ombro", None)
    col.objects.link(ombro)
    ombro.parent = pai
    ombro.location = (0.27 * k, 0, 1.41 * k)
    bm = bmesh.new()
    _peca(bm, "cil", (0, 0, -0.29), (0.11, 0.12, 0.58), 0)
    _peca(bm, "esfera", (0, 0, -0.61), (0.1, 0.1, 0.1), 1)
    bmesh.ops.scale(bm, vec=(k, k, k), verts=bm.verts)
    me = bpy.data.meshes.new(f"{nome}_braco")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(me_pessoa.materials[0])
    me.materials.append(me_pessoa.materials[2])
    o = bpy.data.objects.new(f"{nome}_braco", me)
    col.objects.link(o)
    o.parent = ombro
    return ombro


def pessoa(nome, me, col, loc=(0, 0, 0), yaw=0.0):
    o = util.objeto(nome, me, col, loc)
    o.rotation_euler = (0, 0, yaw)
    o.visible_shadow = True
    return o


def andar(o, fase, periodo_passo=16, altura=0.045):
    """Balanço do passo (sobe e desce), com um modificador de ruído barato no delta z."""
    a = -fase * periodo_passo
    fc = util.animar(o, "delta_location", [a, a + periodo_passo / 2, a + periodo_passo], [0.0, altura, 0.0], index=2, interp="BEZIER")
    fc.modifiers.new("CYCLES")
    return o
