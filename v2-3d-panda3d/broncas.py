"""Frases do fim de jogo. Pode acrescentar as suas à vontade!"""
import random

BRONCAS = [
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

DESMAIOS = [
    "Você desmaiou no teclado e mandou 'jjjjjjjj' pra diretoria.",
    "Trabalhou tanto que apagou. O RH chamou de 'engajamento'.",
    "Você caiu de sono e aprovou 312 pedidos de férias.",
]


def sortear_bronca():
    return random.choice(BRONCAS)


def sortear_desmaio():
    return random.choice(DESMAIOS)
