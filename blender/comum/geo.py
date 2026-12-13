# Construção de malhas por peças: caixas, cilindros, tubos entre dois pontos, esferas, prismas, polígonos.
# Junta tudo numa só malha com vários materiais (um objeto por peça seria pesado com milhares de peças).
# Os vértices e faces acumulam-se em listas e vão para a malha de uma vez (os operadores do bmesh ficam
# cada vez mais lentos à medida que a malha cresce).

import math

import bpy
from mathutils import Matrix, Vector

from rc import util


class Malha:
    def __init__(self):
        self.vs = []
        self.fs = []
        self.fm = []  # material de cada face
        self.fl = []  # face lisa?
        self.mats = []

    def _mi(self, mat):
        if mat not in self.mats:
            self.mats.append(mat)
        return self.mats.index(mat)

    def _add(self, verts, faces, mat, liso=False):
        b = len(self.vs)
        self.vs.extend(tuple(v) for v in verts)
        mi = self._mi(mat)
        for f in faces:
            self.fs.append(tuple(b + i for i in f))
            self.fm.append(mi)
            self.fl.append(liso)
        return list(range(b, b + len(verts)))

    # ---- primitivas (faces com normais para fora)

    def caixa(self, centro, tam, mat, rot=0.0):
        """Caixa com centro e tamanho (x, y, z); `rot` roda em z à volta do centro."""
        cx, cy, cz = centro
        hx, hy, hz = tam[0] / 2, tam[1] / 2, tam[2] / 2
        c, s = math.cos(rot), math.sin(rot)
        vs = []
        for z in (-hz, hz):
            for x, y in ((-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy)):
                vs.append((cx + x * c - y * s, cy + x * s + y * c, cz + z))
        fs = [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        return self._add(vs, fs, mat)

    def bloco(self, x0, x1, y0, y1, z0, z1, mat):
        return self.caixa(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), mat)

    def _anel(self, n, r, z):
        return [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z) for i in range(n)]

    def _cil_local(self, raio, altura, seg, raio_topo, tampa):
        rt = raio if raio_topo is None else raio_topo
        vs = self._anel(seg, raio, 0.0) + self._anel(seg, rt, altura)
        fs = [(i, (i + 1) % seg, seg + (i + 1) % seg, seg + i) for i in range(seg)]
        if tampa:
            fs.append(tuple(reversed(range(seg))))
            fs.append(tuple(range(seg, 2 * seg)))
        return vs, fs

    def cilindro(self, base, raio, altura, mat, seg=12, raio_topo=None, eixo="Z", liso=True, tampa=True):
        vs, fs = self._cil_local(raio, altura, seg, raio_topo, tampa)
        if eixo == "X":
            vs = [(z, y, -x) for x, y, z in vs]
        elif eixo == "Y":
            vs = [(x, z, -y) for x, y, z in vs]
        bx, by, bz = base
        vs = [(x + bx, y + by, z + bz) for x, y, z in vs]
        # com eixo trocado as faces mantêm a orientação (rotação própria)
        return self._add(vs, fs, mat, liso)

    def tubo(self, a, b, raio, mat, seg=6, liso=False):
        """Cilindro de a até b (barras de treliças, cabos, pernas)."""
        a, b = Vector(a), Vector(b)
        d = b - a
        Ld = d.length
        if Ld < 1e-6:
            return []
        vs, fs = self._cil_local(raio, Ld, seg, None, True)
        q = Vector((0, 0, 1)).rotation_difference(d / Ld).to_matrix()
        vs = [tuple(q @ Vector(v) + a) for v in vs]
        return self._add(vs, fs, mat, liso)

    def esfera(self, centro, raio, mat, seg=12, esc=(1, 1, 1)):
        u, v = seg, max(4, seg // 2)
        vs = [(0, 0, -raio)]
        for j in range(1, v):
            phi = -math.pi / 2 + math.pi * j / v
            for i in range(u):
                th = 2 * math.pi * i / u
                vs.append((raio * math.cos(phi) * math.cos(th), raio * math.cos(phi) * math.sin(th), raio * math.sin(phi)))
        vs.append((0, 0, raio))
        topo = len(vs) - 1
        fs = []
        for i in range(u):
            fs.append((0, 1 + (i + 1) % u, 1 + i))
        for j in range(v - 2):
            r0, r1 = 1 + j * u, 1 + (j + 1) * u
            for i in range(u):
                fs.append((r0 + i, r0 + (i + 1) % u, r1 + (i + 1) % u, r1 + i))
        rl = 1 + (v - 2) * u
        for i in range(u):
            fs.append((rl + i, rl + (i + 1) % u, topo))
        cx, cy, cz = centro
        vs = [(x * esc[0] + cx, y * esc[1] + cy, z * esc[2] + cz) for x, y, z in vs]
        return self._add(vs, fs, mat, True)

    def prisma(self, contorno, z0, z1, mat, liso=False):
        """Extrude um contorno (lista de (x, y), sentido anti-horário) de z0 a z1."""
        n = len(contorno)
        vs = [(x, y, z0) for x, y in contorno] + [(x, y, z1) for x, y in contorno]
        fs = [tuple(reversed(range(n))), tuple(range(n, 2 * n))]
        fs += [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
        return self._add(vs, fs, mat, liso)

    def poligono(self, pts, mat, liso=False):
        """Face plana a partir de pontos 3D (a normal segue a ordem dos pontos)."""
        return self._add(pts, [tuple(range(len(pts)))], mat, liso)

    def grelha(self, nx, ny, ponto, mat, liso=True):
        """Superfície em grelha: ponto(i, j) → (x, y, z) para i em 0..nx, j em 0..ny."""
        vs = [ponto(i, j) for j in range(ny + 1) for i in range(nx + 1)]
        fs = []
        for j in range(ny):
            for i in range(nx):
                a = j * (nx + 1) + i
                fs.append((a, a + 1, a + nx + 2, a + nx + 1))
        return self._add(vs, fs, mat, liso)

    def trelica(self, a, b, largura, altura, mat, passo=2.5, r=0.08, r_banzo=None, cima=(0, 0, 1)):
        """Viga em treliça (secção retangular) de a até b: quatro banzos e diagonais em ziguezague."""
        a, b = Vector(a), Vector(b)
        d = (b - a).normalized()
        up = Vector(cima)
        if abs(d.dot(up)) > 0.99:
            up = Vector((1, 0, 0))
        lado = d.cross(up).normalized()
        up = lado.cross(d).normalized()
        rb = r_banzo or r * 1.6
        cantos = [lado * sx * largura / 2 + up * sz * altura / 2 for sx in (-1, 1) for sz in (-1, 1)]
        for c in cantos:
            self.tubo(a + c, b + c, rb, mat, seg=4)
        n = max(1, round((b - a).length / passo))
        for i in range(n):
            p0 = a.lerp(b, i / n)
            p1 = a.lerp(b, (i + 1) / n)
            c = cantos
            for i0, i1 in ((0, 1), (2, 3), (0, 2), (1, 3)):
                self.tubo(p0 + c[i0], p1 + c[i1], r, mat, seg=4)

    def objeto(self, nome, col, pai=None, loc=(0, 0, 0)):
        me = bpy.data.meshes.new(nome)
        me.from_pydata(self.vs, [], self.fs)
        me.polygons.foreach_set("material_index", self.fm)
        me.polygons.foreach_set("use_smooth", self.fl)
        me.validate()
        for m in self.mats:
            me.materials.append(m)
        o = util.objeto(nome, me, col, loc)
        if pai:
            o.parent = pai
        return o


def vazio(nome, col, pai=None, loc=(0, 0, 0)):
    o = util.objeto(nome, None, col, loc)
    o.empty_display_size = 0.5
    if pai:
        o.parent = pai
    return o


def mat(nome, cor, rug=0.5, metal=0.0, **extra):
    m = bpy.data.materials.get(nome)
    if m:
        return m
    c = util.hex_rgb(cor) if isinstance(cor, str) else (*cor[:3], 1)
    return util.material(nome, c, rug=rug, metal=metal, **extra)


def mat_luz(nome, cor, forca, noite=False, base=0.0, global_="noite"):
    """Material que emite luz. Com noite=True, a força segue um valor do Controlo (por omissão 'noite'):
    `base` de dia, `forca` quando o valor é 1."""
    m = bpy.data.materials.get(nome)
    if m:
        return m
    c = util.hex_rgb(cor) if isinstance(cor, str) else (*cor[:3], 1)
    m = util.material(nome, (c[0] * 0.3, c[1] * 0.3, c[2] * 0.3, 1), rug=0.4, **{"Emission Color": c, "Emission Strength": forca})
    if noite:
        nt = m.node_tree
        nos = util.Nos(nt)
        ctl = util.controlo_no(nos)
        f = nos.math("MULTIPLY_ADD", ctl.outputs[global_], forca - base, base)
        nt.links.new(f, nt.nodes["Principled BSDF"].inputs["Emission Strength"])
    return m
