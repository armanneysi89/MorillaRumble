class_name SideQuests
extends RefCounted

## Nebenquests der drei Level. Jede Quest gehört zu einem Auftraggeber (QuestGiver) und hat eine Art:
##   collect – Quest-Gegenstände einsammeln (Pickup-IDs beginnen mit "prefix")
##   kill    – Gegner besiegen, solange die Quest aktiv ist (optional nur ein Gegnertyp: "filter")
##   hit     – Quest-Glocken schlagen (Element-IDs beginnen mit "prefix")
##   crate   – Kisten zerschlagen (Kisten-IDs beginnen mit "prefix")
## Bei collect, hit und crate zählt der Weltzustand: Was vor der Annahme erledigt wurde, zählt mit.
## Belohnung: "gems" (Kristalle), "max_hp" (dauerhaft mehr Leben), "heal" (volle Heilung).

const QUESTS := {
	"dojo_belts": {
		"title": "Verlorene Gürtel", "level": "dojo", "type": "collect", "goal": 4, "prefix": "dojo_belt_",
		"item": "Gürtel", "giver": "kenji",
		"task": "Sammle Kenjis verlorene Gürtel im Dojo-Garten.",
		"reward": {"gems": 3}, "reward_text": "3 Kristalle",
		"offer": [
			["Kenji", "Morilla! Die Hüllen haben unsere Gürtelwand umgeworfen. Die Gürtel aller Schüler liegen jetzt im Garten verstreut."],
			["Morilla", "Wie viele fehlen?"],
			["Kenji", "Vier. Einer liegt oben auf den Regalen, die anderen im Garten – manche ganz hoch. Bringst du sie mir zurück?"],
		],
		"remind": "Ich zähle %d von %d Gürteln. Die anderen liegen noch im Garten.",
		"done": [
			["Kenji", "Alle vier! Mo wird stolz sein. Hier, die Kristalle habe ich im Garten gefunden – du brauchst sie mehr als ich."],
		],
	},
	"dojo_hunt": {
		"title": "Hüllenjagd", "level": "dojo", "type": "kill", "goal": 6, "giver": "hana",
		"task": "Besiege Schattenhüllen für Oma Hana.",
		"reward": {"max_hp": 1}, "reward_text": "+1 maximales Leben",
		"offer": [
			["Oma Hana", "Ah, der Gorilla mit den großen Händen. Diese Schattenhüllen trampeln mir den Teegarten kaputt."],
			["Morilla", "Ich kümmere mich darum."],
			["Oma Hana", "Sechs, mein Junge. Wirf mir sechs von ihnen hinaus. Dann brühe ich dir etwas, das dich stärker macht."],
		],
		"remind": "%d von %d. Die Hüllen kommen immer wieder – lass dich nicht umzingeln.",
		"done": [
			["Oma Hana", "Sechs! Und nicht einmal außer Atem. Trink das – ein Rezept meiner Großmutter. Es stärkt das Herz für immer."],
		],
	},
	"dojo_bells": {
		"title": "Die Weckglocken", "level": "dojo", "type": "hit", "goal": 3, "prefix": "dojo_bell_", "giver": "hana",
		"item": "Glocken",
		"task": "Schlage die drei Weckglocken des Dojos.",
		"reward": {"gems": 2, "heal": true}, "reward_text": "2 Kristalle und volle Heilung",
		"offer": [
			["Oma Hana", "Früher weckten drei Glocken das ganze Dojo. Seit der Schattenmeister hier war, schweigen sie."],
			["Oma Hana", "Eine hängt auf dem Dach der Halle, zwei im Garten. Schlag sie an, dann wissen die Schüler, dass es weitergeht."],
		],
		"remind": "%d von %d Glocken läuten wieder. Hörst du sie?",
		"done": [
			["Oma Hana", "Hörst du das? Das Dojo atmet wieder. Danke, Morilla."],
		],
	},
	"bamboo_lotus": {
		"title": "Mondlotus", "level": "bamboo", "type": "collect", "goal": 5, "prefix": "bamboo_lotus_",
		"item": "Mondlotus", "giver": "bao",
		"task": "Pflücke fünf Mondlotus-Blüten für Mönch Bao.",
		"reward": {"max_hp": 1}, "reward_text": "+1 maximales Leben",
		"offer": [
			["Bao", "Psst. Nicht so laut, Großer. Die Mondlotus-Blüten öffnen sich nur, wenn es still ist."],
			["Morilla", "Mondlotus?"],
			["Bao", "Aus fünf Blüten brühe ich einen Tee, der das Herz stärkt. Sie wachsen hoch oben, wo die Schatten nicht hinkommen."],
		],
		"remind": "%d von %d Blüten. Schau nach oben – in den Wipfeln und über dem Hain.",
		"done": [
			["Bao", "Fünf! Und keine zerdrückt. Trink, trink. Spürst du, wie dein Herz kräftiger schlägt?"],
		],
	},
	"bamboo_rivals": {
		"title": "Blaue Rivalen", "level": "bamboo", "type": "kill", "goal": 5, "filter": "rival", "giver": "lin",
		"task": "Besiege fünf blaue Rivalen für Lin.",
		"reward": {"gems": 3}, "reward_text": "3 Kristalle",
		"offer": [
			["Lin", "Die blauen Rivalen haben meine Kräuterbeete zertreten. Sie sind stärker als die Rekruten."],
			["Morilla", "Wie viele sind es?"],
			["Lin", "Fünf habe ich gezählt. Besiege sie, und ich gebe dir die Kristalle, die ich beim Sammeln gefunden habe."],
		],
		"remind": "%d von %d Rivalen. Die blauen Gürtel erkennst du sofort.",
		"done": [
			["Lin", "Fünf blaue Gürtel weniger! Hier, die Kristalle. Und pass auf dich auf – in der Arena warten noch mehr."],
		],
	},
	"bamboo_chimes": {
		"title": "Windspiele", "level": "bamboo", "type": "hit", "goal": 4, "prefix": "bamboo_chime_", "giver": "lin",
		"item": "Windspiele",
		"task": "Bring die vier Windspiele des Hains zum Klingen.",
		"reward": {"gems": 2, "heal": true}, "reward_text": "2 Kristalle und volle Heilung",
		"offer": [
			["Lin", "Hörst du das? Nichts. Früher klangen hier überall Windspiele. Sie halten die Schatten fern."],
			["Lin", "Vier hängen noch im Hain. Schlag sie an – vielleicht kommt dann auch der Wind zurück."],
		],
		"remind": "%d von %d Windspielen klingen. Eines hängt hoch oben.",
		"done": [
			["Lin", "Der Hain singt wieder. Komm her, ich verbinde deine Wunden."],
		],
	},
	"quarry_ore": {
		"title": "Glutgestein", "level": "quarry", "type": "collect", "goal": 5, "prefix": "quarry_ore_",
		"item": "Glutgestein", "giver": "grete",
		"task": "Bring Grete fünf Brocken Glutgestein.",
		"reward": {"max_hp": 1}, "reward_text": "+1 maximales Leben",
		"offer": [
			["Grete", "Na, du bist aber ein Brocken. Kannst du klettern?"],
			["Morilla", "Wenn es sein muss."],
			["Grete", "Es muss. Im Steinbruch liegt Glutgestein – fünf Brocken brauche ich für einen neuen Hammer. Die besten liegen ganz oben."],
		],
		"remind": "%d von %d Brocken. Das Glutgestein leuchtet orange, du kannst es nicht übersehen.",
		"done": [
			["Grete", "Prächtig. Daraus schmiede ich dir ein Amulett – es macht dich zäher. Leg es nie ab."],
		],
	},
	"quarry_crates": {
		"title": "Kistenbruch", "level": "quarry", "type": "crate", "goal": 6, "prefix": "quarry_crate_", "giver": "pip",
		"item": "Kisten",
		"task": "Zerschlage sechs Kisten im Steinbruch für Pip.",
		"reward": {"gems": 4}, "reward_text": "4 Kristalle",
		"offer": [
			["Pip", "Die Schattenhüllen haben unsere Vorräte in Kisten versteckt und vernagelt. Ich krieg sie nicht auf!"],
			["Morilla", "Ich schon."],
			["Pip", "Sechs Stück! Hau sie kaputt – mit Schlägen oder mit dem Suplex. Was drin ist, darfst du behalten."],
		],
		"remind": "%d von %d Kisten. Manche stehen hinter dem Schacht.",
		"done": [
			["Pip", "Wahnsinn! Hier, das sind meine Ersparnisse. Vier Kristalle – kauf dir was Schönes."],
		],
	},
	"quarry_bells": {
		"title": "Signalglocken", "level": "quarry", "type": "hit", "goal": 3, "prefix": "quarry_bell_", "giver": "pip",
		"item": "Signalglocken",
		"task": "Läute die drei Signalglocken des Steinbruchs.",
		"reward": {"gems": 2, "heal": true}, "reward_text": "2 Kristalle und volle Heilung",
		"offer": [
			["Pip", "Und noch was: Die Signalglocken warnen die Arbeiter vor dem Eisenrücken. Keiner traut sich hin."],
			["Pip", "Drei Glocken. Läute sie alle, dann wissen die anderen, dass der Weg sicher ist."],
		],
		"remind": "%d von %d Glocken läuten. Die letzte hängt nah am Eisenrücken.",
		"done": [
			["Pip", "Alle drei! Die Arbeiter kommen zurück. Hier, ruh dich kurz aus."],
		],
	},
}

## Auftraggeber: Name im Dialog, Porträt und ihre Quests (alle gleichzeitig annehmbar).
const GIVERS := {
	"kenji": {"name": "Kenji", "portrait": "res://assets/ui/kenji_portrait.png", "quests": ["dojo_belts"],
		"idle": "Danke noch mal, Morilla. Ich trainiere jetzt doppelt so hart."},
	"hana": {"name": "Oma Hana", "portrait": "res://assets/ui/hana_portrait.png", "quests": ["dojo_hunt", "dojo_bells"],
		"idle": "Komm wieder, wenn du einen Tee brauchst. Und iss etwas, du bist ganz dünn geworden."},
	"bao": {"name": "Bao", "portrait": "res://assets/ui/bao_portrait.png", "quests": ["bamboo_lotus"],
		"idle": "Atme ein. Atme aus. Der Hain ist still – genieße es."},
	"lin": {"name": "Lin", "portrait": "res://assets/ui/lin_portrait.png", "quests": ["bamboo_rivals", "bamboo_chimes"],
		"idle": "Meine Kräuter wachsen schon nach. Danke, Morilla."},
	"grete": {"name": "Grete", "portrait": "res://assets/ui/grete_portrait.png", "quests": ["quarry_ore"],
		"idle": "Das Amulett steht dir. Jetzt geh und hau den Eisenrücken um."},
	"pip": {"name": "Pip", "portrait": "res://assets/ui/pip_portrait.png", "quests": ["quarry_crates", "quarry_bells"],
		"idle": "Wenn ich groß bin, werde ich auch so stark wie du!"},
}

## Quest-Gegenstände: Pickup-Art -> Textur.
const ITEM_TEXTURES := {
	"belt": "res://assets/environments/dojo/props/quest_belt.png",
	"lotus": "res://assets/environments/bamboo/props/quest_lotus.png",
	"ore": "res://assets/environments/quarry/props/quest_ore.png",
}
## Quest-Glocken: Stil -> Textur.
const BELL_TEXTURES := {
	"dojo": "res://assets/environments/dojo/props/bell_dojo.png",
	"bamboo": "res://assets/environments/bamboo/props/bell_bamboo.png",
	"quarry": "res://assets/environments/quarry/props/bell_quarry.png",
}


static func get_quest(id: String) -> Dictionary:
	return QUESTS.get(id, {})


static func for_level(level_id: String) -> Array[String]:
	var out: Array[String] = []
	for id: String in QUESTS:
		if QUESTS[id]["level"] == level_id:
			out.append(id)
	return out


## Quest, zu der ein Pickup / eine Glocke / eine Kiste gehört ("" = keine).
static func quest_for(type: String, object_id: String) -> String:
	for id: String in QUESTS:
		var q: Dictionary = QUESTS[id]
		if q["type"] == type and object_id.begins_with(str(q.get("prefix", "\u0000"))):
			return id
	return ""
