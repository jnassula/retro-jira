# Base comum às histórias que crescem num só lugar (porto, colónia em Marte, parque de diversões):
# o contexto da construção, as entregas com o frame em que o contador as conta e as definições de render.
#
# Tempos: cada história foi coreografada para certas durações de cena (`ctx.desenho`, segundos por cena).
# O roteiro pode ter outras: `F(cena, s)` e a câmara esticam ou encolhem tudo na proporção, para os planos
# e os acontecimentos continuarem a bater certo uns com os outros.

import os

import bpy

from rc import util


class Contexto:
    def __init__(self, cena):
        self.cena = cena
        self.fps = cena["fps"]
        self.n = cena["totalFrames"]
        self.ano = cena["ano"]
        self.cores = {b["id"]: b["cor"] for b in cena["bairros"]}
        self.lugares = {b["id"]: b for b in cena["bairros"]}
        self.cenas = {c["id"]: c for c in cena["cenas"]}
        # durações (s) para que a história foi desenhada; vazio = as do roteiro
        self.desenho = {}
        self._cols = {}
        # referenciais móveis para a câmara: nome → função(frame) → (posição, matriz 3x3)
        self.refs = {}

    def col(self, nome):
        if nome not in self._cols:
            c = bpy.data.collections.new(nome)
            bpy.context.scene.collection.children.link(c)
            self._cols[nome] = c
        return self._cols[nome]

    def escala(self, cena_id):
        """Duração da cena no roteiro a dividir pela duração para que a história foi desenhada."""
        d = self.desenho.get(cena_id)
        c = self.cenas[cena_id]
        return (c["fim"] - c["inicio"]) / self.fps / d if d else 1.0

    def F(self, cena_id, seg=0.0):
        """Frame a `seg` segundos (de desenho) do início de uma cena."""
        return self.cenas[cena_id]["inicio"] + round(seg * self.escala(cena_id) * self.fps)

    def momento(self, marca, padrao=None):
        """Frame em que a voz começa a fala com esta `marca` no roteiro, ou `padrao` se não houver."""
        m = self.cena.get("momentos", {}).get(marca)
        return m["voz"] if m else padrao

    def nome(self, bairro):
        return self.lugares[bairro]["nome"]

    def curto(self, bairro):
        """Nome curto do grupo do lugar, para letreiros (vazio se o lugar não tem grupo)."""
        return self.lugares[bairro]["curto"]

    def tem_grupo(self, bairro):
        return self.lugares[bairro]["temGrupo"]

    def cena_do_frame(self, f):
        for c in self.cena["cenas"]:
            if c["inicio"] <= f < c["fim"]:
                return c["id"]
        return self.cena["cenas"][-1]["id"]

    def cor(self, bairro, a=1.0):
        return util.hex_rgb(self.cores[bairro], a)

    def entregas(self, bairro=None):
        """Entregas por ordem de chegada: dict(chave, bairro, frame, mes)."""
        meses = [c for c in self.cena["cenas"] if c["mes"] is not None]
        out = []
        for e in self.cena["entregas"]:
            if bairro and e["bairro"] != bairro:
                continue
            f = e["frame"]
            mes = next((c["mes"] for c in meses if c["inicio"] <= f < c["fim"]), 11)
            out.append(dict(chave=e["chave"], bairro=e["bairro"], frame=f, mes=mes))
        out.sort(key=lambda x: x["frame"])
        return out


def definicoes_render(ctx, qualidade, pasta_frames):
    sc = bpy.context.scene
    cena = ctx.cena
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x = cena["largura"]
    sc.render.resolution_y = cena["altura"]
    sc.render.resolution_percentage = 100
    sc.render.fps = cena["fps"]
    sc.frame_start = 0
    sc.frame_end = cena["totalFrames"] - 1
    ee = sc.eevee
    final = qualidade == "final"
    ee.taa_render_samples = 24 if final else 16
    ee.use_raytracing = True
    ee.ray_tracing_method = "SCREEN"
    ee.use_fast_gi = True
    ee.fast_gi_method = "GLOBAL_ILLUMINATION"
    ee.use_shadows = True
    ee.shadow_pool_size = "1024"
    ee.shadow_ray_count = 2 if final else 1
    ee.shadow_step_count = 8 if final else 4
    ee.volumetric_end = 400
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = 0.5
    sc.render.motion_blur_position = "START"  # ver os cortes em comum/camara.py
    ee.motion_blur_steps = 1
    vs = sc.view_settings
    vs.view_transform = "AgX"
    try:
        vs.look = "AgX - Medium High Contrast"
    except TypeError:
        pass
    img = sc.render.image_settings
    img.file_format = "PNG"
    img.color_mode = "RGB"
    img.color_depth = "8"
    img.compression = 15
    sc.render.filepath = os.path.join(pasta_frames, "#####")
    # retomável: não reescreve frames feitos e marca os que estão a ser feitos
    sc.render.use_overwrite = False
    sc.render.use_placeholder = True
    sc.render.use_persistent_data = True
