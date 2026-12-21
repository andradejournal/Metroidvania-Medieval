class_name TimeOfDayModulate
extends CanvasModulate
## Tonalidade global do cenário (F4) e liga/desliga das luzes dinâmicas (F3).
##
## Toda Light2D que deve reagir aos toggles precisa estar no grupo
## "dynamic_lights". Luzes no grupo "night_lights" (braseiros, tochas)
## ficam mais fortes à noite e mais fracas de dia.

const LIGHT_GROUP := &"dynamic_lights"
const NIGHT_GROUP := &"night_lights"

## Cores de modulação por período, derivadas da paleta mestre.
@export var day_color := Color("#E8E2D4")
@export var dusk_color := Color("#D9B48C")
@export var night_color := Color("#4A5A78")
## Multiplicador de energia das luzes de fogo: [dia, entardecer, noite].
@export var fire_energy: Array[float] = [0.35, 0.8, 1.25]
@export var transition_time := 1.2

var _tween: Tween


func _ready() -> void:
	VisualSettings.time_of_day_changed.connect(_on_time_changed)
	VisualSettings.lighting_toggled.connect(_on_lighting_toggled)
	color = _color_for(VisualSettings.time_of_day)
	_apply_fire_energy(VisualSettings.time_of_day, 0.0)
	_on_lighting_toggled(VisualSettings.lighting_enabled)


func _color_for(t: int) -> Color:
	if t == VisualSettings.TimeOfDay.DAY:
		return day_color
	if t == VisualSettings.TimeOfDay.NIGHT:
		return night_color
	return dusk_color


func _on_time_changed(t: int) -> void:
	if _tween and _tween.is_valid():
		_tween.kill()
	_tween = create_tween().set_parallel()
	_tween.tween_property(self, "color", _color_for(t), transition_time)
	_apply_fire_energy(t, transition_time)


func _apply_fire_energy(t: int, duration: float) -> void:
	for light: Node in get_tree().get_nodes_in_group(NIGHT_GROUP):
		if not light is Light2D:
			continue
		if not light.has_meta("base_energy"):
			light.set_meta("base_energy", light.energy)
		var target: float = light.get_meta("base_energy") * fire_energy[t]
		if duration <= 0.0 or _tween == null:
			light.energy = target
		else:
			_tween.tween_property(light, "energy", target, duration)


## F3 desliga luzes dinâmicas; a modulação global permanece para que a
## leitura de cor do período continue avaliável sem as luzes.
func _on_lighting_toggled(enabled: bool) -> void:
	for light: Node in get_tree().get_nodes_in_group(LIGHT_GROUP):
		if light is Light2D:
			light.enabled = enabled
