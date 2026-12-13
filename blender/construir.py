# Monta "O porto da equipa" no Blender a partir de out/blender/cena.json (exportado por `npm run cena`)
# e guarda out/blender/retro.blend, pronto a renderizar.
#
#   blender -b --factory-startup -P blender/construir.py -- [--qualidade rascunho|final]
#
# Os módulos da história estão em blender/porto/ (o que acontece em cada mês: ver o README).

import argparse
import json
import os
import sys
import time

RAIZ = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, RAIZ)

import bpy

from comum import base
from porto import camara, ceu, contentores, eventos, marcos, navios, terreno, vida
from porto import layout as L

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
    ctx.desenho = dict(L.DESENHO)
    ctx.por_patio = L.entregas_por_patio(ctx)
    passos = (
        ("céu e luz", lambda: ceu.construir(ctx)),
        ("terreno", lambda: terreno.construir(ctx)),
        ("gruas", lambda: contentores.construir_gruas(ctx, ctx.por_patio)),
        ("contentores", lambda: contentores.construir_contentores(ctx, ctx.por_patio)),
        ("animação das gruas", lambda: contentores.animar_gruas(ctx, ctx.por_patio)),
        ("marcos", lambda: marcos.construir(ctx)),
        ("navios", lambda: navios.construir(ctx)),
        ("vida no cais", lambda: vida.construir(ctx)),
        ("eventos", lambda: eventos.construir(ctx)),
        ("câmara", lambda: camara.construir(ctx)),
    )
    for nome, f in passos:
        t = time.time()
        f()
        print(f"  {nome}: {time.time() - t:.1f} s", flush=True)
    base.definicoes_render(ctx, a.qualidade, a.frames)
    os.makedirs(os.path.dirname(a.blend), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=a.blend, compress=False)
    print(f"guardado {a.blend}: {len(bpy.data.objects)} objetos, {time.time() - t0:.0f} s")


main()
