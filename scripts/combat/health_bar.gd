class_name HealthBar
extends Node2D
## Barra de HP em pixel, desenhada sobre a cabeça de quem tem um Health.
##
## O trecho perdido fica em âmbar por um instante e depois desce até o valor
## novo (o "rastro" de dano). Cores só de Palette.

## Caminho até o Health; por padrão, um irmão chamado "Health".
@export var health_path := NodePath("../Health")
@export_range(8, 128) var width := 28
@export_range(2, 8) var height := 3
## Esconde a barra com HP cheio (útil para inimigos comuns).
@export var hide_when_full := false
## Segundos antes de o rastro de dano começar a descer.
@export var trail_delay := 0.35
## Fração da barra que o rastro desce por segundo.
@export var trail_speed := 0.8

var _health: Health
var _shown := 1.0
var _trail := 1.0
var _trail_wait := 0.0


func _ready() -> void:
	_health = get_node_or_null(health_path) as Health
	if _health == null:
		push_warning("HealthBar sem Health em %s" % health_path)
		return
	_shown = _health.ratio()
	_trail = _shown
	_health.changed.connect(_on_changed)
	_health.died.connect(func() -> void: visible = false)
	_health.revived.connect(func() -> void: visible = true)
	_update_visibility()


func _process(delta: float) -> void:
	if _trail <= _shown:
		return
	if _trail_wait > 0.0:
		_trail_wait -= delta
		return
	_trail = maxf(_shown, _trail - trail_speed * delta)
	queue_redraw()


func _on_changed(current: int, maximum: int) -> void:
	var new_ratio := float(current) / float(maximum)
	if new_ratio < _shown:
		_trail_wait = trail_delay
	else:
		_trail = new_ratio
	_shown = new_ratio
	_update_visibility()
	queue_redraw()


func _update_visibility() -> void:
	if _health.is_dead():
		visible = false
	elif hide_when_full:
		visible = _shown < 1.0
	else:
		visible = true


func _draw() -> void:
	var left := -width / 2
	# Moldura de 1 px e fundo.
	draw_rect(Rect2(left - 1, -1, width + 2, height + 2), Palette.SOMBRA_PROFUNDA)
	draw_rect(Rect2(left, 0, width, height), Palette.AZUL_NOTURNO)
	var trail_px := roundi(_trail * width)
	var fill_px := roundi(_shown * width)
	if trail_px > fill_px:
		draw_rect(Rect2(left + fill_px, 0, trail_px - fill_px, height), Palette.AMBAR)
	if fill_px > 0:
		draw_rect(Rect2(left, 0, fill_px, height), Palette.VERMELHO_IMPERIAL)
		# Brilho na linha de cima.
		draw_rect(Rect2(left, 0, fill_px, 1), Palette.TERRACOTA)
