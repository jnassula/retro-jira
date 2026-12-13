# Monta o parque de diversões no Blender a partir de out/blender/cena.json (exportado por `npm run cena`) e guarda
# out/blender/retro.blend, pronto a renderizar.
#
#   blender -b --factory-startup -P blender/construir.py -- [--qualidade rascunho|final]

import argparse
import json
import os
import sys
import time

RAIZ = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, RAIZ)

import bpy

from comum import base

PROJETO = os.path.dirname(RAIZ)


def argumentos():
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--cena", default=os.path.join(PROJETO, "out/blender/cena.json"))
    p.add_argument("--blend", default=os.path.join(PROJETO, "out/blender/retro.blend"))
    p.add_argument("--frames", default=os.path.join(PROJETO, "out/blender/frames/"))
    p.add_argument("--qualidade", default="final", choices=["rascunho", "final"])
    return p.parse_args(argv)


def main():
    a = argumentos()
    t0 = time.time()
    cena = json.load(open(a.cena))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    ctx = base.Contexto(cena)
    for nome, f in passos(ctx):
        t = time.time()
        f()
        print(f"  {nome}: {time.time() - t:.1f} s", flush=True)
    base.definicoes_render(ctx, a.qualidade, a.frames)
    os.makedirs(os.path.dirname(a.blend), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=a.blend, compress=False)
    print(f"guardado {a.blend}: {len(bpy.data.objects)} objetos, {time.time() - t0:.0f} s")


def passos(ctx):
    from parque import camara, ceu, diversoes, eventos, luzes, marcos, terreno, vida

    # as durações para que a coreografia foi desenhada: com outras no roteiro, tudo estica na proporção
    ctx.desenho = dict(camara.DESENHO)
    return (
        ("céu e luz", lambda: ceu.construir(ctx)),
        ("terreno", lambda: terreno.construir(ctx)),
        ("diversões", lambda: diversoes.construir(ctx)),
        ("luzes das entregas", lambda: luzes.construir(ctx)),
        ("marcos", lambda: marcos.construir(ctx)),
        ("visitantes", lambda: vida.construir(ctx)),
        ("eventos", lambda: eventos.construir(ctx)),
        ("luzes da noite", lambda: eventos.luzes(ctx)),
        ("câmara", lambda: camara.construir(ctx)),
    )


main()
