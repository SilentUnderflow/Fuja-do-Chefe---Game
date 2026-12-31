class_name Cor
extends RefCounted
## Cores e texturas. O número da textura viaja escondido no "alfa" da cor.

enum {LISO, PISO, CARPETE, MADEIRA, CONCRETO, METAL, TECIDO, PAREDE, GRAMA, PEDRA, ASFALTO, FOLHA, TETO, AZULEJO, JANELA, TELA}

static func c(r: float, g: float, b: float, textura := LISO) -> Color:
	return Color(r / 255.0, g / 255.0, b / 255.0, textura)

static var MADEIRA_CLARA := c(176, 120, 74, MADEIRA)
static var MADEIRA_ESCURA := c(118, 78, 52, MADEIRA)
static var ACO := c(150, 158, 168, METAL)
static var GRAFITE := c(56, 60, 70)
static var BRANCO := c(236, 232, 222)
static var VERDE := c(72, 146, 82, FOLHA)
static var ROCHA := c(178, 172, 160, PEDRA)
static var ROUPAS: Array[Color] = [c(84, 142, 200), c(196, 92, 88), c(108, 160, 104), c(214, 164, 72), c(140, 104, 176)]

static func com(cor: Color, textura: int) -> Color:
	return Color(cor.r, cor.g, cor.b, textura)
