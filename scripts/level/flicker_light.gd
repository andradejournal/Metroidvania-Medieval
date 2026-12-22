class_name FlickerLight
extends PointLight2D
## Luz de vela que treme em degraus (sem interpolação lisa), a `fps` passos por segundo.
## A energia sorteia entre `base_energy` ± `amount`; a escala da textura acompanha de leve.
## Usada nas velas e candelas das catacumbas (gen_prologo_graybox.py / arte_catacumbas.py).

@export var base_energy := 1.0
@export var amount := 0.15
@export var fps := 8.0

var _t := 0.0
var _scale0 := 1.0
var _rng := RandomNumberGenerator.new()


func _ready() -> void:
	_scale0 = texture_scale
	_rng.seed = hash(get_path())
	_t = _rng.randf()


func _process(delta: float) -> void:
	_t += delta * fps
	if _t < 1.0:
		return
	_t -= 1.0
	var k := _rng.randf_range(-1.0, 1.0)
	energy = base_energy + amount * k
	texture_scale = _scale0 * (1.0 + 0.04 * k)
