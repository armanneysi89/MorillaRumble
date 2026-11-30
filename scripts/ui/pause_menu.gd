class_name PauseMenu
extends CanvasLayer

## Pausemenü (Esc / P / Start). Läuft auch bei pausiertem Baum weiter.

var _root: Control
var _first: Button
var _log: Label


func _ready() -> void:
	layer = 20
	process_mode = Node.PROCESS_MODE_ALWAYS
	_root = Control.new()
	_root.set_anchors_preset(Control.PRESET_FULL_RECT)
	_root.visible = false
	add_child(_root)

	var dim := ColorRect.new()
	dim.color = Color(0.02, 0.01, 0.06, 0.72)
	dim.set_anchors_preset(Control.PRESET_FULL_RECT)
	_root.add_child(dim)

	var box := VBoxContainer.new()
	box.set_anchors_preset(Control.PRESET_CENTER)
	box.add_theme_constant_override("separation", 22)
	box.grow_horizontal = Control.GROW_DIRECTION_BOTH
	box.grow_vertical = Control.GROW_DIRECTION_BOTH
	_root.add_child(box)

	var title := Label.new()
	title.text = "PAUSE"
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	title.add_theme_font_size_override("font_size", 90)
	title.add_theme_color_override("font_color", UiTheme.ACCENT)
	box.add_child(title)

	# Quest-Logbuch: alle Nebenquests des Levels mit Stand und Auftraggeber.
	_log = Label.new()
	_log.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_log.add_theme_font_size_override("font_size", 28)
	_log.add_theme_color_override("font_color", UiTheme.TEXT)
	_log.add_theme_color_override("font_outline_color", UiTheme.INK)
	_log.add_theme_constant_override("outline_size", 6)
	box.add_child(_log)

	_first = UiTheme.make_button("Weiter")
	_first.pressed.connect(close)
	box.add_child(_first)
	var restart := UiTheme.make_button("Letzter Checkpoint")
	restart.pressed.connect(func() -> void:
		close()
		Game.reload_scene())
	box.add_child(restart)
	var menu := UiTheme.make_button("Hauptmenü")
	menu.pressed.connect(func() -> void:
		close()
		Game.change_scene(Game.MENU_SCENE))
	box.add_child(menu)


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("pause"):
		get_viewport().set_input_as_handled()
		if _root.visible:
			close()
		else:
			open()


func open() -> void:
	_log.text = _quest_log()
	_root.visible = true
	get_tree().paused = true
	_first.grab_focus()


func close() -> void:
	_root.visible = false
	get_tree().paused = false


func _quest_log() -> String:
	var level := get_parent() as LevelBase
	if level == null:
		return ""
	var lines: PackedStringArray = ["NEBENQUESTS  (%d / %d erfüllt)" % [Progression.side_done_count(), SideQuests.QUESTS.size()]]
	for id in SideQuests.for_level(level.level_id):
		var q := SideQuests.get_quest(id)
		var giver: String = SideQuests.GIVERS[q["giver"]]["name"]
		match Progression.side_state(id):
			"done":
				lines.append("erfüllt:  %s" % q["title"])
			"active":
				lines.append("%s  %d / %d  (%s)" % [q["title"], Progression.side_progress(id), int(q["goal"]), giver])
			_:
				lines.append("???  – sprich mit %s" % giver)
	return "\n".join(lines)
