# Céu e luz de cada mês no parque: madrugada na abertura (o sol nasce atrás da vila), manhã fria de janeiro,
# Carnaval em fevereiro, primavera em flor, Santos Populares ao fim da tarde, noites quentes de verão,
# pôr do sol laranja em setembro, outono, noite de chuva em novembro, mercado de Natal e fogo de artifício.

import math

from comum import ceu

GLOBAIS = ["noite", "chuva", "natal", "outono", "neve", "folhas", "queda_neve", "flor", "carnaval", "santos", "relva"]

LOOKS = {
    "abertura": dict(ceu="kloofendal_28d_misty_puresky", forca=0.32, expo=-0.1, noite=0.5, neblina=0.85),
    "m01": dict(ceu="qwantani_morning_puresky", expo=-0.45, neblina=0.5),
    "m02": dict(relva=1.0, ceu="qwantani_mid_morning_puresky", expo=-0.35, carnaval=1.0),
    "m03": dict(relva=1.0, ceu="kloofendal_38d_partly_cloudy_puresky", expo=-0.1, flor=1.0),
    "m04": dict(relva=1.0, ceu="qwantani_noon_puresky", expo=-0.1, flor=1.0),
    "m05": dict(relva=1.0, ceu="kloofendal_48d_partly_cloudy_puresky", flor=0.6),
    "m06": dict(relva=1.0, ceu="qwantani_late_afternoon_puresky", expo=-0.05, santos=1.0, noite=0.15),
    "m07": dict(relva=1.0, ceu="qwantani_dusk_2_puresky", forca=0.6, expo=0.15, noite=0.55),
    "m08": dict(relva=1.0, ceu="qwantani_night_puresky", forca=0.1, expo=0.3, noite=0.9, neblina=0.35),
    "m09": dict(relva=1.0, ceu="qwantani_sunset_puresky", forca=0.8, expo=0.0, noite=0.35, outono=0.2),
    "m10": dict(relva=1.0, ceu="qwantani_mid_morning_puresky", expo=-0.2, outono=0.7, folhas=0.5),
    "m11": dict(relva=1.0, ceu="kloofendal_overcast_puresky", forca=0.1, expo=0.45, noite=0.92, chuva=1.0, neblina=0.7, outono=0.8),
    "m12": dict(relva=1.0, ceu="qwantani_night_puresky", forca=0.08, expo=0.35, noite=0.95, natal=1.0, neblina=0.4),
    "fecho": dict(relva=1.0, ceu="qwantani_night_puresky", forca=0.06, expo=0.4, noite=1.0, natal=1.0, neblina=0.35),
}

# (cena, segundos de desenho, duração, alterações): a meio da abertura nasce o dia atrás da vila; em janeiro a relva
# espalha-se pelo recinto; em julho o dia acaba e o parque acende-se (antes de a roda começar a girar)
EVENTOS = [
    ("m01", 0.6, 7.2, dict(relva=1.0)),
    ("abertura", 8.0, 7.0, dict(ceu="qwantani_morning_puresky", forca=1.0, expo=-0.35, noite=0.0, neblina=0.55)),
    ("m07", 8.5, 5.0, dict(ceu="qwantani_night_puresky", forca=0.1, expo=0.3, noite=0.9, neblina=0.35)),
]


def construir(ctx):
    # os tempos dos eventos são de desenho: esticam com a cena, como tudo o resto
    eventos = [(c, s * ctx.escala(c), d * ctx.escala(c), alt) for c, s, d, alt in EVENTOS]
    ceu.construir(ctx, LOOKS, GLOBAIS, eventos, mist=(40.0, 520.0), bloom=0.55, sol_alvo=math.radians(-150))
