extends SceneTree

## Prüft die Nebenquests (SideQuests) in allen drei Leveln:
##   XDG_DATA_HOME=/tmp/x godot --headless --path . --script tools/quest_test.gd
##
##  - jeder Auftraggeber steht im Level, jede Quest gehört zu einem Auftraggeber des Levels
##  - jede Quest ist erfüllbar: genug Quest-Gegenstände, Glocken, Kisten bzw. passende Gegner (inkl. Arena)
##  - Ablauf: Fortschritt vor der Annahme zählt bei Sammel-/Glocken-/Kistenquests, Jagd zählt erst nach der Annahme,
##    Abschluss vergibt die Belohnung genau einmal

const LEVELS := {
	"dojo": "res://scenes/levels/dojo_level.tscn",
	"bamboo": "res://scenes/levels/bamboo_level.tscn",
	"quarry": "res://scenes/levels/quarry_level.tscn",
}

var _fails := 0


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var prog := root.get_node("Progression")
	prog.new_game()
	for level_id: String in LEVELS:
		await _check_level(level_id)
	_check_flow(prog)
	print("RESULT quests fails=%d" % _fails)
	quit(_fails)


func _check_level(level_id: String) -> void:
	var level: Node2D = (load(LEVELS[level_id]) as PackedScene).instantiate()
	root.add_child(level)
	await process_frame
	await process_frame
	var givers := {}
	for g in get_nodes_in_group("quest_givers"):
		givers[g.get("giver_id")] = g
	var arena_spawns := []
	if level.get("arena") != null and level.arena != null:
		for wave: Array in level.arena.waves:
			for s: Variant in wave:
				arena_spawns.append(s[1] if s is Array else "recruit")
	for id in SideQuests.for_level(level_id):
		var q := SideQuests.get_quest(id)
		_check("%s: Auftraggeber '%s' steht im Level" % [id, q["giver"]], givers.has(q["giver"]))
		_check("%s: Auftraggeber kennt die Quest" % id, (SideQuests.GIVERS[q["giver"]]["quests"] as Array).has(id))
		var available := 0
		match str(q["type"]):
			"collect":
				for p: Array in level.pickups:
					if str(p[0]).begins_with(q["prefix"]):
						_check("%s: Gegenstand '%s' hat eine Quest-Art" % [id, p[0]], SideQuests.ITEM_TEXTURES.has(p[3]))
						available += 1
			"hit":
				for e: Array in level.elements:
					if e[0] == "bell" and str(e[1]).begins_with(q["prefix"]):
						available += 1
			"crate":
				for e: Array in level.elements:
					if e[0] == "crate" and str(e[1]).begins_with(q["prefix"]):
						available += 1
			"kill":
				var kinds: Array = level.enemies.map(func(e: Array) -> String: return e[3] if e.size() > 3 else "recruit")
				kinds.append_array(arena_spawns)
				for k: String in kinds:
					if not q.has("filter") or q["filter"] == k:
						available += 1
		_check("%s: erfüllbar (%d vorhanden, Ziel %d)" % [id, available, q["goal"]], available >= int(q["goal"]))
	level.queue_free()
	await process_frame
	await process_frame


func _check_flow(prog: Node) -> void:
	prog.new_game()
	# Sammelquest: Fund vor der Annahme zählt.
	prog.set_flag("pickup_dojo_belt_1")
	_check("Sammeln zählt vor der Annahme", prog.side_progress("dojo_belts") == 1)
	prog.accept_side("dojo_belts")
	_check("Quest aktiv", prog.side_state("dojo_belts") == "active")
	for i in range(2, 5):
		prog.set_flag("pickup_dojo_belt_%d" % i)
	_check("Sammelquest bereit", prog.side_ready("dojo_belts"))
	var gems_before: int = prog.gem_count()
	var reward: Dictionary = prog.finish_side("dojo_belts")
	_check("Belohnung Kristalle", prog.gem_count() == gems_before + 3 and reward.get("gems", 0) == 3)
	_check("Quest erledigt", prog.side_state("dojo_belts") == "done")
	_check("Zweiter Abschluss gibt nichts", prog.finish_side("dojo_belts").is_empty())

	# Jagd: zählt erst nach der Annahme, Filter beachtet, Fremdlevel zählt nicht.
	prog.notify_kill("rival", "bamboo")
	_check("Jagd zählt nicht vor der Annahme", prog.side_progress("bamboo_rivals") == 0)
	prog.accept_side("bamboo_rivals")
	prog.notify_kill("recruit", "bamboo")
	prog.notify_kill("rival", "dojo")
	_check("Jagd-Filter und Level beachtet", prog.side_progress("bamboo_rivals") == 0)
	for i in 6:
		prog.notify_kill("rival", "bamboo")
	_check("Jagd gedeckelt auf das Ziel", prog.side_progress("bamboo_rivals") == 5)

	# Leben: +1 maximales Leben bei der Hüllenjagd.
	var hp_before: int = prog.max_hp()
	prog.accept_side("dojo_hunt")
	for i in 6:
		prog.notify_kill("recruit", "dojo")
	prog.finish_side("dojo_hunt")
	_check("Belohnung +1 Leben", prog.max_hp() == hp_before + 1)

	# Kisten und Glocken zählen über den Weltzustand.
	prog.set_flag("crate_quarry_crate_a")
	prog.set_flag("crate_dojo_crate_a")
	_check("Kisten nach Präfix", prog.side_progress("quarry_crates") == 1)
	prog.set_flag("bell_quarry_bell_1")
	_check("Glocken nach Präfix", prog.side_progress("quarry_bells") == 1)
	_check("Erledigte Quests gezählt", prog.side_done_count() == 2)


func _check(label: String, ok: bool) -> void:
	if not ok:
		_fails += 1
	print("%s  %s" % ["PASS" if ok else "FAIL", label])
