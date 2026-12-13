# Rota da nave: um braço de espiral que sai da Terra (abertura) e vai até ao portal, nos confins (fecho).
# A velocidade de cada mês cresce com as entregas desse mês: a nave acelera quando a equipa acelera.
# Vista de muito longe, no fecho, a rota e as estrelas que ficaram pelo caminho desenham um braço de galáxia.
#
# Os tempos dentro das cenas (em segundos) são os da coreografia (`DESENHO`, em construir.py): `frame()` e
# `s_em()` esticam-nos na proporção da duração real de cada cena no roteiro.
#
# Eixos do Blender: z para cima. Na nave, +y é a frente, +x a direita e +z o tejadilho.

import math

from mathutils import Matrix, Vector

R0 = 1500.0  # raio da espiral no início (m)
K = 650.0 / math.pi  # o raio cresce 650 m por meia volta
CENTRO = Vector((-R0, 0.0, 0.0))  # centro da espiral: a nave começa na origem, a olhar para +y
TMAX = 2.6 * math.pi  # até onde vai a espiral (a galáxia do fecho foi desenhada para este tamanho)
COMPRIMENTO_MAX = 16000.0  # m: com muitas entregas, as velocidades encolhem para a rota caber na espiral


def velocidade_mes(n):
    """m/s num mês com n entregas."""
    return 16.0 + 0.85 * n


def suave(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


class Rota:
    def __init__(self, cena, desenho):
        self.fps = cena["fps"]
        self.n = cena["totalFrames"]
        cenas = {c["id"]: c for c in cena["cenas"]}
        self.cenas = cenas
        # quanto cada cena estica em relação à coreografia (1 = a duração para que foi desenhada)
        self.escala = {c["id"]: (c["fim"] - c["inicio"]) / self.fps / desenho.get(c["id"], (c["fim"] - c["inicio"]) / self.fps) for c in cena["cenas"]}
        meses = [c for c in cena["cenas"] if c["mes"] is not None]
        v_mes = [velocidade_mes(n) for n in cena["porMes"]]
        ab = cenas["abertura"]
        fe = cenas["fecho"]
        arranque = self.frame("abertura", 9.0)
        acelera = 2.5 * self.escala["fecho"]  # s reais
        abranda = 7.0 * self.escala["fecho"]
        # velocidade por frame: cada mês tem a sua, com 2 s de transição entre meses
        v = [0.0] * self.n
        for f in range(self.n):
            if f < ab["fim"]:
                v[f] = v_mes[0] * suave((f - arranque) / max(1, ab["fim"] - arranque)) ** 1.6
            elif f < fe["inicio"]:
                i = next(k for k, c in enumerate(meses) if f < c["fim"])
                base = v_mes[i]
                ini = meses[i]["inicio"]
                if i > 0 and f < ini + 2 * self.fps:
                    base = v_mes[i - 1] + (base - v_mes[i - 1]) * suave((f - ini) / (2 * self.fps))
                v[f] = base
            else:
                # fecho: acelera para atravessar o portal e depois abranda até parar nos confins
                t = (f - fe["inicio"]) / self.fps
                vd = v_mes[-1]
                v[f] = vd + (95 - vd) * suave(t / acelera) if t < acelera else 95 * (1 - suave((t - acelera) / abranda)) + 2
        # muitas entregas: a mesma forma de velocidade, mais devagar, para a rota não sair da espiral
        total = sum(v) / self.fps
        if total > COMPRIMENTO_MAX:
            v = [x * COMPRIMENTO_MAX / total for x in v]
        self.v = v
        self.s = [0.0] * self.n
        for f in range(1, self.n):
            self.s[f] = self.s[f - 1] + v[f] / self.fps
        self.comprimento = self.s[-1]
        self._tabela()
        self._quadros = [self._calc(f) for f in range(self.n)]

    # ---------- espiral parametrizada pelo comprimento ----------

    def _tabela(self):
        passos = 40000
        self.th = [0.0]
        self.sl = [0.0]
        s = 0.0
        prev = self._plano(0.0)
        for i in range(1, passos + 1):
            th = TMAX * i / passos
            p = self._plano(th)
            s += (p - prev).length
            prev = p
            self.th.append(th)
            self.sl.append(s)
            if s > self.comprimento + 2000:
                break

    @staticmethod
    def _plano(th):
        r = R0 + K * th
        return CENTRO + Vector((r * math.cos(th), r * math.sin(th), 0.0))

    def theta(self, s):
        lo, hi = 0, len(self.sl) - 1
        while hi - lo > 1:
            mid = (lo + hi) // 2
            if self.sl[mid] < s:
                lo = mid
            else:
                hi = mid
        a, b = self.sl[lo], self.sl[hi]
        t = 0.0 if b == a else (s - a) / (b - a)
        return self.th[lo] + (self.th[hi] - self.th[lo]) * t

    @staticmethod
    def altura(s):
        """Ondulação vertical suave, nula à partida (a nave sai da órbita a direito)."""
        z = 18.0 * math.sin(s / 900.0) + 7.0 * math.sin(s / 310.0 + 1.0)
        return z * suave(s / 400.0)

    def ponto(self, s):
        p = self._plano(self.theta(s))
        p.z = self.altura(s)
        return p

    def _calc(self, f):
        s = self.s[f]
        p = self.ponto(s)
        a = self.ponto(s + 4.0)
        frente = (a - p).normalized()
        cima = Vector((0, 0, 1))
        direita = frente.cross(cima).normalized()
        cima = direita.cross(frente).normalized()
        # inclinação lateral muito leve, para a nave parecer viva
        t = f / self.fps
        rolar = 0.035 * math.sin(t * 0.37) + 0.015 * math.sin(t * 1.1)
        m = Matrix((direita, frente, cima)).transposed()
        m = m @ Matrix.Rotation(rolar, 3, "Y")
        return p, m

    # ---------- API ----------

    def quadro(self, f):
        """(posição, matriz 3x3 local→mundo) da nave no frame f."""
        f = int(min(max(f, 0), self.n - 1))
        return self._quadros[f]

    def mundo(self, f, local):
        p, m = self.quadro(f)
        return p + m @ Vector(local)

    def no_caminho(self, s, lateral=0.0, cima=0.0, frente=0.0):
        """Ponto perto da rota, à distância s do início, desviado em metros (direita, cima, frente)."""
        p = self.ponto(s)
        a = self.ponto(s + 4.0)
        fr = (a - p).normalized()
        di = fr.cross(Vector((0, 0, 1))).normalized()
        ci = di.cross(fr).normalized()
        return p + di * lateral + ci * cima + fr * frente

    def frame(self, cena_id, segundos=0.0):
        """Frame do instante `segundos` da coreografia da cena (esticado para a duração real)."""
        c = self.cenas[cena_id]
        return c["inicio"] + int(round(segundos * self.escala[cena_id] * self.fps))

    def segundos(self, cena_id, f):
        """O inverso de frame(): em que segundo da coreografia da cena está o frame f."""
        c = self.cenas[cena_id]
        return (f - c["inicio"]) / self.fps / self.escala[cena_id]

    def s_em(self, cena_id, segundos=0.0):
        return self.s[min(self.n - 1, max(0, self.frame(cena_id, segundos)))]
