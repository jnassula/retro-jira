# Utilitários comuns: conversão de coordenadas, animação rápida, materiais e malhas.

import math
import os

import bmesh
import bpy
from bpy_extras import anim_utils
from mathutils import Vector

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(RAIZ, "assets")
PROJETO = os.path.dirname(RAIZ)


# ---------- Coordenadas ----------
# O three.js usa y para cima; o Blender usa z. (x, y, z) three.js → (x, -z, y) Blender.


def V(x, y, z):
    return Vector((x, -z, y))


def XZ(x, z, y=0.0):
    """Ponto da planta (x, z do three.js) à altura y."""
    return Vector((x, -z, y))


def yaw_blender(yaw_three):
    """Rotação em torno do eixo vertical: no three.js 0 = a olhar para +z; no Blender, a frente do modelo é -y."""
    return yaw_three


# ---------- Coleções e objetos ----------


def colecao(nome, pai=None):
    c = bpy.data.collections.get(nome) or bpy.data.collections.new(nome)
    (pai or bpy.context.scene.collection).children.link(c) if c.name not in [x.name for x in (pai or bpy.context.scene.collection).children] else None
    return c


def objeto(nome, dados, col, loc=(0, 0, 0)):
    o = bpy.data.objects.new(nome, dados)
    o.location = loc
    col.objects.link(o)
    return o


# ---------- Animação ----------

_INTERP = {"CONSTANT", "LINEAR", "BEZIER"}


def _canal(idb, data_path, index):
    ad = idb.animation_data or idb.animation_data_create()
    if ad.action is None:
        ad.action = bpy.data.actions.new(f"{idb.name}_anim")
    if ad.action_slot is None:
        ad.action_slot = ad.action.slots.new(id_type=idb.id_type, name=idb.name)
    cb = anim_utils.action_ensure_channelbag_for_slot(ad.action, ad.action_slot)
    return cb.fcurves.find(data_path, index=index) or cb.fcurves.new(data_path, index=index)


def animar(idb, data_path, frames, valores, index=0, interp="LINEAR"):
    """Insere muitas chaves de uma vez (muito mais rápido que keyframe_insert)."""
    assert interp in _INTERP
    if not frames:
        return None
    fc = _canal(idb, data_path, index)
    n0 = len(fc.keyframe_points)
    fc.keyframe_points.add(len(frames))
    for i, (f, v) in enumerate(zip(frames, valores)):
        k = fc.keyframe_points[n0 + i]
        k.co = (f, v)
        k.interpolation = interp
        if interp == "BEZIER":
            k.handle_left_type = k.handle_right_type = "AUTO_CLAMPED"
    fc.update()
    return fc


def animar_vetor(idb, data_path, frames, vetores, interp="LINEAR"):
    for i in range(len(vetores[0])):
        animar(idb, data_path, frames, [v[i] for v in vetores], index=i, interp=interp)


# ---------- Easing (igual ao src/anim.ts) ----------


def clamp(v, lo=0.0, hi=1.0):
    return min(hi, max(lo, v))


def progresso(v, a, b):
    return (1.0 if v >= b else 0.0) if a == b else clamp((v - a) / (b - a))


def ease_in_out_sine(t):
    return -(math.cos(math.pi * t) - 1) / 2


def ease_out_back(t):
    c1 = 1.70158
    c3 = c1 + 1
    return 1 + c3 * (t - 1) ** 3 + c1 * (t - 1) ** 2


def ease_in_out_cubic(t):
    return 4 * t * t * t if t < 0.5 else 1 - (-2 * t + 2) ** 3 / 2


def ease_out_cubic(t):
    return 1 - (1 - t) ** 3


def hex_rgb(h, a=1.0):
    h = h.lstrip("#")
    srgb = [int(h[i : i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in srgb]
    return (*lin, a)


def misturar(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


# ---------- Malhas ----------


class Construtor:
    """Junta quads e caixas num bmesh, com material e UV por face (UV em metros)."""

    def __init__(self):
        self.bm = bmesh.new()
        self.uv = self.bm.loops.layers.uv.new("UVMap")
        self.jan = self.bm.faces.layers.float.new("jan")

    def quad(self, pts, mat, uvs=None, jan=None, normal=None):
        """Quad com material. `normal`: direção para onde a face deve apontar (inverte a ordem se preciso)."""
        pts = [tuple(p) for p in pts]
        if normal is not None:
            n = (Vector(pts[1]) - Vector(pts[0])).cross(Vector(pts[2]) - Vector(pts[0]))
            if n.dot(Vector(normal)) < 0:
                pts = pts[::-1]
                if uvs is not None:
                    uvs = uvs[::-1]
        vs = [self.bm.verts.new(p) for p in pts]
        f = self.bm.faces.new(vs)
        f.material_index = mat
        if uvs is None:
            # projeção no plano da face, em metros
            n = (Vector(pts[1]) - Vector(pts[0])).cross(Vector(pts[2]) - Vector(pts[0])).normalized()
            eixo_u = (Vector(pts[1]) - Vector(pts[0])).normalized()
            eixo_v = n.cross(eixo_u)
            o = Vector(pts[0])
            uvs = [((Vector(p) - o).dot(eixo_u), (Vector(p) - o).dot(eixo_v)) for p in pts]
        for loop, uv in zip(f.loops, uvs):
            loop[self.uv].uv = uv
        if jan is not None:
            f[self.jan] = jan
        return f

    def caixa(self, c, s, mat, sem=(), uv_mundo=True):
        """Caixa centrada em c com tamanho s. `sem`: faces a omitir ('+z', '-z', '+x', ...)."""
        cx, cy, cz = c
        hx, hy, hz = s[0] / 2, s[1] / 2, s[2] / 2
        P = lambda dx, dy, dz: (cx + dx * hx, cy + dy * hy, cz + dz * hz)
        faces = {
            "+z": [P(-1, -1, 1), P(1, -1, 1), P(1, 1, 1), P(-1, 1, 1)],
            "-z": [P(-1, 1, -1), P(1, 1, -1), P(1, -1, -1), P(-1, -1, -1)],
            "+x": [P(1, -1, -1), P(1, 1, -1), P(1, 1, 1), P(1, -1, 1)],
            "-x": [P(-1, 1, -1), P(-1, -1, -1), P(-1, -1, 1), P(-1, 1, 1)],
            "+y": [P(1, 1, -1), P(-1, 1, -1), P(-1, 1, 1), P(1, 1, 1)],
            "-y": [P(-1, -1, -1), P(1, -1, -1), P(1, -1, 1), P(-1, -1, 1)],
        }
        for k, pts in faces.items():
            if k not in sem:
                self.quad(pts, mat)

    def malha(self, nome, materiais):
        me = bpy.data.meshes.new(nome)
        bmesh.ops.remove_doubles(self.bm, verts=self.bm.verts, dist=1e-5)
        self.bm.to_mesh(me)
        self.bm.free()
        for m in materiais:
            me.materials.append(m)
        for p in me.polygons:
            p.use_smooth = False
        return me


# ---------- Materiais ----------


def material(nome, cor=(0.8, 0.8, 0.8, 1), rug=0.5, metal=0.0, emissao=None, forca=0.0, alpha=1.0, **extra):
    m = bpy.data.materials.get(nome)
    if m:
        return m
    m = bpy.data.materials.new(nome)
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = cor if len(cor) == 4 else (*cor, 1)
    b.inputs["Roughness"].default_value = rug
    b.inputs["Metallic"].default_value = metal
    if emissao:
        b.inputs["Emission Color"].default_value = emissao if len(emissao) == 4 else (*emissao, 1)
        b.inputs["Emission Strength"].default_value = forca
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha
    for k, v in extra.items():
        b.inputs[k].default_value = v
    m.diffuse_color = b.inputs["Base Color"].default_value
    return m


class Nos:
    """Atalho para montar árvores de nós."""

    def __init__(self, nt):
        self.nt = nt
        self.n = nt.nodes
        self.l = nt.links
        self.x = -200

    def no(self, tipo, **props):
        nd = self.n.new(tipo)
        nd.location = (self.x, 0)
        self.x -= 220
        for k, v in props.items():
            setattr(nd, k, v)
        return nd

    def liga(self, a, b):
        self.l.new(a, b)

    def math(self, op, a, b=None, c=None, clamp_=False):
        nd = self.no("ShaderNodeMath", operation=op)
        nd.use_clamp = bool(clamp_)
        for i, v in enumerate((a, b, c)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                nd.inputs[i].default_value = v
            else:
                self.liga(v, nd.inputs[i])
        return nd.outputs[0]

    def mix(self, tipo, fator, a, b, blend="MIX"):
        nd = self.no("ShaderNodeMix", data_type=tipo, blend_type=blend)
        ins = {"FLOAT": (0, 2, 3), "RGBA": (0, 6, 7), "VECTOR": (0, 4, 5)}[tipo]
        for i, v in zip(ins, (fator, a, b)):
            if isinstance(v, (int, float)):
                nd.inputs[i].default_value = v
            elif isinstance(v, tuple):
                nd.inputs[i].default_value = v
            else:
                self.liga(v, nd.inputs[i])
        return nd.outputs[{"FLOAT": 0, "RGBA": 2, "VECTOR": 1}[tipo]]


def imagem(caminho, cor=True):
    nome = os.path.basename(caminho)
    img = bpy.data.images.get(nome) or bpy.data.images.load(caminho, check_existing=True)
    img.colorspace_settings.name = "sRGB" if cor else "Non-Color"
    return img


def mapas(textura):
    """Ficheiros de uma textura do Poly Haven em blender/assets/texturas/<id>/."""
    pasta = os.path.join(ASSETS, "texturas", textura)
    fs = os.listdir(pasta)
    achar = lambda chave: next((os.path.join(pasta, f) for f in fs if f"_{chave}_" in f), None)
    return {"cor": achar("diff"), "normal": achar("nor_gl"), "rug": achar("rough"), "arm": achar("arm")}


def controlo_no(nos):
    """Nó de grupo com os valores globais animados (noite, neve, outono, ...)."""
    nd = nos.no("ShaderNodeGroup")
    nd.node_tree = bpy.data.node_groups["Controlo"]
    return nd


def material_pbr(nome, textura, escala=1.0, tinta=None, tinta_forca=0.0, rug_mult=1.0, normal_forca=1.0, coords="UV", neve=False, extra=None, antitile=False, variacao=0.0):
    """Material com as texturas do Poly Haven. `escala`: metros por repetição da textura.
    `neve`: as faces viradas para cima ficam brancas quando há neve. `extra(nos, bsdf, cor)`: ajustes.
    `antitile`: mistura duas amostras da textura (escala e rotação diferentes) com ruído grande,
    para a repetição não se ver ao longe. `variacao`: manchas grandes de tom (0 a 1)."""
    m = bpy.data.materials.get(nome)
    if m:
        return m
    m = bpy.data.materials.new(nome)
    nt = m.node_tree
    nos = Nos(nt)
    b = nt.nodes["Principled BSDF"]
    f = mapas(textura)
    tc = nos.no("ShaderNodeTexCoord")
    mp = nos.no("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1 / escala, 1 / escala, 1 / escala)
    nos.liga(tc.outputs["UV" if coords == "UV" else "Object"], mp.inputs["Vector"])
    # deslocamento aleatório por objeto, para cópias iguais não repetirem o padrão
    oi = nos.no("ShaderNodeObjectInfo")
    off = nos.math("MULTIPLY", oi.outputs["Random"], 37.0)
    comb = nos.no("ShaderNodeCombineXYZ")
    nos.liga(off, comb.inputs[0])
    nos.liga(off, comb.inputs[1])
    nos.liga(comb.outputs[0], mp.inputs["Location"])

    if antitile:
        mp2 = nos.no("ShaderNodeMapping")
        mp2.inputs["Scale"].default_value = (0.77 / escala, 0.77 / escala, 0.77 / escala)
        mp2.inputs["Rotation"].default_value[2] = 0.61
        mp2.inputs["Location"].default_value = (13.1, 7.7, 0)
        nos.liga(tc.outputs["UV" if coords == "UV" else "Object"], mp2.inputs["Vector"])
        rmask = nos.no("ShaderNodeTexNoise")
        rmask.inputs["Scale"].default_value = 1.0 / (escala * 5.0)
        rmask.inputs["Detail"].default_value = 3.0
        nos.liga(tc.outputs["Object"], rmask.inputs["Vector"])
        mr = nos.no("ShaderNodeMapRange")
        mr.inputs["From Min"].default_value = 0.44
        mr.inputs["From Max"].default_value = 0.56
        nos.liga(rmask.outputs[0], mr.inputs["Value"])
        mascara = mr.outputs[0]

    def tex(caminho, cor):
        def uma(mapa):
            t = nos.no("ShaderNodeTexImage")
            t.image = imagem(caminho, cor)
            if coords != "UV":
                t.projection = "BOX"
                t.projection_blend = 0.25
            nos.liga(mapa.outputs[0], t.inputs[0])
            return t

        t = uma(mp)
        if not antitile:
            return t
        t2 = uma(mp2)
        mx = nos.no("ShaderNodeMix", data_type="RGBA")
        nos.liga(mascara, mx.inputs[0])
        nos.liga(t.outputs[0], mx.inputs[6])
        nos.liga(t2.outputs[0], mx.inputs[7])
        return type("Amostra", (), {"outputs": [mx.outputs[2]]})

    cor = tex(f["cor"], True).outputs[0]
    if tinta:
        cor = nos.mix("RGBA", tinta_forca, cor, tinta, blend="MULTIPLY")
    # cor por objeto (variação de tom)
    cor = nos.mix("RGBA", 1.0, cor, oi.outputs["Color"], blend="MULTIPLY")
    if variacao:
        mancha = nos.no("ShaderNodeTexNoise")
        mancha.inputs["Scale"].default_value = 1.0 / (escala * 9.0)
        mancha.inputs["Detail"].default_value = 2.0
        nos.liga(tc.outputs["Object"], mancha.inputs["Vector"])
        tom = nos.no("ShaderNodeMapRange")
        tom.inputs["From Min"].default_value = 0.3
        tom.inputs["From Max"].default_value = 0.7
        tom.inputs["To Min"].default_value = 1.0 - variacao
        tom.inputs["To Max"].default_value = 1.0 + variacao * 0.6
        nos.liga(mancha.outputs[0], tom.inputs["Value"])
        cor = nos.mix("RGBA", 1.0, cor, tom.outputs[0], blend="MULTIPLY")
    if f["rug"]:
        rug = tex(f["rug"], False).outputs[0]
    elif f["arm"]:
        sep = nos.no("ShaderNodeSeparateColor")
        nos.liga(tex(f["arm"], False).outputs[0], sep.inputs[0])
        rug = sep.outputs[1]
    else:
        rug = None
    if rug is not None:
        rug = nos.math("MULTIPLY", rug, rug_mult, clamp_=True)
    if f["normal"]:
        nm = nos.no("ShaderNodeNormalMap")
        nm.inputs["Strength"].default_value = normal_forca
        nos.liga(tex(f["normal"], False).outputs[0], nm.inputs["Color"])
        nos.liga(nm.outputs[0], b.inputs["Normal"])
    if neve:
        ctl = controlo_no(nos)
        geo = nos.no("ShaderNodeNewGeometry")
        sepn = nos.no("ShaderNodeSeparateXYZ")
        nos.liga(geo.outputs["Normal"], sepn.inputs[0])
        cima = nos.math("SMOOTHSTEP" if False else "GREATER_THAN", sepn.outputs[2], 0.6)
        ruido = nos.no("ShaderNodeTexNoise")
        ruido.inputs["Scale"].default_value = 0.8
        nos.liga(tc.outputs["Object"], ruido.inputs["Vector"])
        mancha = nos.math("MULTIPLY", ctl.outputs["neve"], 1.6)
        mancha = nos.math("SUBTRACT", mancha, nos.math("MULTIPLY", ruido.outputs[0], 0.6))
        fator = nos.math("MULTIPLY", cima, mancha, clamp_=True)
        cor = nos.mix("RGBA", fator, cor, (0.85, 0.88, 0.92, 1))
        if rug is not None:
            rug = nos.mix("FLOAT", fator, rug, 0.55)
    nos.liga(cor, b.inputs["Base Color"])
    if rug is not None:
        nos.liga(rug, b.inputs["Roughness"])
    if extra:
        extra(nos, b, cor)
    return m


def texto_malha(texto, fonte, tamanho=1.0, extrusao=0.0, alinhar="CENTER", bevel=0.0):
    """Converte texto numa malha (centrada em x; base em y = 0, no plano XY)."""
    c = bpy.data.curves.new("txt", "FONT")
    c.font = fonte
    c.body = texto
    c.size = tamanho
    c.extrude = extrusao
    c.bevel_depth = bevel
    c.align_x = alinhar
    c.align_y = "BOTTOM"
    c.resolution_u = 6
    o = bpy.data.objects.new("txt", c)
    bpy.context.scene.collection.objects.link(o)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    bpy.data.objects.remove(o)
    bpy.data.curves.remove(c)
    return me


_FONTE = {}


def fonte(peso=700):
    if peso not in _FONTE:
        caminho = os.path.join(PROJETO, f"node_modules/@fontsource/bricolage-grotesque/files/bricolage-grotesque-latin-{peso}-normal.woff2")
        _FONTE[peso] = bpy.data.fonts.load(caminho, check_existing=True)
    return _FONTE[peso]
