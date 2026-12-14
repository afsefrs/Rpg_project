from builtins import *
from rich import print
from rich.prompt import Prompt
from random import *
import questionary as q
import yaml
import winsound
import math
import helpful_functions as hf
import pygame
import pyfiglet
from art import *
import os
import sys

left = text2art("TERM", font="standard").splitlines()
right = text2art("NUS", font="standard").splitlines()

amount_of_choices = 1

sword = [
    "  ()  ",
    "  ||  ",
    " [==] ",
    "  ||  ",
    "  ||  ",
    "  \\/ "
]

for l_line, s_line, r_line in zip(left, sword, right):
    print(f"{l_line}{s_line}{r_line}")

pygame.mixer.init()

def level_check():
    global hero, chosen_class
    old_level = hero["level"]
    hero["level"] = math.floor(hero["exp"] / 50) + 1

    hero["attack_base"] = chosen_class["attack"] * math.ceil(hero["level"] / 2)
    hero["attack"] = chosen_class["attack"] * math.ceil(hero["level"] / 2) 
    hero["max_hp"] = chosen_class["max_hp"] * math.ceil(hero["level"] / 3)
    if hero["level"] > old_level:
        hero["hp"] = chosen_class["max_hp"] * math.ceil(hero["level"] / 3) 
    hero["magic"] = chosen_class["magic"] * math.ceil(hero["level"] / 2)

    with open(filename, "w") as f:
        yaml.safe_dump(hero, f)

    print(f"You are now [purple]LV: {hero["level"]}")


custom_style_fancy = q.Style([
    ('qmark', 'fg:#673ab7 bold'),       # token in front of the question
    ('question', 'bold'),               # question text
    ('answer', 'fg:#f44336 bold'),      # submitted answer text behind the question
    ('pointer', 'fg:#673ab7 bold'),     # pointer used in select and checkbox prompts
    ('highlighted', 'fg:#673ab7 bold'), # pointed-at choice in select and checkbox prompts
    ('selected', 'fg:#cc5454'),         # style for a selected item of a checkbox
    ('separator', 'fg:#cc5454'),        # separator in lists
    ('instruction', 'fg:#ffe200'),      # user instructions for select, rawselect, checkbox
    ('text', 'fg:#83ff59'),             # plain text
    ('disabled', 'fg:#858585 italic')   # disabled choices for select and checkbox prompts
])
# winsound.PlaySound("MENU_THEME.wav", winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_LOOP)

EVENTS_forest = ["Meditating Monk", "Shop", "Goblin caravan", "Druid"]
EVENTS_dungeon = ["Snow Shrine", "Shop", "Alter Of Blood"]
current_events = EVENTS_forest

SPELL_BOOK = {
    "Fireball": {"cost": 3, "type": "attack"},
    "Heal prayer": {"cost": 1, "type": "heal"},
    "X Slash": {"cost": 3, "type": "attack"},
    "Smite": {"cost": 2, "type": "buff"},
    "Greater heal": {"cost": 3, "type": "heal"},
    "Holy Fire": {"cost": 1, "type": "attack"},
    "Ice Shock": {"cost": 1, "type": "attack"},
    "SnowGrave": {"cost": 20, "type": "attack"},
    "Summon Companion": {"cost": 3, "type": "summon"},
    "Eldritch Blast": {"cost":1, "type": "attack"}
}

ACTIONS = ["Attack", "Defend", "Item", "Skills", "Check"]

def get_bundled_path(relative_path):
    base_path = getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base_path, relative_path)

def get_save_path(relative_path):
    if getattr(sys, 'frozen', False):
        # Running as compiled .exe -> folder where Rpg_yaml.exe sits
        base_path = os.path.dirname(sys.executable)
    else:
        # Running as normal .py script -> folder where Rpg_yaml.py sits
        base_path = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_path, relative_path)


yaml_path = get_bundled_path(os.path.join("Rpg_yaml_folder", "player_types.yaml"))
with open(yaml_path, "r") as f:
        CLASSES = yaml.safe_load(f)

class_list = [CLASSES["Warrior"], CLASSES["Wizard"], CLASSES["Cleric"], CLASSES["Paliden"]]

os.makedirs(get_save_path("saves"), exist_ok=True)

file_map = {
    "File 1": get_save_path(os.path.join("saves", "save_1.yaml")),
    "File 2": get_save_path(os.path.join("saves", "save_2.yaml")),
    "File 3": get_save_path(os.path.join("saves", "save_3.yaml")),
}

Monsters = {
    "skeleton": {"name": "Skeleton", "max_hp": 60, "defence": 0, "attack": 35, "potion": 1, "magic_defence": False, "skills": ["Fireball"], "exp": 25},
    "slime": {"name": "Slime", "max_hp": 50, "defence": 7, "attack": 20, "potion": 0, "magic_defence": True, "skills": [], "exp": 30},
    "wolf": {"name": "Wolf", "max_hp": 40, "defence": 2, "attack": 50, "potion": 0, "magic_defence": False, "skills": [], "exp": 25},
    "goblin_warrior": {"name": "Goblin Warrior", "max_hp": 80, "defence": 3, "attack": 45, "potion": 2, "magic_defence": False, "skills": ["X Slash"], "exp": 50},
    "Druid": {"name": "Druid", "max_hp": 80, "defence": 3, "attack": 33, "potion": 15, "magic_defence": True, "skills": [""], "exp": 100},
    "zombie": {"name": "Zombie", "max_hp": 80, "defence": 0, "attack": 20, "potion": 2, "magic_defence": False, "skills": [""], "exp": 40}
}


Random_encounters = [
    "skeleton", "wolf", "slime", "zombie"
]

def battle(monster):
        global hero
        monster_hp = monster["max_hp"] * (hero["level"]/2)
        monster_max_hp = monster_hp
        monster_potions = monster["potion"]
        turn = "player"
        m_mana = 1
        active_summon = ""


        print(f"\n[bold red]A wild {monster['name']} appears![/bold red]\n")
        
        while hero["hp"] > 0 and monster_hp > 0:
            if hero["energy"] > hero["max_mana"]:
                hero["energy"] = hero["max_mana"]


            if turn == "player":
                print(f"[purple]Energy: " + hf.calculate_health(hero["energy"], hero["max_mana"], False) + f" [green]Health: {hero["hp"]}")
                if hero["smite_timer"] > 0: print(f"You have {hero["smite_timer"]} turns left of [italic yellow]divine smite")
                action = q.select("What do you do?", ACTIONS).ask()

                if action == "Attack":
                    damage = (randint(1, hero["attack"]) + (hero["attack"]//2)) - monster["defence"]
                    if damage <= 0:
                        print("[italic brown]You missed!")
                    else:
                        print(f"[italic blue]Monster[/italic blue] [green]took {damage} damage[/green]")
                        monster_hp -= damage
                        
                elif action == "Item":
                    if hero["heals"] > 0:
                        print("[green]You healed 50 HP and used one potion![/green]")
                        hero["hp"] += 50
                        hero["heals"] -= 1
                    else:
                        print("[red]No potions left![/red]")
                        continue
                        
                elif action == "Defend":
                    print("[cyan]Your defence rose by 5 for this combat segment![/cyan]")
                    hero["defence"] += 5
                    hero["energy"] += 1
                    
                elif action == "Skills":
                    
                    print(f"[purple]Energy: {hero["energy"]}")
                    
                    clean_skill_name = q.select("Choose a skill", hero["skills"]).ask()
                    
                    spell_data = SPELL_BOOK[clean_skill_name]
                    
                    if hero["energy"] >= spell_data["cost"]:
                        hero["energy"] -= spell_data["cost"]
                        
                        if clean_skill_name == "Fireball":
                            if monster["magic_defence"]:
                                print("The [italic blue]Monster[/italic blue] is immune to magic attacks")
                            else:
                                damage = max(0, (hero["magic"] * 3) - monster["defence"])
                                print(f"[italic blue]Monster[/italic blue] [green]took {damage} magic damage![/green]")
                                monster_hp -= damage
                                
                        elif clean_skill_name == "Heal prayer":
                            print(f"[green]You healed {(hero["max_hp"] * 0.25) + hero["magic"]} HP![/green]")
                            hero["hp"] += (hero["max_hp"] * 0.25) + hero["magic"]

                        elif clean_skill_name == "Greater heal":
                            print(f"[green]You healed {round(hero["max_hp"] * 0.75)} HP![/green]")
                            hero["hp"] += round(hero["max_hp"] * 0.75)

                        elif clean_skill_name == "X Slash":
                            damage = max(0, (hero["attack"] * 4) - monster["defence"])
                            print(f"[italic blue]Monster[/italic blue] [green]took {damage} damage![/green]")
                            monster_hp -= damage

                        elif clean_skill_name == "Smite":
                            print("[italic red]Attack[/italic red] boosted for 3 rounds")
                            hero["smite_timer"] += 3
                            hero["attack"] = hero["attack_base"] * 3

                        elif clean_skill_name == "Holy Fire" or clean_skill_name == "Ice Shock":
                            if monster[
                                "magic_defence"]:
                                print("The [italic blue]Monster[/italic blue] is immune to magic attacks")
                            else:
                                damage = (monster_hp // 5) + (hero["magic"] // 2)
                                print(f"[italic blue]Monster[/italic blue] [green]took {damage} damage![/green]")
                                monster_hp -= damage

                        elif clean_skill_name == "SnowGrave":
                            damage = max(0, ((hero["magic"] * 40) + 600) + randint(1, 100))
                            print(f"[italic blue]Monster[/italic blue] [green]took {damage} [blue]Ice[/blue] damage![/green]")
                            monster_hp -= damage

                        elif clean_skill_name == "Summon Companion":
                            print("You summoned a friendly wolf")
                            active_summon = "wolf"

                        elif clean_skill_name == "Eldritch Blast":
                            if monster["magic_defence"]:
                                print("The [italic blue]Monster[/italic blue] is immune to magic attacks")
                            else:
                                damage = randint(hero["magic"]//2, int(hero["magic"]*1.5))
                                print(f"[italic blue]Monster[/italic blue] [green]took {damage} damage![/green]")
                                monster_hp -= damage

                    else:
                        print("[red]Not enough energy![/red]")
                        continue

                elif action == "Check":
                    print(monster)

                
                if monster_hp <= 0:
                    # winsound.PlaySound("MENU_THEME.wav", winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_LOOP)
                    print("\n[bold green]You win![/bold green]")
                    hero["exp"] += monster["exp"]
                    print(f"You got {monster["exp"]} exp")
                    break
                    
                q.press_any_key_to_continue().ask()
                turn = "monster"
                
            elif turn == "monster":
                print("\n[blue]Monster turn: [/blue]")
                if monster_hp < (monster["max_hp"] / 2) and monster_potions > 0:
                    print("The [blue]monster[/blue] drank a potion and healed 20 HP!")
                    monster_hp += 20
                    monster_potions -= 1
                    print(monster_potions)
                elif "Fireball" in monster["skills"] and m_mana >= 3 or "X Slash" in monster["skills"] and m_mana >= 3:
                    damage = (monster["attack"] * 1.5) - hero["defence"]
                    if "Fireball" in monster["skills"]:
                        print("The [italic blue]Monster[/italic blue] cast Fireball")
                    else:
                        print("The [italic blue]Monster[/italic blue] cast X Slash")
                    print(f"[italic green]You[/italic green] [red]took {damage} damage[/red]")
                    hero["hp"] -= damage
                    m_mana -= 3
                else:
                    damage = max(0, randint(0, monster["attack"]) - hero["defence"])
                    if damage == 0:
                        print("The [blue]Monster[/blue] missed")
                    else:
                        print(f"[italic green]You[/italic green] [red]took {damage} damage[/red]")
                        hero["hp"] -= damage
                        
                if hero["hp"] <= 0:
                    print("\n[italic red]You lose...[/italic red]")
                    game_over()
                    break
                    
                q.press_any_key_to_continue().ask()
                turn = "end"
                
            elif turn == "end":
                if active_summon == "wolf":
                    print(f"The Wolf attacked the [italic blue]{monster["name"]}[/italic blue] and it took 5 damage")
                    monster_hp -= hero["attack"] 
                print("\n[bold]End of round results:[/bold]")
                print(f"[blue]Monster HP:[/blue] " + hf.calculate_health(monster_hp, monster_max_hp))
                print(f"[green]Your HP:[/green] {hero["hp"]}")
                q.press_any_key_to_continue().ask()
                hero["energy"] += 1
                m_mana += 1
                if hero["smite_timer"] > 0:
                    hero["smite_timer"] -= 1
                else:
                    hero["attack"] = hero["attack_base"]
                hero["defence"] = hero["defence_base"]
                turn = "player"

def game_over():
    music_path = get_bundled_path("FaintCourage.mp3")
    pygame.mixer.music.load(music_path)
    pygame.mixer.music.play()
    choice = q.select("Do you continue?", ["Continue", "Give up"]).ask()
    if choice == "Give up":
        print("Then the world was covered in darkness... . .  .  .   .   .")
    raise ValueError("Restart Game")
    
def options():
    global chosen_class, hero, current_events, EVENTS_forest, amount_of_choices, EVENTS_dungeon

    print(amount_of_choices)

    if hero["location"] == "forest":
        EVENTS = EVENTS_forest
        music_path = get_bundled_path("PerituneMaterial_Holy_Place3.mp3")
        pygame.mixer.music.load(music_path)
        pygame.mixer.music.play()
    else: 
        EVENTS = EVENTS_dungeon
        music_path = get_bundled_path("CardCastle.mp3")
        pygame.mixer.music.load(music_path)
        pygame.mixer.music.play()

    amount_of_choices +=1

    if amount_of_choices > 5:
        hero["location"] = "dungeon"
 
    choices = sample(EVENTS, min(3, len(EVENTS)))
    selected_choice = q.select("Choose a choice", choices).ask()

    if selected_choice == "Snow Shrine":
        print("The Shrine")
        selected_choice = q.select("Choose a become ice mage", ["yes","no"]).ask()
        if selected_choice == "yes":
            if chosen_class == CLASSES["Wizard"]:
                chosen_class = CLASSES["Ice_Mage"]
                update_stats()
            else:
                print("You dont have the skills required to do this")

    elif selected_choice == "Alter Of Blood":
            print("The Altar")
            selected_choice = q.select("Choose a become a Warlock", ["yes","no"]).ask()
            if selected_choice == "yes":
                if chosen_class == CLASSES["Wizard"]:
                    chosen_class = CLASSES["Warlock"]
                    update_stats()
                else:
                    print("You dont have the skills required to do this")

    elif selected_choice == "Shop":

        item_choice = q.select("Choose your item", ["Potion (Cost: 20)", "Armor (Cost: 30)", "Leave"]).ask()

        if  item_choice == "Potion (Cost: 20)" and hero["gold"] >= 20:
            hero["heals"] += 1
            hero["gold"] -= 20
        elif item_choice == "Armor (Cost: 30)" and hero["gold"] >= 30:
            hero["gold"] -= 30
            hero["defence_base"] += 5
        elif item_choice == "Leave":
            pass
        else:
            print("[red]You dont have enough money")

    elif selected_choice == "Goblin caravan":
        print("The Goblin Caravan is tipped over")
        selected_choice = q.select("Will you help or fight the goblin", ["help", "fight", "none"]).ask()
        if selected_choice == "help":
            if randint(1, chosen_class["attack"]) >= 10:
                print("you help the goblin and they reward you wih a potion and some gold")
                hero["heals"] += 1
                hero["gold"] += 30
            else:
                print("You couldnt help the goblins")
        elif selected_choice == "fight":
            battle(Monsters["goblin_warrior"])

    elif selected_choice == "Meditating Monk":
        selected_choice = q.select("Will you train with the monk", ["yes", "no"]).ask()
        if selected_choice == "yes":
            if chosen_class["name"] == "Warrior":
                print("You became a Monk")
                chosen_class = CLASSES["Monk"]
                update_stats()
            else:
                print("You became better at dodging")
                hero["defence_base"] += 1
    elif selected_choice == "Druid":
        selected_choice = q.select("Will you train with the druid", ["yes", "no", "Fight the druid"]).ask()
        if selected_choice == "yes":
            if chosen_class["name"] == "Cleric":
                print("You became a Druid")
                chosen_class = CLASSES["Druid"]
                update_stats()
            else:
                print("You became better at magic")
                hero["magic"] += 1
        elif selected_choice == "Fight the druid":
            battle(Monsters["Druid"])

    test = choice(Random_encounters)
    print(test)
    random_monster_data = Monsters[test]
    battle(random_monster_data)
    hero["gold"] += 10
    print(f"Gold: {hero["gold"]}")
    print(f"Health: {hero["hp"]}")
    print(f"Potions: {hero["heals"]}")
    level_check()
    options()
    


while True:

    # Main Menu
    menu_option = q.select("Main Menu", ["Play", "Delete File", "Credits"], style=custom_style_fancy).ask()
    new_game = True
    if menu_option == "Delete File":
        file_selection = q.select("Select your save file", ["File 1", "File 2", "File 3"], style=custom_style_fancy).ask()

        filename = file_map[file_selection]
        
        with open(filename, "r") as f:
            file = yaml.safe_load(f)
            new_game = True
            current_events = list(EVENTS_forest)
        
    elif menu_option == "Play":
        file_selection = q.select("Select your save file", ["File 1", "File 2", "File 3"], style=custom_style_fancy).ask()
        
        # Map menu choices to actual file names
        filename = file_map[file_selection]

        try:
            with open(filename, "r") as f:
                file = yaml.safe_load(f)
            chosen_class = CLASSES[file["player_type"]]
            new_game = False
            current_events = list(EVENTS_forest)
        except FileNotFoundError:
            print(f"[red]Save file '{filename}' not found! Starting a New Game instead.[/red]")
            new_game = True

    elif menu_option == "Credits":
        print("\n[yellow]Forest music by PerituneMaterial\nDungeon and game over music by Toby Fox\nRest of the game by Eli\n")
        continue

    current_events = EVENTS_forest

    if new_game:
        class_choice = q.select("What Class Do You choose", class_list, style=custom_style_fancy).ask()

        chosen_class = CLASSES[class_choice]

        hero = {
            "player_type": chosen_class["name"],
            "heals": 3,
            "attack_base": chosen_class["attack"],
            "attack": chosen_class["attack"],
            "defence_base": chosen_class["defence"],
            "defence": chosen_class["defence"],
            "max_hp": chosen_class["max_hp"],
            "max_mana": chosen_class["max_mana"],
            "hp": chosen_class["max_hp"],
            "energy": 1,
            "smite_timer": 0,
            "magic": chosen_class["magic"],
            "skills": chosen_class["skills"],
            "gold": 10,
            "location": "forest",
            "level": 1,
            "exp": 0
        }

    else:
        with open(filename, "r") as f:        
            hero = yaml.safe_load(f)

    def update_stats():
        global hero, filename
        hero["skills"] = chosen_class["skills"]

        level_check()
        

    # start the game
    update_stats()

    try:
        while True:
            options()
    except ValueError as e:
        if str(e) == "Restart Game":
            pass 
        else:
            raise e