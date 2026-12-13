# Planos de câmara de cada cena (ver comum/camara.py): t (s de desenho), cam, alvo, lente (mm), corte.
# O assunto fica à esquerda do centro (shift_x): do lado direito do ecrã está o painel dos destaques.

from comum import camara


def P(t, cam, alvo, lente, **kw):
    return dict(t=t, cam=cam, alvo=alvo, lente=lente, **kw)


PLANOS = {
    # madrugada de nevoeiro: o farol; o nevoeiro levanta (9 s) e o primeiro navio entra no porto vazio
    "abertura": [
        P(0.0, (-140.0, -172.0, 11.0), (-187.0, -112.0, 15.0), 38.0),
        P(8.6, (-152.0, -168.0, 15.0), (-187.0, -112.0, 19.0), 40.0),
        P(8.6, (130.0, -330.0, 85.0), (-20.0, 10.0, 4.0), 30.0, corte=True),
        P(18.0, (60.0, -250.0, 60.0), (-35.0, 12.0, 4.0), 30.0),
    ],
    # janeiro: doca automática e grua principal por cima do navio; depois o armazém do lugar 1 (o letreiro acende-se)
    "m01": [
        P(0.0, (24.0, -62.0, 46.0), (-22.0, 24.0, 4.0), 34.0),
        P(7.9, (2.0, -56.0, 42.0), (-26.0, 24.0, 4.0), 34.0),
        P(7.9, (-58.0, -12.0, 21.0), (-82.0, 40.0, 7.0), 34.0, corte=True),
        P(15.5, (-68.0, -8.0, 19.0), (-84.0, 40.0, 7.0), 36.0),
    ],
    # fevereiro: os robôs da doca automática (um passa a seis); depois os camiões entre o armazém e o pátio da
    # grua principal, vistos de terra
    "m02": [
        P(0.0, (58.0, -3.0, 13.0), (12.0, 12.0, 2.0), 34.0),
        P(8.0, (52.0, -1.0, 15.0), (6.0, 13.0, 2.0), 34.0),
        P(8.0, (-6.0, 62.0, 24.0), (-42.0, 20.0, 3.0), 34.0, corte=True),
        P(15.5, (-12.0, 58.0, 22.0), (-46.0, 18.0, 3.0), 34.0),
    ],
    # março: a torre de controlo sobe e acendem-se os ecrãs; depois os pátios do meio do porto (lugares 1, 3 e 2)
    "m03": [
        P(0.0, (-96.0, -24.0, 14.0), (-122.0, 30.0, 12.0), 30.0),
        P(8.4, (-101.0, -14.0, 22.0), (-122.0, 30.0, 27.0), 32.0),
        P(8.4, (-24.0, -96.0, 58.0), (-46.0, 24.0, 4.0), 32.0, corte=True),
        P(15.0, (-40.0, -92.0, 56.0), (-48.0, 24.0, 4.0), 32.0),
    ],
    # abril: o navio A parte com o rebocador; o tapete rolante junto à marina liga-se e as caixas seguem para a
    # carrinha (visto da marina); depois o pátio do lugar 4, com a torre de controlo
    "m04": [
        P(0.0, (40.0, -118.0, 34.0), (-28.0, -18.0, 8.0), 34.0),
        P(8.5, (18.0, -138.0, 30.0), (-60.0, -40.0, 6.0), 34.0),
        P(8.5, (-120.0, -12.0, 10.0), (-141.0, 9.0, 1.5), 32.0, corte=True),
        P(14.5, (-122.0, -10.5, 10.5), (-140.5, 9.5, 1.5), 32.0),
        P(14.5, (-98.0, -30.0, 30.0), (-128.0, 42.0, 12.0), 30.0, corte=True),
        P(19.0, (-106.0, -27.0, 33.0), (-130.0, 42.0, 13.0), 30.0),
    ],
    # maio: a oficina abre e saem os robôs novos; o porto a crescer (chega o navio B); a doca automática
    # com o dobro dos robôs
    "m05": [
        P(0.0, (9.0, 31.0, 8.0), (-5.0, 50.0, 4.0), 30.0),
        P(8.8, (5.0, 29.0, 9.0), (-3.0, 46.0, 3.0), 30.0),
        P(8.8, (-50.0, -150.0, 70.0), (-40.0, 20.0, 5.0), 28.0, corte=True),
        P(14.0, (-62.0, -140.0, 66.0), (-44.0, 20.0, 5.0), 28.0),
        P(14.0, (42.0, -6.0, 11.0), (8.0, 14.0, 2.0), 30.0, corte=True),
        P(18.0, (36.0, -8.0, 12.0), (2.0, 14.0, 2.0), 30.0),
    ],
    # junho: abre a obra do lugar 6 (bate-estacas, gruas a subir); os primeiros contentores; e as bandeirinhas dos
    # Santos Populares sobre o cais, vistas da marina, ao fim da tarde
    "m06": [
        P(0.0, (104.0, -62.0, 17.0), (98.0, 26.0, 13.0), 28.0),
        P(8.0, (98.0, -52.0, 22.0), (98.0, 24.0, 14.0), 28.0),
        P(8.0, (122.0, -12.0, 26.0), (96.0, 22.0, 6.0), 32.0, corte=True),
        P(14.4, (126.0, -8.0, 28.0), (96.0, 22.0, 6.0), 32.0),
        P(14.4, (-132.0, -22.0, 6.5), (-112.0, 6.0, 8.0), 30.0, corte=True),
        P(21.0, (-128.0, -24.0, 7.0), (-106.0, 6.0, 8.5), 30.0),
    ],
    # julho: a regata sai da marina e passa à frente do navio atracado; as gruas-torre a levantar o terminal;
    # depois o porto inteiro a acelerar
    "m07": [
        P(0.0, (-22.0, -96.0, 9.0), (-84.0, -42.0, 3.0), 30.0),
        P(7.0, (-12.0, -93.0, 10.0), (-46.0, -44.0, 4.0), 30.0),
        P(7.0, (52.0, 52.0, 22.0), (98.0, 20.0, 8.0), 30.0, corte=True),
        P(13.0, (56.0, 48.0, 24.0), (100.0, 20.0, 9.0), 30.0),
        P(13.0, (150.0, -120.0, 60.0), (60.0, 20.0, 5.0), 30.0, corte=True),
        P(19.0, (-40.0, -150.0, 70.0), (-30.0, 22.0, 5.0), 30.0),
    ],
    # agosto: o terminal ganha forma; o pórtico de leitura dos camiões (verde, e vermelho às vezes)
    "m08": [
        P(0.0, (80.0, -26.0, 30.0), (98.0, 22.0, 10.0), 30.0),
        P(8.0, (70.0, -21.0, 33.0), (98.0, 22.0, 11.0), 30.0),
        P(8.0, (66.0, 86.0, 10.0), (63.0, 62.0, 4.5), 32.0, corte=True),
        P(15.0, (66.5, 88.0, 10.5), (63.0, 63.0, 4.5), 32.0),
    ],
    # setembro: o painel de partidas (as linhas ficam na cor do grupo); o comboio passa e o terminal enche-se
    "m09": [
        P(0.0, (67.0, -7.0, 8.4), (73.5, 12.0, 9.7), 34.0),
        P(7.0, (68.5, -4.0, 8.9), (73.5, 12.0, 9.9), 36.0),
        P(7.0, (150.0, -60.0, 45.0), (60.0, 40.0, 8.0), 30.0, corte=True),
        P(16.0, (130.0, -80.0, 50.0), (55.0, 40.0, 8.0), 30.0),
    ],
    # outubro: a barcaça traz a grua nova, que sobe para o cais; a velha sai; depois o armazém a crescer para
    # trás, visto da estrada de cima
    "m10": [
        P(0.0, (14.0, -150.0, 46.0), (4.0, 4.0, 22.0), 26.0),
        P(9.0, (2.0, -140.0, 50.0), (-6.0, 6.0, 22.0), 26.0),
        P(9.0, (-48.0, 106.0, 17.0), (-78.0, 78.0, 3.5), 30.0, corte=True),
        P(16.0, (-52.0, 104.0, 16.0), (-82.0, 78.0, 3.5), 32.0),
    ],
    # novembro: turno da noite, à chuva: o terminal a crescer depressa; o navio D e o comboio; o porto inteiro
    "m11": [
        P(0.0, (118.0, -30.0, 22.0), (96.0, 22.0, 14.0), 30.0),
        P(9.0, (110.0, -25.0, 26.0), (96.0, 22.0, 15.0), 30.0),
        P(9.0, (32.0, -72.0, 30.0), (-10.0, 20.0, 6.0), 30.0, corte=True),
        P(15.6, (24.0, -70.0, 32.0), (-14.0, 20.0, 6.0), 30.0),
        P(15.6, (0.0, -262.0, 92.0), (-10.0, 30.0, 5.0), 26.0, corte=True),
        P(21.0, (-10.0, -240.0, 86.0), (-10.0, 30.0, 5.0), 26.0),
    ],
    # dezembro: o ecrã grande ao lado do terminal e as carrinhas a sair; a festa à porta do terminal
    "m12": [
        P(0.0, (142.0, 8.0, 10.0), (115.5, 21.7, 9.0), 32.0),
        P(7.3, (138.0, 4.0, 11.0), (112.0, 20.0, 9.0), 32.0),
        P(7.3, (97.4, 1.2, 3.0), (96.0, 10.0, 3.0), 30.0, corte=True),
        P(13.0, (97.6, 0.6, 3.2), (95.8, 10.0, 3.2), 30.0),
    ],
    # fecho: a câmara sobe sobre o porto iluminado; entra o navio do ano seguinte
    "fecho": [
        P(0.0, (-18.0, -62.0, 14.0), (-10.0, 30.0, 10.0), 30.0),
        P(22.0, (70.0, -330.0, 150.0), (20.0, 0.0, 0.0), 28.0, zoom=True),
    ],
}


def construir(ctx):
    planos = {c["id"]: PLANOS[c["id"]] for c in ctx.cena["cenas"]}
    cam = camara.construir(ctx, planos)
    cam.data.shift_x = 0.1  # o assunto fica um pouco à esquerda: à direita está o painel dos destaques
