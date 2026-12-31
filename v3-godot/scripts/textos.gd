class_name Textos
extends RefCounted
## Todas as frases, missões e zoeiras. Pode acrescentar as suas à vontade!

const BRONCAS := [
	"Você está demitido. E o seu grampeador também.",
	"Eu pago você pra sonhar? Então sonha com o boleto!",
	"Isso é baba no relatório trimestral?!",
	"Você roncou no ritmo do hino da empresa. Respeito, mas RUA!",
	"A planta do corredor produz mais do que você!",
	"Home office não é isso. Você nem está em casa!",
	"Seu crachá diz 'analista', não 'travesseiro'!",
	"Meditação corporativa? Com ronco?!",
	"O cliente ouviu você roncar. Ele estava em outro país!",
	"Acorda! Até a impressora está trabalhando, e ela me odeia!",
	"Vou descontar do salário. E do seu sonho também!",
	"Você digitou 'zzzzzz' em 4 mil células da planilha!",
	"Parabéns! Funcionário do mês... que vem. Em outra empresa.",
	"Reunião na minha sala. Traga suas coisas. Todas elas.",
	"Se dormir desse dinheiro, você era o dono daqui!",
]
const FLAGRAS := [
	"ENTÃO ERA VOCÊ que me chamava de 'batatinha executiva'?!",
	"Esse computador não é seu! Essa piada também não tem graça!",
	"Eu JÁ IA demitir o dono desse computador. Agora são dois.",
]
const DESMAIOS := [
	"Você desmaiou no teclado e mandou 'jjjjjjjj' pra diretoria.",
	"Trabalhou tanto que apagou. O RH chamou de 'engajamento'.",
	"Você caiu de sono e aprovou 312 pedidos de férias.",
]

## efeito = vantagem permanente ao entregar tudo (veja Missoes.EFEITOS).
const MISSOES := [
	{"quem": "Dona Cida", "folha": "npc0", "torre": 1, "andar": 0, "lugar": [18.8, 3.4], "titulo": "Operação Descafeinado",
		"pedido": "Meu filho, o chefe toma 14 cafés por dia, por isso corre daquele jeito! Acha os 3 pacotes de café forte que ele escondeu pelo prédio, que eu troco tudo por descafeinado. Ele nem vai perceber!",
		"espera": "Ainda falta café, meu filho. Ele esconde nos lugares mais esquisitos.",
		"fim": "Prontinho! Agora esse homem vai correr igual a uma tartaruga com sono.", "efeito": "cafe",
		"itens": [["Café forte", 0, 1, 1], ["Café forte", 0, -1, 3], ["Café forte", 0, -1, 6]]},
	{"quem": "Seu Jorge", "folha": "npc1", "torre": -1, "andar": 0, "lugar": [18.8, -3.4], "titulo": "Crachás perdidos",
		"pedido": "Ô, campeão! Perdi 3 crachás de visitante na ronda. Se o chefe souber, eu danço. Acha pra mim? Em troca, eu aviso no rádio quando ele estiver subindo.",
		"espera": "Nada dos crachás ainda? Eu juro que estava acordado quando perdi.",
		"fim": "Salvou meu emprego! Fica com o rádio: aviso você ANTES de o chefe chegar.", "efeito": "radio",
		"itens": [["Crachá perdido", 1, -1, 2], ["Crachá perdido", 1, 1, 2], ["Crachá perdido", 1, 1, 5]]},
	{"quem": "Bia do TI", "folha": "npc2", "torre": -1, "andar": 4, "lugar": [18.8, 3.4], "titulo": "Pen drives do além",
		"pedido": "Oi. Alguém espalhou meus 3 pen drives com o programa de digitação automática. Não pergunta pra que serve. Traz pra mim e eu instalo no seu dedo.",
		"espera": "Sem pen drive, sem milagre. Já tentou desligar e ligar as pernas?",
		"fim": "Instalado. Agora você digita as zoeiras na metade do tempo. Eu não vi nada.", "efeito": "hacker",
		"itens": [["Pen drive", 2, -1, 1], ["Pen drive", 2, 1, 3], ["Pen drive", 2, 1, 6]]},
	{"quem": "Marcos do RH", "folha": "npc3", "torre": -1, "andar": 5, "lugar": [18.8, -3.4], "titulo": "Kit Bem-Estar",
		"pedido": "Colaborador! O RH comprou UM kit bem-estar para 400 pessoas e perdeu. É um travesseiro, uma máscara e tampões. Encontre e ele é seu. Isso conta como aumento, tá?",
		"espera": "Lembre-se: aqui somos uma família. Uma família sem travesseiro.",
		"fim": "Parabéns! Com esse kit você descansa 50% mais rápido. Não teremos décimo terceiro.", "efeito": "soneca",
		"itens": [["Travesseiro", 3, 1, 4], ["Máscara de dormir", 4, 1, 2], ["Tampões de ouvido", 5, -1, 2]]},
	{"quem": "Dona Rita", "folha": "npc4", "torre": 1, "andar": 3, "lugar": [18.8, 3.4], "titulo": "Livros atrasados",
		"pedido": "Shhh! Três livros estão atrasados desde 1987. Traga todos e eu lhe ensino a arte milenar de dormir de olhos abertos.",
		"espera": "Shhh! Livros primeiro, soneca depois.",
		"fim": "Muito bem. Agora o chefe vai demorar o dobro para notar que você está dormindo.", "efeito": "silencio",
		"itens": [["Livro atrasado", 6, -1, 0], ["Livro atrasado", 6, -1, 4], ["Livro atrasado", 6, 1, 1]]},
	{"quem": "Téo do Cinema", "folha": "npc5", "torre": 1, "andar": 6, "lugar": [18.8, -3.4], "titulo": "O filme não pode parar",
		"pedido": "Cara, a sessão é daqui a pouco e sumiram o rolo do filme, a pipoca e o óculos 3D! Sem isso não tem cinema, e sem cinema ninguém dorme na última fila!",
		"espera": "Tô enrolando a plateia com sombra de mão. Corre!",
		"fim": "Você é lenda! Seus sonhos agora são em 3D: 50% mais pontos por soneca.", "efeito": "cinema",
		"itens": [["Rolo do filme", 7, -1, 5], ["Pipoca", 8, 1, 0], ["Óculos 3D", 9, -1, 3]]},
]

## Os computadores isolados. Cada mensagem vem com a resposta do chefe.
const ZOEIRAS := {
	"carlos": {"dono": "Carlos da Contabilidade", "defesa": "Mas chefe, eu tava no banheiro!", "mensagens": [
		["Chefe, somei tudo e descobri: o senhor custa mais que o prédio.", "CARLOS. NA MINHA SALA. AGORA."],
		["Chefe, o senhor é igual planilha: só funciona se alguém apertar F5.", "Eu vou apertar é o F-ORA, CARLOS!"],
		["Lancei sua gravata como despesa médica. Aquilo dói na vista.", "Essa gravata foi presente da minha MÃE!"]]},
	"sandra": {"dono": "Sandra do Call Center", "defesa": "Eu nem sei meu login, chefe!", "mensagens": [
		["Sua bronca é muito importante para nós. Aguarde na linha.", "Quem está na linha é VOCÊ, Sandra! Na linha de TIRO!"],
		["Para falar com o chefe, tecle 1. Para fugir dele, tecle 2. Teclei 2.", "Eu vou TECLAR na sua ficha, Sandra!"],
		["O cliente pediu para falar com alguém competente. Passo pra quem?", "PASSA PRA MIM! ...Ei. EI!!!"]]},
	"wesley": {"dono": "Wesley do TI", "defesa": "Isso é vírus, chefe! Juro!", "mensagens": [
		["Sua senha é 'chefinho123'. Troquei para 'batatinha_executiva'.", "WESLEY! COMO EU ENTRO NO MEU E-MAIL?!"],
		["Chefe, já tentou se desligar e ligar de novo? Só a primeira parte.", "Eu vou desligar é VOCÊ da empresa!"],
		["Achei o defeito da rede: fica entre a sua cadeira e o teclado.", "Mandei trocar a cadeira. PERA AÍ. WESLEY!"]]},
	"chefe": {"dono": "o próprio Chefe", "defesa": "...eu mandei isso pra mim mesmo?!", "mensagens": [
		["Nota para mim mesmo: dar aumento para todo mundo. Assinado: eu.", "Eu escrevi isso?! QUANDO?! EU TÔ FICANDO LOUCO?"],
		["Querido diário: hoje gritei com uma impressora. Ela venceu.", "QUEM LEU MEU DIÁRIO?!"],
		["Lembrete: comprar shampoo. Motivo: esperança.", "ISSO FOI LONGE DEMAIS! É GENÉTICO!"]]},
	"neide": {"dono": "Neide do Restaurante", "defesa": "Chefe, eu tava mexendo o feijão!", "mensagens": [
		["Chefe, seu crachá não passa mais no bandejão. É pelo bem do bandejão.", "SÓ REPETI TRÊS VEZES, NEIDE!"],
		["Hoje tem sopa de letrinhas. A sua veio escrito 'CALMA'.", "EU ESTOU CALMO!!! CALMÍSSIMO!!!"],
		["Aquele strogonoff da sua gaveta criou perna. Já contratamos.", "DEVOLVE MEU STROGONOFF!"]]},
	"osvaldo": {"dono": "Seu Osvaldo do Arquivo", "defesa": "Eu não uso isso aí desde 1994!", "mensagens": [
		["Achei sua foto de 1985. O bigode já era o chefe, o senhor era o estagiário.", "RASGA ESSA FOTO, OSVALDO!"],
		["Arquivei suas ideias na pasta 'Comédia', letra C de Chefe.", "Minhas ideias são VISIONÁRIAS!"],
		["O senhor é uma peça rara. O museu ligou, quer de volta.", "MUSEU?! EU TENHO 52 ANOS!"]]},
	"kaique": {"dono": "Kaique do Coworking", "defesa": "Pivotei pro banheiro, chefe, nem vi!", "mensagens": [
		["Boss, bora de brainstorm? O senhor entra com o storm.", "Eu vou entrar com a JUSTA CAUSA!"],
		["Fiz um app que avisa quando o senhor vem. Já tem 400 downloads.", "APAGA ISSO! ...Quantas estrelas?"],
		["Seu mindset é tão old school que veio com disquete.", "DISQUETE É CONFIÁVEL, KAIQUE!"]]},
}

static func sortear(lista: Array) -> String:
	return lista[randi() % lista.size()]
