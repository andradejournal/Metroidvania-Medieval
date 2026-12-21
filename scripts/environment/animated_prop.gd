@tool
class_name AnimatedProp
extends Sprite2D
## Elemento de cenário animado por folha horizontal (água, bandeiras, fogo).
## Roda no FPS próprio, independente da engine.

@export_range(1, 32) var frame_count := 4:
	set(v):
		frame_count = v
		hframes = maxi(1, v)
@export_range(1.0, 12.0, 1.0) var fps := 6.0
@export var random_start := false

var _time := 0.0


func _ready() -> void:
	centered = false
	hframes = maxi(1, frame_count)
	if random_start:
		_time = randf() * frame_count / fps


func _process(delta: float) -> void:
	if frame_count <= 1:
		return
	_time += delta
	frame = int(_time * fps) % frame_count
