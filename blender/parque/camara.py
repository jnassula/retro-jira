# Planos de câmara de cada cena do parque (ver comum/camara.py): t (s de desenho), cam, alvo, lente (mm), corte.
# O assunto fica à esquerda do centro (shift_x): do lado direito do ecrã está o painel dos destaques.
# No mundo, z é a cota: o chão do parque está a 2 m.
# DESENHO: a duração (s) para que cada cena foi coreografada; com outras durações no roteiro, tudo estica.

from comum import camara

DESENHO = {
    "abertura": 18.0, "m01": 15.5, "m02": 15.5, "m03": 15.0, "m04": 18.0, "m05": 18.0, "m06": 21.0,
    "m07": 18.0, "m08": 15.0, "m09": 16.0, "m10": 16.0, "m11": 21.0, "m12": 13.0, "fecho": 22.0,
}


def P(t, cam, alvo, lente, **kw):
    return dict(t=t, cam=cam, alvo=alvo, lente=lente, **kw)


PLANOS = {
    # madrugada no descampado: chegam as carrinhas; a equipa levanta o arco; o parque monta-se
    "abertura": [
        P(0.0, (14.0, -112.0, 10.0), (-6.0, -52.0, 5.0), 28.0),
        P(8.6, (10.0, -104.0, 11.0), (-4.0, -46.0, 5.5), 28.0),
        P(8.6, (9.0, -80.0, 4.2), (0.0, -56.0, 6.5), 30.0, corte=True),
        P(13.2, (10.0, -82.0, 5.0), (0.0, -56.0, 7.0), 30.0),
        P(18.0, (16.0, -100.0, 24.0), (-8.0, 10.0, 4.0), 26.0),
    ],
    # janeiro: geradores novos; o comboio de carga (o letreiro acende-se); bilheteira com cancela e placar;
    # a roulote da comida com a bicicleta de entregas
    "m01": [
        P(0.0, (-35.0, -63.5, 3.4), (-38.0, -50.0, 4.0), 26.0),
        P(7.9, (-36.0, -62.5, 3.8), (-38.5, -50.0, 3.6), 28.0),
        P(7.9, (-42.0, 19.0, 9.0), (-62.0, 36.0, 4.0), 30.0, corte=True),
        P(12.0, (-44.0, 18.0, 9.5), (-64.0, 36.0, 4.0), 30.0),
        P(12.0, (-22.0, -62.0, 3.2), (-13.0, -51.0, 3.4), 32.0, corte=True),
        P(13.4, (-22.0, -61.0, 3.3), (-13.0, -50.5, 3.6), 32.0),
        P(13.4, (-27.0, -45.0, 4.2), (-32.0, -38.0, 3.0), 32.0, corte=True),
        P(15.5, (-27.5, -44.5, 4.2), (-32.0, -38.0, 3.1), 34.0),
    ],
    # fevereiro: abre a casa dos robôs, um robô divide-se em seis; o comboio e o carrossel; as etiquetas
    "m02": [
        P(0.0, (9.0, 8.0, 9.0), (8.0, 42.0, 4.0), 28.0),
        P(8.0, (10.0, 12.0, 8.0), (7.0, 40.0, 3.5), 28.0),
        P(8.0, (-18.0, 22.0, 13.0), (-50.0, 28.0, 3.0), 24.0, corte=True),
        P(15.5, (-19.0, 24.0, 13.5), (-52.0, 32.0, 3.0), 24.0),
    ],
    # março: a torre panorâmica sobe; uma luz em cada diversão, a segunda sala da casa dos robôs, caixas por lote
    "m03": [
        P(0.0, (-16.5, 34.0, 5.0), (-42.0, 72.0, 14.0), 26.0),
        P(8.4, (-17.5, 31.5, 8.0), (-42.0, 72.0, 34.0), 26.0),
        P(8.4, (40.0, -40.0, 30.0), (-20.0, 30.0, 5.0), 26.0, corte=True),
        P(15.0, (34.0, -44.0, 32.0), (-22.0, 30.0, 5.0), 26.0),
    ],
    # abril: comboio de robôs para a vila (acendem-se luzes nas casas); o cartaz do lugar 2 com um telemóvel;
    # o escorrega monta-se da estação até aos visitantes e as caixas descem
    "m04": [
        P(0.0, (24.0, 17.0, 4.2), (10.0, 38.0, 2.0), 30.0),
        P(4.4, (25.0, 18.0, 4.6), (14.0, 40.0, 2.4), 30.0),
        P(4.4, (37.0, 100.0, 7.0), (28.0, 168.0, 12.0), 30.0, corte=True),
        P(9.4, (36.0, 104.0, 7.5), (28.0, 170.0, 13.0), 30.0),
        P(9.4, (-2.0, 13.0, 4.0), (-12.5, 30.0, 4.6), 30.0, corte=True),
        P(12.6, (-3.0, 14.5, 4.3), (-12.5, 30.0, 4.7), 32.0),
        P(12.6, (-54.5, 20.0, 4.6), (-46.5, 29.5, 2.2), 30.0, corte=True),
        P(18.0, (-53.0, 19.2, 4.9), (-46.0, 29.5, 2.4), 32.0),
    ],
    # maio: a oficina faz robôs novos, que põem as chávenas a girar; o parque cheio; um balão de criança foge
    "m05": [
        P(0.0, (40.0, 4.0, 6.0), (29.0, 30.0, 3.0), 28.0),
        P(8.8, (41.0, 2.0, 7.0), (29.0, 28.0, 3.0), 28.0),
        P(8.8, (30.0, -90.0, 35.0), (-5.0, 20.0, 4.0), 26.0, corte=True),
        P(14.0, (20.0, -94.0, 34.0), (-8.0, 20.0, 4.0), 26.0),
        P(14.0, (-18.0, -48.0, 3.0), (-25.0, -36.0, 2.8), 34.0, corte=True),
        P(18.0, (-19.0, -47.0, 3.2), (-25.0, -36.0, 2.9), 36.0),
    ],
    # junho: a obra da roda (base, pernas, eixo, aro); Santos Populares na praça e as sardinhas; a roda completa,
    # com as primeiras cabines
    "m06": [
        P(0.0, (36.0, 26.0, 12.0), (44.0, 78.0, 14.0), 26.0),
        P(8.0, (37.0, 28.0, 13.0), (44.0, 78.0, 18.0), 26.0),
        P(8.0, (40.0, 34.0, 10.0), (44.0, 80.0, 24.0), 24.0, corte=True),
        P(13.0, (38.0, 32.0, 10.0), (44.0, 80.0, 26.0), 24.0),
        P(13.0, (4.0, -27.0, 2.2), (-12.0, -12.0, 4.8), 24.0, corte=True),
        P(17.0, (2.5, -27.5, 2.6), (-12.0, -11.0, 5.2), 24.0),
        P(17.0, (76.0, 28.0, 12.0), (44.0, 80.0, 27.0), 22.0, corte=True),
        P(21.0, (73.0, 26.0, 13.0), (44.0, 80.0, 27.0), 22.0),
    ],
    # julho: a roulote dos gelados chega; anoitece e o parque acende-se; o portão da roda sobe do chão, com o
    # nome do grupo, abre-se e forma-se a fila; a roda começa a girar
    "m07": [
        P(0.0, (23.0, -49.0, 3.3), (13.5, -36.0, 2.7), 32.0),
        P(6.0, (21.5, -48.0, 3.5), (13.5, -36.0, 2.9), 32.0),
        P(6.0, (45.5, 49.5, 3.2), (44.0, 63.5, 3.6), 32.0, corte=True),
        P(12.0, (45.3, 50.0, 3.3), (44.0, 64.0, 3.8), 32.0),
        P(12.0, (56.0, 52.0, 5.0), (44.0, 80.0, 22.0), 24.0, corte=True),
        P(18.0, (60.0, 56.0, 7.0), (44.0, 80.0, 25.0), 24.0),
    ],
    # agosto: noite de verão; leitor de bilhetes à entrada da roda; cartazes coloridos à fila
    "m08": [
        P(0.0, (53.0, 56.3, 5.4), (43.0, 62.5, 3.6), 22.0),
        P(8.0, (53.5, 56.0, 5.8), (43.0, 62.8, 3.9), 22.0),
        P(8.0, (38.0, 46.0, 4.5), (37.0, 61.0, 3.0), 28.0, corte=True),
        P(15.0, (37.0, 45.5, 5.0), (37.5, 61.0, 3.6), 28.0),
    ],
    # setembro: um raio da roda acende-se por cada épico; a barraca de prémios; fios de luz para todo o lado
    "m09": [
        P(0.0, (44.0, 10.0, 8.0), (44.0, 80.0, 28.0), 26.0),
        P(7.0, (42.0, 14.0, 9.0), (44.0, 80.0, 28.0), 26.0),
        P(7.0, (34.0, -6.0, 5.0), (18.0, 14.0, 4.0), 30.0, corte=True),
        P(16.0, (36.0, -10.0, 7.0), (18.0, 16.0, 7.0), 28.0),
    ],
    # outubro: o carrossel ganha quatro cavalos novos sem parar de girar; vagonetas novas, todas iguais, no comboio
    "m10": [
        P(0.0, (-22.0, -10.0, 5.0), (-36.0, 8.0, 4.0), 32.0),
        P(11.5, (-23.0, -9.0, 5.5), (-36.0, 8.0, 4.5), 32.0),
        P(11.5, (-46.0, 18.0, 6.0), (-62.0, 36.0, 2.5), 30.0, corte=True),
        P(16.0, (-47.0, 17.0, 6.5), (-63.0, 36.0, 2.5), 30.0),
    ],
    # novembro: noite de chuva; cabines por segmento; letreiro novo à entrada; módulos iguais na casa dos robôs;
    # o parque cheio
    "m11": [
        P(0.0, (60.0, 40.0, 8.0), (44.0, 80.0, 26.0), 26.0),
        P(8.6, (58.0, 38.0, 9.0), (44.0, 80.0, 26.0), 26.0),
        P(8.6, (24.0, -72.0, 4.0), (15.0, -58.0, 4.6), 30.0, corte=True),
        P(12.4, (23.0, -71.0, 4.2), (15.0, -58.0, 4.6), 30.0),
        P(12.4, (-34.0, 30.0, 8.0), (-22.0, 45.0, 3.5), 28.0, corte=True),
        P(15.6, (-35.0, 29.0, 8.5), (-22.0, 45.0, 3.5), 28.0),
        P(15.6, (40.0, -110.0, 45.0), (0.0, 30.0, 5.0), 26.0, corte=True),
        P(21.0, (30.0, -115.0, 46.0), (0.0, 30.0, 5.0), 26.0),
    ],
    # dezembro: placar e mapa ao pé da roda; mercado de Natal e a fita cortada à entrada
    "m12": [
        P(0.0, (58.0, 40.0, 5.0), (69.0, 58.0, 5.4), 30.0),
        P(6.8, (60.0, 43.0, 5.0), (70.0, 58.0, 5.6), 32.0),
        P(6.8, (3.0, -66.0, 3.7), (0.6, -57.0, 3.6), 32.0, corte=True),
        P(13.0, (3.5, -67.0, 3.9), (0.4, -56.0, 3.8), 30.0),
    ],
    # fecho: fogo de artifício; a câmara sobe sobre o parque; o último foguete desenha o ano seguinte
    "fecho": [
        P(0.0, (-6.0, -44.0, 14.0), (40.0, 60.0, 40.0), 24.0),
        P(13.5, (24.0, -80.0, 40.0), (44.0, 120.0, 70.0), 26.0),
        P(22.0, (28.0, -90.0, 46.0), (44.0, 125.0, 80.0), 26.0),
    ],
}


def construir(ctx):
    planos = {c["id"]: PLANOS[c["id"]] for c in ctx.cena["cenas"]}
    cam = camara.construir(ctx, planos)
    cam.data.shift_x = 0.1
