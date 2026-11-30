class_name QuestGiver
extends CoachNpc

## NPC mit Nebenquests (Daten in SideQuests.GIVERS). Im Gespräch werden fertige Quests abgegeben, neue angeboten
## und laufende mit ihrem Fortschritt in Erinnerung gerufen – alles in einem Gespräch, in dieser Reihenfolge.
## Über dem Kopf zeigt ein Symbol, ob es etwas zu tun gibt: "!" (neue Quest), "?" (Quest abgeben).

var giver_id := "kenji"

var _marker: Label


func _init() -> void:
	idle_anim = &"idle"


func _ready() -> void:
	var def: Dictionary = SideQuests.GIVERS[giver_id]
	coach_id = "quest_" + giver_id
	display_name = def["name"]
	spec_key = giver_id
	portrait_path = def["portrait"]
	super._ready()
	add_to_group("quest_givers")
	_marker = Label.new()
	_marker.add_theme_font_size_override("font_size", 84)
	_marker.add_theme_color_override("font_outline_color", Color(0.05, 0.02, 0.1))
	_marker.add_theme_constant_override("outline_size", 16)
	# Das Symbol schwebt knapp über dem Kopf: Oma Hana ist viel kleiner als Kenji.
	var top := -_head_height() - 130.0
	_marker.position = Vector2(-22, top)
	_marker.z_index = 15
	add_child(_marker)
	var bob := create_tween().set_loops()
	bob.tween_property(_marker, "position:y", top - 20.0, 0.6).set_trans(Tween.TRANS_SINE)
	bob.tween_property(_marker, "position:y", top, 0.6).set_trans(Tween.TRANS_SINE)
	Progression.side_quests_changed.connect(_update_marker)
	_update_marker()


func _exit_tree() -> void:
	if Progression.side_quests_changed.is_connected(_update_marker):
		Progression.side_quests_changed.disconnect(_update_marker)


## Höhe des Kopfes über dem Fußpunkt (Bildschirm-Pixel), aus dem sichtbaren Bereich des Idle-Frames.
func _head_height() -> float:
	var spec := CharacterSpecs.get_spec(spec_key)
	var tex := sprite().sprite_frames.get_frame_texture(&"idle", 0) if sprite().sprite_frames else null
	if tex == null:
		return 300.0
	var used := tex.get_image().get_used_rect()
	return (float(spec["anchor_y"]) - used.position.y) * float(spec["scale"])


func quests() -> Array:
	return SideQuests.GIVERS[giver_id]["quests"]


func get_prompt() -> String:
	return "E: Mit %s sprechen" % display_name


func _update_marker() -> void:
	var offer := false
	var turn_in := false
	for id: String in quests():
		var state := Progression.side_state(id)
		if state == "":
			offer = true
		elif state == "active" and Progression.side_ready(id):
			turn_in = true
	_marker.text = "?" if turn_in else ("!" if offer else "")
	_marker.add_theme_color_override("font_color", Color("7fe08a") if turn_in else Color("ffd24a"))


func interact(player: Morilla) -> void:
	var box := get_tree().get_first_node_in_group("dialogue_box") as DialogueBox
	if box == null:
		return
	player.freeze()
	sprite().play_anim(&"talk")
	var portrait: Texture2D = load(portrait_path) if ResourceLoader.exists(portrait_path) else null
	var said := false
	for id: String in quests():
		var q := SideQuests.get_quest(id)
		var state := Progression.side_state(id)
		if state == "active" and Progression.side_ready(id):
			await box.play_conversation(q["done"])
			_reward(id, player)
			said = true
		elif state == "":
			await box.play_conversation(q["offer"])
			Progression.accept_side(id)
			Sound.sfx("ui")
			var hud := get_tree().get_first_node_in_group("hud") as Hud
			if hud:
				hud.show_banner("NEUE QUEST", "%s – %s" % [q["title"], q["task"]], 3.5)
			# Was schon vor der Annahme erledigt war, zählt sofort: dann gleich abgeben.
			if Progression.side_ready(id):
				await box.play_conversation(q["done"])
				_reward(id, player)
			said = true
		elif state == "active":
			var line: String = q["remind"] % [Progression.side_progress(id), int(q["goal"])]
			await box.play(display_name, portrait, [line] as Array[String])
			said = true
	if not said:
		await box.play(display_name, portrait, [str(SideQuests.GIVERS[giver_id]["idle"])] as Array[String])
	sprite().play_anim(&"idle")
	if is_instance_valid(player):
		player.unfreeze()
	_update_marker()


func _reward(quest_id: String, player: Morilla) -> void:
	var q := SideQuests.get_quest(quest_id)
	var reward := Progression.finish_side(quest_id)
	if reward.has("max_hp"):
		player.health.set_max(Progression.max_hp())
	if reward.has("max_hp") or reward.get("heal", false):
		player.health.heal(99)
	Sound.sfx("quest_done")
	Effects.burst(get_parent(), player.global_position + Vector2(0, -160), Color(0.55, 1.0, 0.65), 20, 320.0, 0.7, 8.0)
	var hud := get_tree().get_first_node_in_group("hud") as Hud
	if hud:
		hud.show_banner("QUEST ERFÜLLT", "%s – Belohnung: %s" % [q["title"], q["reward_text"]], 3.5)
