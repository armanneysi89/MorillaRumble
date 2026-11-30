"""Erzeugt die Roh-Assets der Nebenquests über ComfyUI: Quest-NPCs (Idle, Sprechen, Porträt), Quest-Gegenstände,
Quest-Glocken und das Dekor der neuen Levelabschnitte.

Bereits vorhandene Dateien werden übersprungen. Aufruf: python3 gen_quests.py [name ...]
Jede Figur entsteht zuerst als Idle-Pose (Stilvorlage: Coach Mo), Sprech-Pose und Porträt hängen dann an dieser Idle-Pose.
Danach: python3 process_assets.py <name ...>
"""
import sys
from pathlib import Path

from comfy import generate
from gen_assets import ISO, SPRITE

RAW = Path(__file__).parent / "raw"
STYLE_REF = RAW / "mo_idle_001.png"

STYLE_ONLY = ("Use image 1 only as the art style and rendering reference (same painting style, outline weight and lighting), "
              "not for the character. ")
SAME = "Use image 1 as the exact character reference: the same {who}, identical face, clothes, colors and proportions. "
PORTRAIT = ("Close-up portrait of the head and shoulders, facing the viewer, friendly expression. Hand-painted 2D game character "
            "portrait, clean bold dark outlines, rich shading, centered on a plain flat light grey background, nothing else, no text.")

## Quest-NPC: (Schlüssel, Beschreibung, Seed). Alle stehen in der Seitenansicht nach links wie Coach Mo.
NPCS = [
    ("kenji", "young Japanese martial arts student Kenji, slim teenager with spiky black hair and a bandage on his cheek, "
              "wearing a slightly torn white Brazilian Jiu-Jitsu gi with a yellow belt, bare feet", 3101),
    ("hana", "tiny old Japanese tea master grandmother Hana, grey hair in a bun with a wooden hairpin, warm smile, wearing a "
             "dark indigo kimono with a red apron, holding a small steaming teacup, wooden sandals", 3111),
    ("bao", "anthropomorphic red panda monk Bao, fluffy red and white fur, striped bushy tail, round belly, wearing an orange "
            "and brown monk robe with prayer beads, holding a bamboo staff", 3121),
    ("lin", "young herbalist woman Lin, long black braid, green headscarf, wearing a jade green tunic and dark trousers, "
            "a woven bamboo basket with herbs on her back, straw sandals", 3131),
    ("grete", "sturdy old female stonemason Grete, white hair in a short braid, strong arms, leather apron over a grey work "
              "shirt, heavy boots, a big iron hammer resting on her shoulder", 3141),
    ("pip", "young miner boy Pip, freckles, messy red hair under a leather miner helmet with a small lamp, dusty brown overalls, "
            "a small pickaxe in his hand", 3151),
]

## Quest-Gegenstände, Quest-Glocken und Dekor der neuen Abschnitte: (Name, Prompt, Breite, Höhe, Seed).
PROPS = [
    ("quest_belt", "A neatly rolled up martial arts belt in orange with a black stripe, tied with a small red cord, glowing "
                   "softly, small collectible item. " + ISO, 512, 512, 3201),
    ("quest_lotus", "A glowing pale blue moon lotus flower with silver petals and tiny sparkles, small collectible item. " + ISO,
     512, 512, 3202),
    ("quest_ore", "A chunk of raw rock with glowing amber and copper ore veins and a few small crystals, small collectible "
                  "item. " + ISO, 512, 512, 3203),
    ("bell_dojo", "A small bronze temple bell hanging from a red lacquered wooden post with a striker rope, front view, "
                  "a bell that can be struck. " + ISO, 768, 1024, 3211),
    ("bell_bamboo", "A bamboo wind chime frame: several hollow green bamboo tubes hanging from a short wooden beam on a "
                    "bamboo pole, small paper charm, front view. " + ISO, 768, 1024, 3212),
    ("bell_quarry", "A heavy iron signal bell hanging in a rough timber frame on a stone base, rusty and sturdy, front view, "
                    "a quarry alarm bell. " + ISO, 768, 1024, 3213),
    ("torii", "A red Japanese torii gate with black top beam, slightly weathered, front view, standing on the ground. " + ISO,
     1024, 1024, 3221),
    ("makiwara", "A wooden makiwara punching post wrapped with straw rope, standing in the ground, front view, martial arts "
                 "training equipment. " + ISO, 512, 1024, 3222),
    ("lotus_pond", "A small round pond with dark water, floating lily pads and glowing pale blue lotus flowers, framed by "
                   "mossy stones, front view, low and wide. " + ISO, 1280, 640, 3223),
    ("moon_shrine", "A small mossy stone shrine with a round moon window glowing pale blue, offerings and candles in front, "
                    "front view. " + ISO, 1024, 1024, 3224),
    ("mine_cart", "A wooden mine cart with iron bands on a short piece of rail, filled with grey rocks and a few glowing ore "
                  "chunks, side view. " + ISO, 1024, 768, 3225),
    ("ore_pile", "A pile of broken pale grey quarry stone blocks with a pickaxe and a shovel leaning against it, front view. "
                 + ISO, 1024, 768, 3226),
]


def jobs():
    for key, who, seed in NPCS:
        idle = RAW / f"{key}_idle_001.png"
        yield (f"{key}_idle_001", STYLE_ONLY + "Full body of the " + who + ". Relaxed standing pose, side view facing left. "
               + SPRITE, 1024, 1024, seed, [STYLE_REF])
        yield (f"{key}_talk_001", SAME.format(who=who) + "Talking pose: one hand raised in an explaining gesture, mouth "
               "open, side view facing left. " + SPRITE, 1024, 1024, seed + 1, [idle])
        yield (f"{key}_portrait", SAME.format(who=who) + PORTRAIT, 1024, 1024, seed + 2, [idle])
    for name, prompt, w, h, seed in PROPS:
        yield (name, prompt, w, h, seed, [])


if __name__ == "__main__":
    only = set(sys.argv[1:])
    for name, prompt, w, h, seed, refs in jobs():
        out = RAW / f"{name}.png"
        if out.exists() or (only and name not in only and name.split("_")[0] not in only):
            continue
        if any(not r.exists() for r in refs):
            print("skip (reference missing)", name, flush=True)
            continue
        print("generating", name, flush=True)
        generate(prompt, out, w, h, seed, refs)
    print("done", flush=True)
