extends Node2D
## Vitrine do boss Vardan: percorre as animações do manifesto ao lado do Niketas
## (escala). ← → troca a animação, Espaço reinicia, V vira o lado, W liga a marcha
## (só nas animações de caminhada), F1–F4 seguem a vitrine.

const MARCH_SPEED := {&"walk": 14.0, &"walk_phase2": 20.0}
const LIMIT := Vector2(150.0, 600.0)

@onready var vardan: Node2D = $Vardan
@onready var sprite: SpriteAnimator = $Vardan/Sprite
@onready var info: Label = $HUD/Info

var _names: Array = []
var _index := 0
var _marching := false


func _ready() -> void:
	VisualSettings.showcase_hotkeys = true
	_names = sprite.animation_names()
	_index = maxi(_names.find(&"idle"), 0)
	sprite.facing_right = false
	_play()


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("cast_next"):
		_index = (_index + 1) % _names.size()
		_play()
	elif event.is_action_pressed("cast_prev"):
		_index = (_index - 1 + _names.size()) % _names.size()
		_play()
	elif event.is_action_pressed("cast_toggle_equipment"):
		sprite.play(_names[_index], true)
	elif event.is_action_pressed("cast_flip"):
		sprite.facing_right = not sprite.facing_right
	elif event.is_action_pressed("cast_toggle_walk"):
		_marching = not _marching
	else:
		return
	_update_info()


func _process(delta: float) -> void:
	var speed: float = MARCH_SPEED.get(sprite.current, 0.0)
	if _marching and speed > 0.0:
		vardan.position.x += speed * delta * (1.0 if sprite.facing_right else -1.0)
		if vardan.position.x < LIMIT.x or vardan.position.x > LIMIT.y:
			vardan.position.x = clampf(vardan.position.x, LIMIT.x, LIMIT.y)
			sprite.facing_right = not sprite.facing_right
	_update_info()


func _play() -> void:
	sprite.play(_names[_index], true)
	_update_info()


func _update_info() -> void:
	info.text = "VARDAN  %s  (%d/%d)  QUADRO %d/%d  %s%s\n← → ANIMAÇÃO   ESPAÇO REPETE   V VIRA   W MARCHA" % [
		String(sprite.current).to_upper(), _index + 1, _names.size(),
		sprite.frame_index + 1, sprite.frame_count(),
		"DIREITA" if sprite.facing_right else "ESQUERDA",
		"  MARCHANDO" if _marching else "",
	]
