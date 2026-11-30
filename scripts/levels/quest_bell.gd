class_name QuestBell
extends Node2D

## Quest-Glocke (Gong, Windspiel, Signalglocke): ein Schlag bringt sie zum Klingen. Sie ist ein Trefferziel
## (Hurtbox auf ENEMY_HURT) wie die Kisten, blockiert aber nicht den Weg. Einmal geläutet, bleibt sie still
## leuchtend (Weltzustand "bell_<id>") und zählt für die Hit-Quest ihres ID-Präfixes (siehe SideQuests).

const HEIGHT := 230.0
const HIT_SIZE := Vector2(120, 200)

var bell_id := "bell"
## Stil aus SideQuests.BELL_TEXTURES ("dojo", "bamboo", "quarry").
var style := "dojo"

var _sprite: Sprite2D
var _glow: Node2D
var _rung := false


func _ready() -> void:
	_sprite = Sprite2D.new()
	var path: String = SideQuests.BELL_TEXTURES.get(style, SideQuests.BELL_TEXTURES["dojo"])
	if ResourceLoader.exists(path):
		var tex: Texture2D = load(path)
		_sprite.texture = tex
		_sprite.centered = false
		var s := HEIGHT / tex.get_height()
		_sprite.scale = Vector2(s, s)
		_sprite.offset = Vector2(-tex.get_width() * 0.5, -tex.get_height())
	add_child(_sprite)

	var hurtbox := Hurtbox.new()
	hurtbox.collision_layer = Layers.ENEMY_HURT
	hurtbox.collision_mask = 0
	var cs := CollisionShape2D.new()
	var shape := RectangleShape2D.new()
	shape.size = HIT_SIZE
	cs.shape = shape
	cs.position = Vector2(0, -HIT_SIZE.y * 0.5)
	hurtbox.add_child(cs)
	add_child(hurtbox)
	hurtbox.hit_received.connect(func(_info: HitInfo) -> void: ring())

	_rung = bool(Progression.get_flag("bell_" + bell_id))
	_glow = Effects.glow(self, Vector2(0, -HEIGHT * 0.6), 200.0, Color(1.0, 0.8, 0.4, 0.4 if _rung else 0.12))
	if not _rung:
		# Ungeläutete Glocken pulsieren leicht, damit man sie im Level bemerkt.
		var tw := create_tween().set_loops()
		tw.tween_property(_sprite, "modulate", Color(1.25, 1.15, 0.95), 0.9).set_trans(Tween.TRANS_SINE)
		tw.tween_property(_sprite, "modulate", Color.WHITE, 0.9).set_trans(Tween.TRANS_SINE)


func is_rung() -> bool:
	return _rung


func ring() -> void:
	Sound.sfx("bell_ring", -2.0, randf_range(0.95, 1.05))
	var swing := create_tween()
	swing.tween_property(_sprite, "rotation", 0.08, 0.12).set_trans(Tween.TRANS_SINE)
	swing.tween_property(_sprite, "rotation", -0.05, 0.25).set_trans(Tween.TRANS_SINE)
	swing.tween_property(_sprite, "rotation", 0.0, 0.3).set_trans(Tween.TRANS_SINE)
	if _rung:
		return
	_rung = true
	Progression.set_flag("bell_" + bell_id)
	_sprite.modulate = Color.WHITE
	_glow.modulate = Color(1.0, 0.8, 0.4, 0.4)
	Effects.shockwave(get_parent(), global_position + Vector2(0, -HEIGHT * 0.6), Color(1.0, 0.85, 0.5, 0.8), 220.0, 0.4)
	Effects.burst(get_parent(), global_position + Vector2(0, -HEIGHT * 0.6), Color(1.0, 0.85, 0.5), 14, 260.0, 0.6, 6.0)
	var quest_id := SideQuests.quest_for("hit", bell_id)
	if quest_id != "" and Progression.side_state(quest_id) == "":
		var q := SideQuests.get_quest(quest_id)
		Game.toast("%s: %d / %d klingen wieder." % [q["item"], Progression.side_progress(quest_id), q["goal"]])
	Progression.notify_object("hit", bell_id)
