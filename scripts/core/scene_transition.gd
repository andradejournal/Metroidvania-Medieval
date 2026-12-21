extends CanvasLayer
## Autoload "SceneTransition": troca de fase com escurecimento.
##
## `go_to(cena, entrada)` escurece a tela, carrega a cena, põe o jogador no
## nó `entrada` (um Marker2D da cena nova) e clareia. A vida do jogador passa
## de uma fase para a outra. O inventário ainda não é levado.

signal finished(scene_path: String)

@export var fade_time := 0.3

var busy := false

var _rect: ColorRect


func _ready() -> void:
	layer = 120
	process_mode = Node.PROCESS_MODE_ALWAYS
	_rect = ColorRect.new()
	_rect.color = Color(Palette.SOMBRA_PROFUNDA, 0.0)
	_rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_rect.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(_rect)


func go_to(scene_path: String, entry: StringName) -> void:
	if busy:
		return
	busy = true
	var hp := -1
	var player := get_tree().get_first_node_in_group(&"player") as Player
	if player != null and player.vitals != null:
		hp = player.vitals.current
	await _fade(1.0)
	var err := get_tree().change_scene_to_file(scene_path)
	if err != OK:
		push_error("SceneTransition: não abriu %s (%d)" % [scene_path, err])
		await _fade(0.0)
		busy = false
		return
	# A cena nova só vira current_scene no quadro seguinte.
	await get_tree().process_frame
	await get_tree().process_frame
	_place_player(entry, hp)
	await _fade(0.0)
	busy = false
	finished.emit(scene_path)


func _place_player(entry: StringName, hp: int) -> void:
	var scene := get_tree().current_scene
	var player := get_tree().get_first_node_in_group(&"player") as Player
	if scene == null or player == null:
		return
	var marker := scene.find_child(String(entry), true, false) as Node2D
	if marker == null:
		push_warning("SceneTransition: entrada '%s' não existe em %s" % [entry, scene.scene_file_path])
	else:
		player.global_position = marker.global_position
		player.checkpoint = marker.global_position
		player.velocity = Vector2.ZERO
		if marker.has_meta(&"facing"):
			player.facing = int(marker.get_meta(&"facing"))
	if hp > 0 and player.vitals != null:
		player.vitals.current = mini(hp, player.vitals.max_hp)
		player.vitals.changed.emit(player.vitals.current, player.vitals.max_hp)
	for cam in get_tree().get_nodes_in_group(&"game_camera"):
		if cam.has_method("snap_to_target"):
			cam.snap_to_target()


func _fade(alpha: float) -> void:
	var tw := create_tween()
	tw.tween_property(_rect, "color:a", alpha, fade_time)
	await tw.finished
