import math

def calculate_health(hp, max_hp, outoften=True):
    if outoften:
        health = math.floor((hp / max_hp) * 10)
        damage = abs(health - 10)
        return "█"*health + "░"*damage
    else:
        damage = abs(hp - max_hp)
        return "█"*hp + "░"*damage