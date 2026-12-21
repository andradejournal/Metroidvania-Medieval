class_name Hitbox
extends Area2D
## Área de ataque, independente do sprite. Só acerta enquanto ativa e
## apenas uma vez por alvo a cada ativação (cada golpe).
##
## Camadas: 7 = hitbox do jogador (procura a camada 6), 8 = hitbox de
## inimigos (procura a camada 5).

signal landed(result: int, target: Hurtbox, hit: HitInfo)

@export var team := Hurtbox.Team.PLAYER:
	set(v):
		team = v
		_apply_layers()

var active := false
var _template: HitInfo
var _already_hit: Dictionary = {}
var _shape: CollisionShape2D


func _ready() -> void:
	monitoring = true
	monitorable = false
	_apply_layers()
	for child in get_children():
		if child is CollisionShape2D:
			_shape = child


## Liga o golpe. `rect` é relativo ao dono, para quem olha à direita;
## `facing` (-1/1) espelha a área.
func activate(template: HitInfo, rect: Rect2, facing: int) -> void:
	_template = template
	_already_hit.clear()
	set_rect(rect, facing)
	active = true


func deactivate() -> void:
	active = false


func set_rect(rect: Rect2, facing: int) -> void:
	if _shape == null:
		return
	var shape := _shape.shape as RectangleShape2D
	if shape == null:
		shape = RectangleShape2D.new()
		_shape.shape = shape
	shape.size = rect.size
	var center := rect.get_center()
	_shape.position = Vector2(center.x * facing, center.y)


func _physics_process(_delta: float) -> void:
	if not active or _template == null:
		return
	for area in get_overlapping_areas():
		var target := area as Hurtbox
		if target == null or _already_hit.has(target) or target.team == team:
			continue
		_already_hit[target] = true
		var hit := _template.duplicate_info()
		hit.source_position = owner_position()
		hit.contact_point = (_shape.global_position + target.global_position) * 0.5
		var result: int = target.receive(hit)
		landed.emit(result, target, hit)


func owner_position() -> Vector2:
	var p := get_parent() as Node2D
	return p.global_position if p else global_position


func _apply_layers() -> void:
	collision_layer = 1 << (6 if team == Hurtbox.Team.PLAYER else 7)
	collision_mask = 1 << (5 if team == Hurtbox.Team.PLAYER else 4)
