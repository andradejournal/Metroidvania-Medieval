extends Node
## Autoload "GameTime": controla o fluxo do tempo da simulação.
##
## - Hitstop: zera Engine.time_scale por alguns milissegundos de tempo real.
##   A física continua a 60 Hz, mas com delta 0, então nada se move nem conta.
## - Câmera lenta (F4): time_scale 0.25.
## - Congelar (F6) pausa a árvore; avançar (F7) solta um único quadro de física.
## Os nós de debug e HUD usam PROCESS_MODE_ALWAYS para continuar respondendo.

signal frozen_changed(frozen: bool)

const SLOW_MOTION_SCALE := 0.25

var slow_motion := false:
	set(v):
		slow_motion = v
		_apply()
var frozen := false:
	set(v):
		frozen = v
		get_tree().paused = v
		frozen_changed.emit(v)

var _hitstop_until_usec := 0


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS


func _process(_delta: float) -> void:
	_apply()


## Para a simulação por `ms` milissegundos de tempo real (impacto de golpe).
func hitstop(ms: float) -> void:
	if ms <= 0.0:
		return
	var until := Time.get_ticks_usec() + int(ms * 1000.0)
	_hitstop_until_usec = maxi(_hitstop_until_usec, until)
	_apply()


func in_hitstop() -> bool:
	return Time.get_ticks_usec() < _hitstop_until_usec


## Com a simulação congelada, roda exatamente um quadro de física.
func step_frame() -> void:
	if not frozen:
		frozen = true
		return
	get_tree().paused = false
	await get_tree().physics_frame
	await get_tree().physics_frame
	get_tree().paused = true


## Volta ao tempo normal (usado ao reiniciar a cena).
func reset() -> void:
	_hitstop_until_usec = 0
	slow_motion = false
	frozen = false


func _apply() -> void:
	if in_hitstop():
		Engine.time_scale = 0.0
	else:
		Engine.time_scale = SLOW_MOTION_SCALE if slow_motion else 1.0
