# Céu e luz de cada mês no porto: madrugada de nevoeiro na abertura (o nevoeiro levanta com o farol),
# manhãs de inverno, meio-dia de abril, fim de tarde de junho (Santos Populares), turno da noite com chuva
# em novembro, Natal à noite em dezembro e no fecho.

import math

from comum import ceu

GLOBAIS = ["noite", "chuva", "natal", "outono", "neve", "folhas", "queda_neve"]

LOOKS = {
    "abertura": dict(ceu="kloofendal_28d_misty_puresky", forca=0.38, expo=-0.15, noite=0.45, neblina=0.95),
    "m01": dict(ceu="qwantani_morning_puresky", expo=-0.45, neblina=0.55),
    "m02": dict(ceu="qwantani_mid_morning_puresky", expo=-0.35),
    "m03": dict(ceu="kloofendal_38d_partly_cloudy_puresky", expo=-0.1),
    "m04": dict(ceu="qwantani_noon_puresky", expo=-0.1),
    "m05": dict(ceu="kloofendal_48d_partly_cloudy_puresky"),
    "m06": dict(ceu="qwantani_late_afternoon_puresky", expo=-0.05),
    "m07": dict(ceu="qwantani_noon_puresky", expo=0.0),
    "m08": dict(ceu="qwantani_afternoon_puresky"),
    "m09": dict(ceu="qwantani_late_afternoon_puresky", outono=0.2),
    "m10": dict(ceu="qwantani_mid_morning_puresky", expo=-0.2, outono=0.6, folhas=0.3),
    "m11": dict(ceu="kloofendal_overcast_puresky", forca=0.11, expo=0.45, noite=0.92, chuva=1.0, neblina=0.75, outono=0.8),
    "m12": dict(ceu="qwantani_night_puresky", forca=0.08, expo=0.35, noite=0.95, natal=1.0, neblina=0.45),
    "fecho": dict(ceu="qwantani_night_puresky", forca=0.06, expo=0.4, noite=1.0, natal=1.0, neblina=0.4),
}

# a meio da abertura o nevoeiro levanta e nasce o dia (segundos de desenho: esticam com a cena)
EVENTOS = [
    ("abertura", 9.0, 6.0, dict(ceu="qwantani_morning_puresky", forca=1.0, expo=-0.35, noite=0.0, neblina=0.6)),
]


def construir(ctx):
    eventos = [(c, s * ctx.escala(c), d * ctx.escala(c), alt) for c, s, d, alt in EVENTOS]
    ceu.construir(ctx, LOOKS, GLOBAIS, eventos, mist=(40.0, 520.0), bloom=0.45, sol_alvo=math.radians(-128))
