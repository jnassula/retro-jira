# Planta do parque de diversões (metros; x para leste, y para norte; a câmara olha quase sempre para norte,
# com a vila na encosta ao fundo). O chão do parque está à cota Z0.
#
#   entrada (arco com o ano, bilheteira, geradores) a sul; roulotes logo a seguir; praça ao centro;
#   carrossel (lugar 3) a oeste da praça, carrinhos de choque ao lado; comboio de carga (lugar 1) a oeste;
#   casa dos robôs (lugar 2) a norte; torre panorâmica (lugar 4) a noroeste; palco (lugar 5) a leste;
#   roda gigante (lugar 6) a nordeste, com a entrada virada para sul.
#
# As lâmpadas das entregas têm lugares contados em cada diversão. As funções lampadas_*(n) devolvem sempre n
# lugares: primeiro os principais (como se desenhou o parque) e, com muitas entregas, outras fiadas na mesma
# estrutura (a face de trás da roda, o toldo do carrossel, outro corrimão no comboio...), sem duas no mesmo sítio.

import math

from mathutils import Vector

Z0 = 2.0

ARCO = Vector((0.0, -58.0, Z0))
BILHETEIRA = Vector((-13.0, -52.0, Z0))
GERADORES = Vector((-38.0, -52.0, Z0))
PRACA = Vector((0.0, -12.0, Z0))
ROULOTES_Y = -36.0
# roulotes (x, nome, quando aparece: (cena, s) ou None = na abertura ; até quando)
ROULOTES = [
    (-36.0, "comida", ("m01", 8.0), None),
    (-25.0, "farturas", None, None),
    (-14.0, "sardinhas", ("m06", 0.0), ("m07", 0.0)),
    (14.0, "gelados", ("m07", 1.0), ("m10", 0.0)),
    (24.0, "castanhas", ("m10", 0.0), ("m12", 0.0)),
    (34.0, "algodao", ("m02", 0.0), None),
]

CARROSSEL = Vector((-36.0, 8.0, Z0))
CARROSSEL_R = 8.5
CHOQUE = Vector((-6.0, 12.0, Z0))  # carrinhos de choque: 16 × 11 m

COMBOIO_C = Vector((-80.0, 38.0, Z0))  # oval do comboio de carga (montanha-russa pequena)
COMBOIO_A, COMBOIO_B = 25.0, 15.0
ESTACAO = Vector((-55.0, 36.0, Z0))
ESCORREGA_FIM = Vector((-44.0, 25.0, Z0))  # o escorrega de abril desce da estação até aqui
ETIQUETAS = Vector((-58.0, 47.0, Z0))

CASA = Vector((8.0, 46.0, Z0))  # casa dos robôs: 26 × 14 m, porta a sul
CASA_L, CASA_P, CASA_H = 26.0, 14.0, 9.0
OFICINA = Vector((27.0, 46.0, Z0))
SALA2 = Vector((-11.0, 46.0, Z0))
CARTAZ = Vector((-14.0, 30.0, Z0))  # cartaz do lugar 2 (abril)
CHAVENAS = Vector((32.0, 14.0, Z0))

TORRE = Vector((-42.0, 72.0, Z0))
TORRE_H = 46.0

PALCO = Vector((80.0, 26.0, Z0))
PALCO_ROT = math.radians(35)  # vira-se para sudoeste (para a praça)

RODA = Vector((44.0, 80.0, Z0))
RODA_EIXO = 27.0  # altura do eixo acima do chão
RODA_R = 23.0
RODA_RAIOS = 16
RODA_CABINES = 24
ENTRADA_RODA = Vector((44.0, 64.0, Z0))  # portão da roda (julho)
LEITOR = Vector((49.5, 62.5, Z0))
PREMIOS = Vector((20.0, 8.0, Z0))
PLACAR_VENDAS = Vector((64.0, 58.0, Z0))
ARVORE_NATAL = Vector((0.0, -12.0, Z0))

ESPACO = 0.6  # distância mínima entre lâmpadas vizinhas (m)


def _dourada(pts):
    """Baralha uma lista de forma determinística e espalhada (ordem dourada): acender pela ordem dada não
    enche um lado primeiro."""
    ordem = sorted(range(len(pts)), key=lambda i: (i * 0.6180339887) % 1.0)
    return [pts[i] for i in ordem]


def _encher(n, fiadas):
    """`fiadas`: lista de (capacidade, f) em que f(m) devolve m lugares bem espaçados nessa fiada. Enche as fiadas
    por ordem. Se ainda faltarem lugares (muito para lá do previsto), repete-os ligeiramente desviados."""
    out = []
    for cap, f in fiadas:
        if len(out) >= n:
            break
        out += f(min(cap, n - len(out)))
    k = 0
    base = list(out) or [Vector((0, 0, 0))]
    while len(out) < n:
        p = base[k % len(base)]
        volta = 1 + k // len(base)
        out.append(p + Vector((0.0, -0.12 * volta, 0.18 * volta)))
        k += 1
    return out[:n]


def _fixa(pts):
    """Uma fiada de lugares fixos, em ordem dourada."""
    pts = _dourada(pts)
    return (len(pts), lambda m: pts[:m])


# ---------------------------------------------------------------- comboio


def comboio_ponto(t):
    """Ponto da pista do comboio de carga para t em [0, 1) (volta fechada), com subidas e descidas."""
    a = 2 * math.pi * t
    x = COMBOIO_C.x + COMBOIO_A * math.cos(a)
    y = COMBOIO_C.y + COMBOIO_B * math.sin(a) + 3.0 * math.sin(2 * a)
    # na estação (t ≈ 0) a pista está baixa; sobe a meio da volta
    z = Z0 + 1.4 + 4.2 * (1 - math.cos(a)) / 2 + 1.6 * math.sin(3 * a) ** 2 * (1 - math.cos(a)) / 2
    return Vector((x, y, z))


def comboio_fora(t):
    """Direção horizontal para fora da oval, no ponto t da pista."""
    p = comboio_ponto(t)
    q = comboio_ponto(t + 0.002)
    d = q - p
    d.z = 0
    d.normalize()
    fora = Vector((d.y, -d.x, 0))
    c = Vector((p.x - COMBOIO_C.x, p.y - COMBOIO_C.y, 0))
    return fora if fora.dot(c) >= 0 else -fora


# corrimãos por fora da pista onde se acendem as lâmpadas do lugar 1: (afastamento, altura acima da pista)
CORRIMAOS = [(1.6, 1.5), (1.6, 0.95), (1.6, 0.4)]


def corrimao_ponto(t, fiada=0):
    p = comboio_ponto(t)
    fora, alt = CORRIMAOS[fiada]
    return p + comboio_fora(t) * fora + Vector((0, 0, alt))


def _comprimento_comboio(n=360):
    pts = [comboio_ponto(k / n) for k in range(n)]
    return sum((pts[(k + 1) % n] - pts[k]).length for k in range(n))


COMBOIO_LAMPADAS = int(_comprimento_comboio() / ESPACO)  # por corrimão


def corrimaos_comboio(n):
    """Quantos corrimãos são precisos para n lâmpadas."""
    return max(1, min(len(CORRIMAOS), math.ceil(n / COMBOIO_LAMPADAS)))


def lampadas_comboio(n):
    """No corrimão por fora da pista (com muitas entregas, também nos de baixo)."""

    def fiada(j):
        return lambda m: [corrimao_ponto((k + 0.5 + 0.5 * j) / m, j) for k in range(m)]

    return _encher(n, [(COMBOIO_LAMPADAS, fiada(j)) for j in range(len(CORRIMAOS))])


# ---------------------------------------------------------------- roda


def lampadas_roda(n):
    """Lugares (no referencial da roda: centro na origem, plano xz) das lâmpadas da roda, espalhados de forma
    que a roda se vá enchendo por igual: aro e raios da face da frente; depois a face de trás; depois a meio
    passo no aro e nos raios, e no aro interior."""
    R = RODA_R

    def face(y_aro, y_raio, meio=False):
        aro, raios = [], []
        for k in range(64):
            a = 2 * math.pi * (k + (0.5 if meio else 0.0)) / 64
            aro.append(Vector((R * math.cos(a), y_aro, R * math.sin(a))))
        for r in range(RODA_RAIOS):
            a = 2 * math.pi * (r + 0.5) / RODA_RAIOS
            for k in range(5 if meio else 6):
                d = R * ((0.285 if meio else 0.22) + 0.13 * k)
                raios.append(Vector((d * math.cos(a), y_raio, d * math.sin(a))))
        todos = []
        # intercala: uma do aro, uma e meia dos raios
        ia = ir = 0
        while len(todos) < len(aro) + len(raios):
            if ia < len(aro):
                todos.append(aro[ia])
                ia += 1
            for _ in range(2 if ir % 2 == 0 else 1):
                if ir < len(raios):
                    todos.append(raios[ir])
                    ir += 1
        return todos

    interior = []
    r2 = R * 0.82
    for y in (-0.9, 0.9):
        for j in range(RODA_RAIOS):
            a0, a1 = 2 * math.pi * j / RODA_RAIOS, 2 * math.pi * (j + 1) / RODA_RAIOS
            p0 = Vector((r2 * math.cos(a0), y, r2 * math.sin(a0)))
            p1 = Vector((r2 * math.cos(a1), y, r2 * math.sin(a1)))
            for u in (0.15, 0.38, 0.62, 0.85):  # o meio da corda calha num raio
                interior.append(p0.lerp(p1, u))
    return _encher(n, [_fixa(face(-0.9, -0.75)), _fixa(face(0.9, 0.75)), _fixa(face(-0.9, -0.75, True) + face(0.9, 0.75, True)), _fixa(interior)])


# ---------------------------------------------------------------- carrossel


def lampadas_carrossel(n):
    """No referencial do rotor do carrossel (centro na origem): à volta da borda do toldo; com muitas
    entregas, também em anéis pelo toldo acima e à volta da plataforma."""
    aneis = [((CARROSSEL_R + 0.25), 5.3)]
    for u in (0.2, 0.4, 0.6, 0.8):
        aneis.append(((CARROSSEL_R + 0.6) * (1 - u) + 0.12, 5.6 + 2.8 * u + 0.1))
    aneis.append((CARROSSEL_R + 0.2, 0.62))

    def anel(r, z, desvio):
        return lambda m: [Vector((r * math.cos(2 * math.pi * (k + desvio) / m), r * math.sin(2 * math.pi * (k + desvio) / m), z)) for k in range(m)]

    return _encher(n, [(int(2 * math.pi * r / ESPACO), anel(r, z, 0.5 * (i % 2))) for i, (r, z) in enumerate(aneis)])


# ---------------------------------------------------------------- geradores e torre (lugar 4)

GERADORES_FIO = 15.0  # comprimento de cada fio entre os dois postes
GERADORES_FIOS = 4  # no máximo, uns por baixo dos outros


def fios_geradores(n):
    return max(1, min(GERADORES_FIOS, math.ceil(n / int(GERADORES_FIO / ESPACO))))


def fio_geradores_z(j):
    return Z0 + 4.5 - 0.6 * j


def lampadas_geradores(n):
    """Fios de lâmpadas por cima dos geradores (as entregas do lugar 4 antes de haver torre)."""
    fios = fios_geradores(n)
    out = []
    por_fio = [n // fios + (1 if j < n % fios else 0) for j in range(fios)]
    for j, m in enumerate(por_fio):
        for k in range(m):
            u = (k + 0.5) / max(m, 1)
            x = GERADORES.x - GERADORES_FIO / 2 + GERADORES_FIO * u
            out.append(Vector((x, GERADORES.y - 3.6, fio_geradores_z(j) - 0.3 - 0.5 * math.sin(math.pi * u))))
    return out


def lampadas_torre(n):
    """Em espiral pelo fuste da torre acima (com mais voltas quando há mais lâmpadas)."""
    h = TORRE_H - 9.0
    volta = 2 * math.pi * 1.75
    voltas = max(3.2, math.sqrt(max(0.0, (n * ESPACO) ** 2 - h * h)) / volta)
    out = []
    for k in range(n):
        u = (k + 0.5) / n
        a = 2 * math.pi * voltas * u - math.pi / 2
        z = Z0 + 3.0 + u * h
        out.append(TORRE + Vector((1.75 * math.cos(a), 1.75 * math.sin(a), z - Z0)))
    return out


# ---------------------------------------------------------------- casa dos robôs (lugar 2)


def lampadas_casa(n):
    """Fios pelos beirais, pelo frontão e pela fachada da casa dos robôs; com muitas entregas, também pelos
    lados e pelo telhado."""
    x0, x1 = CASA.x - CASA_L / 2, CASA.x + CASA_L / 2
    y0, y1 = CASA.y - CASA_P / 2, CASA.y + CASA_P / 2
    pts = []
    for k in range(40):
        pts.append(Vector((x0 + (x1 - x0) * (k + 0.5) / 40, y0 - 0.35, Z0 + CASA_H + 0.1)))
    # frontão triangular por cima da porta
    for k in range(25):
        u = (k + 0.5) / 25
        x = CASA.x - 8 + 16 * u
        z = Z0 + CASA_H + 0.4 + 5.0 * (1 - abs(2 * u - 1))
        pts.append(Vector((x, y0 - 0.45, z)))
    # cantos verticais e arco da porta
    for k in range(12):
        z = Z0 + 0.8 + (CASA_H - 1.0) * (k + 0.5) / 12
        pts.append(Vector((x0 - 0.3, y0 - 0.3, z)))
        pts.append(Vector((x1 + 0.3, y0 - 0.3, z)))
    for k in range(24):
        a = math.pi * (k + 0.5) / 24
        pts.append(Vector((CASA.x + 3.6 * math.cos(a), y0 - 0.4, Z0 + 4.6 + 3.0 * math.sin(a))))
    mais = []
    # segunda fiada na fachada, beirais dos lados e frontão por dentro
    for k in range(40):
        x = x0 + (x1 - x0) * (k + 0.5) / 40
        if abs(x - CASA.x) > 4.0:
            mais.append(Vector((x, y0 - 0.3, Z0 + CASA_H - 0.9)))
    for k in range(20):
        y = y0 + (y1 - y0) * (k + 0.5) / 20
        mais.append(Vector((x0 - 0.35, y, Z0 + CASA_H + 0.1)))
        mais.append(Vector((x1 + 0.35, y, Z0 + CASA_H + 0.1)))
    for k in range(18):
        u = (k + 0.5) / 18
        mais.append(Vector((CASA.x - 6.5 + 13 * u, y0 - 0.45, Z0 + CASA_H + 1.0 + 3.6 * (1 - abs(2 * u - 1)))))
    telhado = []
    for i in range(24):
        for j in range(12):
            telhado.append(Vector((x0 + 1.0 + (CASA_L - 2.0) * (i + 0.5) / 24, y0 + 1.0 + (CASA_P - 2.0) * (j + 0.5) / 12, Z0 + CASA_H + 0.7)))
    return _encher(n, [_fixa(pts), _fixa(mais), _fixa(telhado)])


# ---------------------------------------------------------------- palco (lugar 5)


def lampadas_palco(n):
    """Na treliça do arco do palco (no referencial do palco: frente para -y); com muitas entregas, também na
    treliça de trás, nas de cima e um céu de estrelas no pano de fundo."""

    def arco(y):
        def f(m):
            out = []
            for k in range(m):
                u = (k + 0.5) / m
                if u < 0.25:
                    out.append(Vector((-8.6, y, 1.5 + 8.0 * u / 0.25)))
                elif u < 0.75:
                    out.append(Vector((-8.6 + 17.2 * (u - 0.25) / 0.5, y, 9.7)))
                else:
                    out.append(Vector((8.6, y, 9.5 - 8.0 * (u - 0.75) / 0.25)))
            return out

        return (int(33.2 / ESPACO), f)

    lados = []
    for sx in (-8.6, 8.6):
        for k in range(14):
            lados.append(Vector((sx, -4.6 + 8.8 * (k + 0.5) / 14, 10.15)))
    pano = []
    for i in range(19):
        for j in range(8):
            pano.append(Vector((-7.8 + 15.6 * i / 18, 4.42, 2.2 + 6.2 * j / 7)))
    return _encher(n, [arco(-4.6), arco(4.2), _fixa(lados), _fixa(pano)])
