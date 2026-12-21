class_name ShowcaseCamera
extends Camera2D
## Câmera livre do protótipo visual.
##
## A/D ou ←/→: horizontal · ↑/↓: vertical · roda do mouse: zoom em níveis
## discretos · R: posição inicial · 1/2/3: centraliza nos setores.
## Toque: arrastar move a câmera e pinça com dois dedos muda o zoom.
## A posição é arredondada para pixels inteiros para não "tremer" a arte.

signal sector_changed(index: int, sector_name: String)

## Largura e altura do mundo jogável, em pixels internos.
@export var world_size := Vector2i(1440, 270)
## Velocidade em pixels internos por segundo, no zoom 1x.
@export var pan_speed := 160.0
## Níveis de zoom permitidos. 1.0 = 480x270 pixels de mundo na tela.
## Apenas inteiros: preservam a densidade de pixels.
@export var zoom_levels: Array[float] = [1.0, 2.0, 3.0]
@export var start_zoom_index := 0
## Centros horizontais dos setores A, B e C.
@export var sector_centers: Array[float] = [240.0, 720.0, 1200.0]
@export var sector_names: Array[String] = [
	"Cais Imperial", "Caminho das Oliveiras", "Portão da Fortaleza",
]
@export var start_position := Vector2(240, 135)
@export var travel_time := 0.8

var _zoom_index := 1
var _exact_position := Vector2.ZERO
var _tween: Tween
var _current_sector := -1
## Toques ativos (índice -> posição) para arrastar e pinça.
var _touches: Dictionary = {}
var _pinch_start := 0.0


func _ready() -> void:
	_zoom_index = clampi(start_zoom_index, 0, zoom_levels.size() - 1)
	_apply_zoom()
	_exact_position = start_position
	_commit_position()


func _process(delta: float) -> void:
	var dir := Input.get_vector("cam_left", "cam_right", "cam_up", "cam_down")
	if dir != Vector2.ZERO:
		_kill_tween()
		_exact_position += dir * pan_speed * delta / zoom.x
		_commit_position()


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventScreenTouch or event is InputEventScreenDrag:
		_handle_touch(event)
		return
	# Arrastar: o Godot converte toque em mouse, então isto cobre dedo e mouse.
	if event is InputEventMouseMotion and event.button_mask & MOUSE_BUTTON_MASK_LEFT:
		if _touches.size() < 2:
			_kill_tween()
			_exact_position -= event.relative / zoom.x
			_commit_position()
		return
	if event.is_action_pressed("zoom_in"):
		_set_zoom_index(_zoom_index + 1)
	elif event.is_action_pressed("zoom_out"):
		_set_zoom_index(_zoom_index - 1)
	elif event.is_action_pressed("cam_reset"):
		_set_zoom_index(start_zoom_index)
		travel_to(start_position)
	elif event.is_action_pressed("sector_1"):
		go_to_sector(0)
	elif event.is_action_pressed("sector_2"):
		go_to_sector(1)
	elif event.is_action_pressed("sector_3"):
		go_to_sector(2)
	else:
		return
	get_viewport().set_input_as_handled()


func _handle_touch(event: InputEvent) -> void:
	if event is InputEventScreenTouch:
		var t := event as InputEventScreenTouch
		if t.pressed:
			_touches[t.index] = t.position
		else:
			_touches.erase(t.index)
		_pinch_start = _pinch_distance()
		return
	var d := event as InputEventScreenDrag
	if not _touches.has(d.index):
		return
	_touches[d.index] = d.position
	if _touches.size() == 2 and _pinch_start > 0.0:
		# Zoom em níveis inteiros: só troca de nível após um gesto claro.
		var ratio := _pinch_distance() / _pinch_start
		if ratio > 1.4:
			_set_zoom_index(_zoom_index + 1)
			_pinch_start = _pinch_distance()
		elif ratio < 0.7:
			_set_zoom_index(_zoom_index - 1)
			_pinch_start = _pinch_distance()


func _pinch_distance() -> float:
	if _touches.size() != 2:
		return 0.0
	var p: Array = _touches.values()
	return (p[0] as Vector2).distance_to(p[1])


func go_to_sector(index: int) -> void:
	if index < 0 or index >= sector_centers.size():
		return
	travel_to(Vector2(sector_centers[index], _exact_position.y))


func travel_to(target: Vector2) -> void:
	_kill_tween()
	_tween = create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	_tween.tween_method(_tween_step, _exact_position, _clamped(target), travel_time)


## Move a câmera instantaneamente (usado pela captura de screenshots).
func snap_to(target: Vector2) -> void:
	_kill_tween()
	_exact_position = target
	_commit_position()


func current_sector() -> int:
	return _current_sector


func zoom_level() -> float:
	return zoom_levels[_zoom_index]


func _tween_step(p: Vector2) -> void:
	_exact_position = p
	_commit_position()


func _set_zoom_index(i: int) -> void:
	_zoom_index = clampi(i, 0, zoom_levels.size() - 1)
	_apply_zoom()
	_commit_position()


func _apply_zoom() -> void:
	var z := zoom_levels[_zoom_index]
	zoom = Vector2(z, z)


## Limita a câmera ao mundo considerando o tamanho visível no zoom atual.
func _clamped(p: Vector2) -> Vector2:
	var half := get_viewport_rect().size / zoom / 2.0
	var out := p
	for axis in 2:
		var lo := half[axis]
		var hi := float(world_size[axis]) - half[axis]
		out[axis] = float(world_size[axis]) / 2.0 if lo > hi else clampf(p[axis], lo, hi)
	return out


func _commit_position() -> void:
	_exact_position = _clamped(_exact_position)
	global_position = _exact_position.round()
	_update_sector()


func _update_sector() -> void:
	var best := 0
	for i in sector_centers.size():
		if absf(sector_centers[i] - _exact_position.x) < absf(sector_centers[best] - _exact_position.x):
			best = i
	if best != _current_sector:
		_current_sector = best
		sector_changed.emit(best, sector_names[best])


func _kill_tween() -> void:
	if _tween and _tween.is_valid():
		_tween.kill()
