# Planos de câmara de cada cena da colónia (ver comum/camara.py): t (s), cam, alvo, lente (mm), corte.
# O assunto fica à esquerda do centro (shift_x) ou em baixo: do lado direito do ecrã, em cima, está o painel dos
# destaques. O chão da cratera está à cota 0.
#
# DESENHO: as durações (s) para que estes planos e os acontecimentos da colónia foram desenhados. Se o roteiro
# tiver outras, tudo estica ou encolhe na proporção (comum/base.py).

from comum import camara

DESENHO = {
    "abertura": 18.0, "m01": 15.5, "m02": 15.5, "m03": 15.0, "m04": 17.0, "m05": 18.0, "m06": 21.0,
    "m07": 18.0, "m08": 15.0, "m09": 16.0, "m10": 16.0, "m11": 21.0, "m12": 13.0, "fecho": 22.0,
}


def P(t, cam, alvo, lente, **kw):
    return dict(t=t, cam=cam, alvo=alvo, lente=lente, **kw)


PLANOS = {
    # antes do amanhecer a nave desce e pousa no meio de uma nuvem de pó; nasce o sol; a tripulação desce a rampa
    "abertura": [
        P(0.0, (34.0, -125.0, 5.0), (2.0, -30.0, 46.0), 26.0),
        P(9.0, (30.0, -118.0, 4.0), (0.0, -30.0, 9.0), 26.0),
        P(9.0, (16.0, -66.0, 3.0), (0.0, -38.0, 4.5), 30.0, corte=True),
        P(14.0, (14.0, -68.0, 3.4), (-1.0, -40.0, 3.6), 30.0),
        P(14.0, (26.0, -110.0, 18.0), (0.0, -10.0, 4.0), 26.0, corte=True),
        P(18.0, (22.0, -114.0, 24.0), (-4.0, 10.0, 4.0), 26.0),
    ],
    # janeiro: a base monta-se (observatório, estufa, reator, torre); o armazém e a nave de carga; o primeiro rover
    "m01": [
        P(0.0, (34.0, -96.0, 24.0), (0.0, 10.0, 4.0), 26.0),
        P(7.9, (24.0, -100.0, 26.0), (-10.0, 20.0, 4.0), 26.0),
        P(7.9, (-40.0, -52.0, 8.0), (-86.0, -24.0, 12.0), 24.0, corte=True),
        P(12.4, (-42.0, -54.0, 8.5), (-86.0, -22.0, 7.0), 24.0),
        P(12.4, (-58.0, -36.0, 2.6), (-70.0, -14.0, 1.5), 30.0, corte=True),
        P(15.5, (-56.0, -38.0, 2.8), (-62.0, -24.0, 1.5), 30.0),
    ],
    # fevereiro: à frente da estufa um robô divide-se em seis; o cabo de dados do armazém ao reator
    "m02": [
        P(0.0, (36.0, 2.0, 3.4), (38.0, 17.0, 1.6), 32.0),
        P(8.0, (37.0, 3.0, 3.2), (38.5, 17.0, 1.4), 32.0),
        P(8.0, (-40.0, 26.0, 18.0), (-42.0, -4.0, 2.0), 26.0, corte=True),
        P(15.5, (-6.0, 26.0, 18.0), (20.0, -12.0, 2.0), 26.0),
    ],
    # março: o observatório abre-se, sobe o telescópio, acendem-se os gráficos; caixas por lote; a segunda estufa
    "m03": [
        P(0.0, (-38.0, 38.0, 6.0), (-48.0, 64.0, 6.0), 28.0),
        P(8.4, (-40.0, 40.0, 6.5), (-48.0, 66.0, 7.0), 28.0),
        P(8.4, (-70.0, -24.0, 9.0), (-72.0, -2.0, 1.6), 28.0, corte=True),
        P(11.6, (-69.0, -23.0, 9.5), (-72.0, -2.0, 1.6), 28.0),
        P(11.6, (62.0, 22.0, 10.0), (42.0, 50.0, 3.0), 28.0, corte=True),
        P(15.0, (63.0, 24.0, 10.0), (42.0, 50.0, 3.5), 28.0),
    ],
    # abril: as estufas e a nave de carga; a antena grande aparece à porta da torre, vira-se para a Terra e liga-se;
    # de longe, o feixe sobe por cima da colónia até ao ponto azul no céu
    "m04": [
        P(0.0, (92.0, -8.0, 22.0), (46.0, 40.0, 2.0), 26.0),
        P(8.0, (90.0, -12.0, 23.0), (44.0, 40.0, 2.0), 26.0),
        P(8.0, (64.5, -60.5, 2.8), (71.0, -52.6, 2.4), 32.0, corte=True),
        P(12.6, (65.0, -61.5, 3.2), (71.5, -51.5, 3.6), 30.0),
        P(12.6, (44.0, -108.0, 4.0), (90.0, -30.0, 22.0), 24.0, corte=True),
        P(17.0, (41.0, -110.0, 4.5), (86.0, -26.0, 26.0), 24.0),
    ],
    # maio: os robôs saem da oficina; a nave de carga levanta voo da pista; a colónia vista de trás dos quartos
    "m05": [
        P(0.0, (28.0, -6.0, 4.4), (44.0, 6.0, 3.0), 28.0),
        P(8.8, (29.0, -5.0, 4.6), (44.0, 4.0, 3.0), 28.0),
        P(8.8, (-50.0, -96.0, 8.0), (-102.0, -28.0, 14.0), 24.0, corte=True),
        P(11.2, (-52.0, -97.0, 8.5), (-99.0, -22.0, 30.0), 24.0),
        P(11.2, (-34.0, -104.0, 12.0), (-14.0, -40.0, 3.0), 26.0, corte=True),
        P(18.0, (-28.0, -106.0, 13.0), (-8.0, -38.0, 4.0), 26.0),
    ],
    # junho: o chão da cúpula e o letreiro; a estrutura sobe; os rovers da obra chegam e os primeiros painéis
    # encaixam-se; a cúpula vista de oeste, por cima da colónia
    "m06": [
        P(0.0, (34.0, 42.0, 14.0), (22.0, 100.0, 4.0), 26.0),
        P(8.2, (30.0, 46.0, 14.0), (22.0, 104.0, 4.0), 26.0),
        P(8.2, (-12.0, 52.0, 20.0), (22.0, 122.0, 14.0), 24.0, corte=True),
        P(12.5, (-10.0, 56.0, 22.0), (22.0, 122.0, 15.0), 24.0),
        P(12.5, (32.0, 60.0, 4.0), (16.0, 88.0, 5.0), 26.0, corte=True),
        P(16.8, (30.0, 62.0, 4.4), (16.0, 90.0, 6.0), 26.0),
        P(16.8, (-34.0, 56.0, 12.0), (22.0, 118.0, 10.0), 26.0, corte=True),
        P(21.0, (-30.0, 60.0, 13.0), (22.0, 120.0, 11.0), 26.0),
    ],
    # julho: ao pôr do sol, os painéis continuam a encaixar-se na cúpula; a colónia vista de cima; cai a noite e a
    # cúpula acende-se por dentro, com os rovers a chegar de faróis acesos
    "m07": [
        P(0.0, (34.0, 64.0, 6.0), (18.0, 100.0, 10.0), 26.0),
        P(6.5, (31.0, 66.0, 6.5), (18.0, 102.0, 11.0), 26.0),
        P(6.5, (60.0, -70.0, 30.0), (10.0, 50.0, 5.0), 26.0, corte=True),
        P(11.5, (56.0, -72.0, 32.0), (8.0, 56.0, 5.0), 26.0),
        P(11.5, (-6.0, 60.0, 2.6), (20.0, 104.0, 13.0), 24.0, corte=True),
        P(18.0, (-4.0, 63.0, 3.0), (20.0, 106.0, 14.0), 24.0),
    ],
    # agosto: as bancas dentro da cúpula (vistas de cima) e os painéis luminosos à volta
    "m08": [
        P(0.0, (8.0, 95.0, 5.0), (24.0, 108.0, 1.6), 24.0),
        P(8.4, (10.0, 97.0, 5.5), (26.0, 110.0, 1.6), 24.0),
        P(8.4, (22.0, 48.0, 10.0), (22.0, 88.0, 14.0), 28.0, corte=True),
        P(15.0, (20.0, 52.0, 11.0), (22.0, 90.0, 14.0), 28.0),
    ],
    # setembro: pôr do sol azul; os sete gomos acendem-se; os dados de todos os lugares a chegar à cúpula
    "m09": [
        P(0.0, (-20.0, 40.0, 12.0), (22.0, 122.0, 20.0), 24.0),
        P(7.2, (-16.0, 44.0, 13.0), (22.0, 122.0, 20.0), 24.0),
        P(7.2, (60.0, -60.0, 60.0), (10.0, 60.0, 10.0), 24.0, corte=True),
        P(16.0, (54.0, -66.0, 62.0), (8.0, 62.0, 10.0), 24.0),
    ],
    # outubro: a troca do núcleo do reator (o velho sai pela grua, o novo desce da nave de carga); os silos do
    # armazém; a cúpula cada vez mais cheia, com os rovers da obra
    "m10": [
        P(0.0, (32.0, -46.0, 10.0), (52.0, -15.0, 12.0), 24.0),
        P(8.5, (30.0, -47.0, 9.0), (51.0, -15.0, 7.0), 24.0),
        P(8.5, (-40.0, 0.0, 9.0), (-46.0, 18.0, 1.5), 28.0, corte=True),
        P(12.3, (-39.0, 1.0, 9.0), (-46.0, 18.0, 1.5), 28.0),
        P(12.3, (34.0, 60.0, 6.0), (18.0, 96.0, 12.0), 28.0, corte=True),
        P(16.0, (32.0, 62.0, 6.5), (18.0, 98.0, 12.0), 28.0),
    ],
    # novembro: tempestade de poeira; os gomos ganham as cores dos grupos; a tempestade passa pela nave; as estufas;
    # a colónia cheia
    "m11": [
        P(0.0, (50.0, 60.0, 10.0), (22.0, 122.0, 20.0), 26.0),
        P(8.8, (48.0, 58.0, 11.0), (22.0, 122.0, 20.0), 26.0),
        P(8.8, (26.0, -64.0, 4.0), (2.0, -32.0, 7.0), 28.0, corte=True),
        P(12.4, (25.0, -63.0, 4.2), (2.0, -32.0, 7.5), 28.0),
        P(12.4, (70.0, 0.0, 8.0), (60.0, 40.0, 2.0), 28.0, corte=True),
        P(15.6, (71.0, 2.0, 8.5), (60.0, 40.0, 2.0), 28.0),
        P(15.6, (40.0, -110.0, 45.0), (0.0, 30.0, 5.0), 26.0, corte=True),
        P(21.0, (30.0, -115.0, 46.0), (0.0, 30.0, 5.0), 26.0),
    ],
    # dezembro: o placar do ano, barra a barra; a árvore de Natal à frente da cúpula acesa, com a tripulação à volta
    "m12": [
        P(0.0, (-2.0, 30.0, 5.0), (-8.0, 44.0, 6.5), 30.0),
        P(6.8, (-1.0, 31.0, 5.0), (-8.0, 44.0, 6.5), 32.0),
        P(6.8, (-18.0, 56.0, 3.4), (0.0, 86.0, 7.0), 30.0, corte=True),
        P(13.0, (-17.0, 58.0, 3.8), (0.0, 86.0, 7.5), 30.0),
    ],
    # fecho: a colónia à noite; os drones sobem e desenham o ano que vem por cima da cúpula; a câmara sobe
    "fecho": [
        P(0.0, (-10.0, -60.0, 18.0), (20.0, 60.0, 20.0), 24.0),
        P(13.5, (10.0, -80.0, 60.0), (22.0, 170.0, 100.0), 26.0),
        P(22.0, (10.0, -95.0, 80.0), (22.0, 175.0, 110.0), 26.0),
    ],
}


def pontos_baixos(raio=7.0, altura=15.0):
    """(x, y, raio) à volta de cada posição baixa da câmara, para não pousar lá nenhum módulo."""
    return [(p["cam"][0], p["cam"][1], raio) for ps in PLANOS.values() for p in ps if p["cam"][2] < altura]


def construir(ctx):
    planos = {c["id"]: PLANOS[c["id"]] for c in ctx.cena["cenas"]}
    cam = camara.construir(ctx, planos)
    cam.data.shift_x = 0.1
