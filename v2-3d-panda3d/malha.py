"""Constrói modelos 3D por código: caixas, cilindros e esferas coloridas.

Tudo que entra na mesma Malha vira um único objeto para a placa de vídeo,
o que deixa o jogo leve mesmo com milhares de peças.
"""
import math
import struct
from array import array

from panda3d.core import (Geom, GeomNode, GeomTriangles, GeomVertexData,
                          GeomVertexFormat, NodePath)

LUZ = (0.36, -0.48, 0.80)   # direção do sol


def sombrear(cor, nx, ny, nz):
    """Escurece a cor conforme a face está virada para longe do sol."""
    luz = 0.76 + 0.26 * max(0.0, nx * LUZ[0] + ny * LUZ[1] + nz * LUZ[2])
    alfa = cor[3] if len(cor) > 3 else 255
    return (*(min(255, int(c * luz)) for c in cor[:3]), alfa)


class Malha:
    def __init__(self):
        self.vertices = bytearray()
        self.indices = array("I")
        self.total = 0

    def _vertice(self, p, cor):
        self.vertices += struct.pack("3f4B", p[0], p[1], p[2], *cor)
        self.total += 1
        return self.total - 1

    def quad(self, a, b, c, d, cor, brilho=False):
        """Quatro cantos em sentido anti-horário, vistos de frente."""
        if brilho:
            tom = (*cor[:3], cor[3] if len(cor) > 3 else 255)
        else:
            ux, uy, uz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
            vx, vy, vz = d[0] - a[0], d[1] - a[1], d[2] - a[2]
            nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
            n = math.sqrt(nx * nx + ny * ny + nz * nz) or 1
            tom = sombrear(cor, nx / n, ny / n, nz / n)
        i = self._vertice(a, tom)
        for p in (b, c, d):
            self._vertice(p, tom)
        self.indices.extend((i, i + 1, i + 2, i, i + 2, i + 3))

    def caixa(self, x0, y0, z0, x1, y1, z1, cor, brilho=False):
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
        e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
        for q in ((e, f, g, h), (d, c, b, a), (a, b, f, e),
                  (b, c, g, f), (c, d, h, g), (d, a, e, h)):
            self.quad(*q, cor, brilho)

    def piso(self, x0, y0, x1, y1, z, cor):
        x0, x1 = min(x0, x1), max(x0, x1)
        self.quad((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), cor)

    def cilindro(self, cx, cy, z0, z1, r0, r1, cor, lados=12, topo=True):
        """r0 é o raio embaixo e r1 em cima; r1 = 0 faz um cone."""
        pontos = [(math.cos(2 * math.pi * i / lados), math.sin(2 * math.pi * i / lados))
                  for i in range(lados + 1)]
        for (c0, s0), (c1, s1) in zip(pontos, pontos[1:]):
            self.quad((cx + c0 * r0, cy + s0 * r0, z0), (cx + c1 * r0, cy + s1 * r0, z0),
                      (cx + c1 * r1, cy + s1 * r1, z1), (cx + c0 * r1, cy + s0 * r1, z1), cor)
            if topo and r1 > 0:
                self.quad((cx, cy, z1), (cx + c0 * r1, cy + s0 * r1, z1),
                          (cx + c1 * r1, cy + s1 * r1, z1), (cx, cy, z1), cor)

    def anel(self, cx, cy, r0, r1, z, cor, lados=48):
        """Faixa circular deitada no chão (r0 = 0 faz um disco)."""
        for i in range(lados):
            a, b = 2 * math.pi * i / lados, 2 * math.pi * (i + 1) / lados
            ca, sa, cb, sb = math.cos(a), math.sin(a), math.cos(b), math.sin(b)
            self.quad((cx + ca * r0, cy + sa * r0, z), (cx + ca * r1, cy + sa * r1, z),
                      (cx + cb * r1, cy + sb * r1, z), (cx + cb * r0, cy + sb * r0, z),
                      cor, brilho=True)

    def esfera(self, cx, cy, cz, rx, ry, rz, cor, lados=10):
        meia = lados // 2 + 1
        linhas = []
        for i in range(meia + 1):
            lat = -math.pi / 2 + math.pi * i / meia
            linha = []
            for j in range(lados + 1):
                lon = 2 * math.pi * j / lados
                n = (math.cos(lat) * math.cos(lon), math.cos(lat) * math.sin(lon), math.sin(lat))
                linha.append(self._vertice((cx + n[0] * rx, cy + n[1] * ry, cz + n[2] * rz),
                                           sombrear(cor, *n)))
            linhas.append(linha)
        for baixo, cima in zip(linhas, linhas[1:]):
            for j in range(lados):
                self.indices.extend((baixo[j], baixo[j + 1], cima[j + 1],
                                     baixo[j], cima[j + 1], cima[j]))

    def criar_no(self, pai, nome="malha"):
        no = GeomNode(nome)
        if self.total:
            dados = GeomVertexData(nome, GeomVertexFormat.getV3c4(), Geom.UHStatic)
            dados.uncleanSetNumRows(self.total)
            memoryview(dados.modifyArray(0)).cast("B")[:] = self.vertices
            triangulos = GeomTriangles(Geom.UHStatic)
            triangulos.setIndexType(Geom.NTUint32)
            lista = triangulos.modifyVertices()
            lista.uncleanSetNumRows(len(self.indices))
            memoryview(lista).cast("B")[:] = self.indices.tobytes()
            geom = Geom(dados)
            geom.addPrimitive(triangulos)
            no.addGeom(geom)
        caminho = NodePath(no)
        caminho.reparentTo(pai)
        return caminho
