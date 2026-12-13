# Prepara a vegetação do Poly Haven para centenas de cópias: as árvores originais têm 1 a 7 milhões de
# triângulos. Os troncos e ramos são simplificados e as folhas rareadas (cada folha que fica cresce
# para a copa continuar cheia). Resultado: blender/assets/cache/vegetacao.blend, uma coleção por planta,
# com a base no chão (z = 0) e a altura real em metros na propriedade "altura".
#
#   blender -b --factory-startup -P blender/preparar_vegetacao.py

import os
import random
import sys
import time

import bmesh
import bpy
from mathutils import Vector

RAIZ = os.path.dirname(os.path.abspath(__file__))
MODELOS = os.path.join(RAIZ, "assets", "modelos")
SAIDA = os.path.join(RAIZ, "assets", "cache", "vegetacao.blend")

# nome: (modelo, fração de folhas que fica, simplificação das folhas, simplificação da madeira)
PLANTAS = {
    # ~25–35 mil triângulos por árvore: são 300+ instâncias, e a geometria (com sombras) é o grosso do render
    "arvore_a": ("island_tree_01", 0.1, 0.3, 0.03),
    "arvore_b": ("island_tree_02", 0.12, 0.3, 0.04),
    "arvore_c": ("island_tree_03", 0.08, 0.3, 0.025),
    "arvore_d": ("tree_small_02", 0.08, 0.3, 0.12),
    "pinheiro": ("fir_tree_01", 0.03, 0.3, 0.012),
    "arbusto_a": ("shrub_01", 0.2, 0.4, 0.15),
    "arbusto_b": ("shrub_02", 1.0, 1.0, 1.0),
    "arbusto_c": ("shrub_03", 1.0, 1.0, 1.0),
}


def importar(modelo):
    pasta = os.path.join(MODELOS, modelo)
    gltf = next(f for f in os.listdir(pasta) if f.endswith(".gltf"))
    antes = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(pasta, gltf))
    return [o for o in bpy.data.objects if o not in antes]


def juntar(objs):
    """Junta todas as malhas num só objeto, com as transformações aplicadas."""
    malhas = [o for o in objs if o.type == "MESH"]
    bm = bmesh.new()
    mats = []
    for o in malhas:
        tmp = bmesh.new()
        tmp.from_mesh(o.data)
        tmp.transform(o.matrix_world)
        # remapeia os índices de material para a lista comum
        remap = []
        for m in o.data.materials:
            if m not in mats:
                mats.append(m)
            remap.append(mats.index(m))
        for f in tmp.faces:
            f.material_index = remap[f.material_index] if remap else 0
        me = bpy.data.meshes.new("tmp")
        tmp.to_mesh(me)
        tmp.free()
        bm.from_mesh(me)
        bpy.data.meshes.remove(me)
    me = bpy.data.meshes.new("junta")
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    for o in objs:
        bpy.data.objects.remove(o, do_unlink=True)
    return me


def e_folha(mat):
    n = (mat.name if mat else "").lower()
    return "leaves" in n or "leaf" in n or "folha" in n


def rarear_folhas(bm, folhas_idx, fracao, rng):
    """Mantém uma fração das ilhas de folhas e aumenta cada uma para compensar."""
    faces = [f for f in bm.faces if f.material_index in folhas_idx]
    if fracao >= 1 or not faces:
        return len(faces), len(faces)
    # ilhas: union-find pelos vértices partilhados
    pai = {}

    def raiz(v):
        while pai[v] != v:
            pai[v] = pai[pai[v]]
            v = pai[v]
        return v

    for f in faces:
        vs = [v.index for v in f.verts]
        for v in vs:
            pai.setdefault(v, v)
        r0 = raiz(vs[0])
        for v in vs[1:]:
            r = raiz(v)
            if r != r0:
                pai[r] = r0
    ilhas = {}
    for f in faces:
        ilhas.setdefault(raiz(f.verts[0].index), []).append(f)
    manter = []
    apagar = []
    for fs in ilhas.values():
        (manter if rng.random() < fracao else apagar).append(fs)
    escala = min(2.6, (1 / fracao) ** 0.5 * 0.95)
    bm.verts.ensure_lookup_table()
    for fs in manter:
        vs = {v for f in fs for v in f.verts}
        c = sum((v.co for v in vs), Vector()) / len(vs)
        for v in vs:
            v.co = c + (v.co - c) * escala
    bmesh.ops.delete(bm, geom=[f for fs in apagar for f in fs], context="FACES_ONLY")
    soltos = [v for v in bm.verts if not v.link_faces]
    bmesh.ops.delete(bm, geom=soltos, context="VERTS")
    return len(ilhas), len(manter)


def simplificar(obj, razao):
    if razao >= 1:
        return
    mod = obj.modifiers.new("simplificar", "DECIMATE")
    mod.ratio = razao
    dg = bpy.context.evaluated_depsgraph_get()
    nova = bpy.data.meshes.new_from_object(obj.evaluated_get(dg))
    velha = obj.data
    obj.modifiers.remove(mod)
    obj.data = nova
    bpy.data.meshes.remove(velha)


def tris(me):
    return sum(len(p.vertices) - 2 for p in me.polygons)


def preparar(nome, modelo, fracao, razao_folhas, razao, rng):
    t0 = time.time()
    me = juntar(importar(modelo))
    folhas_idx = {i for i, m in enumerate(me.materials) if e_folha(m)}
    antes = tris(me)

    # Separa folhas e madeira em duas malhas.
    def parte(folhas):
        bm = bmesh.new()
        bm.from_mesh(me)
        fora = [f for f in bm.faces if (f.material_index in folhas_idx) != folhas]
        bmesh.ops.delete(bm, geom=fora, context="FACES")
        return bm

    col = bpy.data.collections.new(nome)
    bpy.context.scene.collection.children.link(col)
    partes = []
    for folhas in (True, False):
        bm = parte(folhas)
        if not bm.faces:
            bm.free()
            continue
        info = rarear_folhas(bm, folhas_idx, fracao, rng) if folhas else None
        m = bpy.data.meshes.new(f"{nome}_{'folhas' if folhas else 'madeira'}")
        bm.to_mesh(m)
        bm.free()
        for mat in me.materials:
            m.materials.append(mat)
        o = bpy.data.objects.new(m.name, m)
        col.objects.link(o)
        simplificar(o, razao_folhas if folhas else razao)
        partes.append((o, info))
    bpy.data.meshes.remove(me)

    # Base no chão, centrada.
    mn = Vector((1e9,) * 3)
    mx = Vector((-1e9,) * 3)
    for o, _ in partes:
        for v in o.data.vertices:
            mn = Vector(map(min, mn, v.co))
            mx = Vector(map(max, mx, v.co))
    centro = Vector(((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, mn.z))
    for o, _ in partes:
        o.data.transform(__import__("mathutils").Matrix.Translation(-centro))
        o.data.update()
    col["altura"] = mx.z - mn.z
    col["largura"] = max(mx.x - mn.x, mx.y - mn.y)
    depois = sum(tris(o.data) for o, _ in partes)
    ilhas = next((i for _, i in partes if i), None)
    print(f"  {nome:10s} {modelo:16s} {antes/1000:7.0f}k → {depois/1000:5.0f}k tris ({' + '.join(f'{tris(o.data)/1000:.0f}k' for o, _ in partes)})  ilhas de folhas {ilhas}  altura {col['altura']:.1f} m  ({time.time()-t0:.0f} s)")


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rng = random.Random(7)
    so = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    for nome, (modelo, fracao, razao_folhas, razao) in PLANTAS.items():
        if so and nome not in so:
            continue
        preparar(nome, modelo, fracao, razao_folhas, razao, rng)
    # Só as coleções e o que usam; nada na cena.
    for col in bpy.data.collections:
        col.asset_mark() if hasattr(col, "asset_mark") else None
    os.makedirs(os.path.dirname(SAIDA), exist_ok=True)
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=SAIDA, compress=True)
    print("guardado", SAIDA)


main()
