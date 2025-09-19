import random

def create_draw_random(players):
    players = list(players)
    random.shuffle(players)
    return [(players[i], players[i+1], None) for i in range(0, len(players), 2)]
