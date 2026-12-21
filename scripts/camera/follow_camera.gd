class_name FollowCamera
extends Camera2D
## Câmera lateral do jogo.
##
## - Zona morta horizontal e vertical em volta do foco (o jogador anda um
##   pouco sem a câmera mexer).
## - Antecipação horizontal discreta para o lado em que ele olha.
## - Seguimento suavizado (exponencial, independente do FPS).
## - Vertical: só acompanha quando o jogador está no chão ou sai da zona
##   morta, para saltos pequenos não fazerem a câmera tremer.
## - Limites do mundo e posição final arredondada para pixels inteiros.
## - Tremor muito discreto em impactos pesados (`shake`), em pixels inteiros.

@export var target_path: NodePath
@export var world_rect := Rect2(0, 0, 1920, 360)
## Meia largura/altura da zona morta, em pixels.
@export var dead_zone := Vector2(16, 28)
@export var lookahead := 26.0
@export var lookahead_speed := 2.5
@export var follow_speed := 7.0
## Altura do foco acima dos pés.
@export var focus_height := 40.0

var _target: Node2D
var _focus := Vector2.ZERO
var _exact := Vector2.ZERO
var _look := 0.0
var _shake_amount := 0.0
var _shake_time := 0.0


func _ready() -> void:
	add_to_group(&"game_camera")
	process_callback = Camera2D.CAMERA2D_PROCESS_PHYSICS
	_target = get_node_or_null(target_path) as Node2D
	if _target:
		_focus = _target.global_position - Vector2(0, focus_height)
		_exact = _focus
	_commit(0.0)


## Tremor em pixels por `duration` segundos.
func shake(amount: float, duration: float) -> void:
	_shake_amount = maxf(_shake_amount, amount)
	_shake_time = maxf(_shake_time, duration)


func snap_to_target() -> void:
	if _target:
		_focus = _target.global_position - Vector2(0, focus_height)
		_exact = _focus
		_commit(0.0)


func _physics_process(delta: float) -> void:
	if _target == null or not enabled:
		return
	var p := _target.global_position - Vector2(0, focus_height)
	# Zona morta.
	if p.x > _focus.x + dead_zone.x:
		_focus.x = p.x - dead_zone.x
	elif p.x < _focus.x - dead_zone.x:
		_focus.x = p.x + dead_zone.x
	var grounded := _target is CharacterBody2D and (_target as CharacterBody2D).is_on_floor()
	if grounded:
		_focus.y = p.y
	elif p.y > _focus.y + dead_zone.y:
		_focus.y = p.y - dead_zone.y
	elif p.y < _focus.y - dead_zone.y:
		_focus.y = p.y + dead_zone.y
	# Antecipação.
	var facing := 1.0
	if "facing" in _target:
		facing = float(_target.get("facing"))
	_look = lerpf(_look, facing * lookahead, 1.0 - exp(-lookahead_speed * delta))
	var goal := _focus + Vector2(_look, 0)
	_exact = _exact.lerp(goal, 1.0 - exp(-follow_speed * delta))
	_commit(delta)


func _commit(delta: float) -> void:
	var half := get_viewport_rect().size / zoom / 2.0
	var out := _exact
	for axis in 2:
		var lo := world_rect.position[axis] + half[axis]
		var hi := world_rect.end[axis] - half[axis]
		out[axis] = (lo + hi) / 2.0 if lo > hi else clampf(out[axis], lo, hi)
	_exact = out
	var offset_px := Vector2.ZERO
	if _shake_time > 0.0:
		_shake_time -= delta
		offset_px = Vector2(randi_range(-1, 1), randi_range(-1, 1)) * roundf(_shake_amount)
		if _shake_time <= 0.0:
			_shake_amount = 0.0
	global_position = out.round() + offset_px
