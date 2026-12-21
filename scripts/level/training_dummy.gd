class_name TrainingDummy
extends Node2D
## Boneco de treino: vida infinita, mostra o dano de cada golpe e
## balança 1 px (deslocamento, não deformação). A posição é o pé da base.

const TEXTURE := preload("res://assets/environment/cais_jogavel/boneco.png")

var _sprite: Sprite2D
var _shake := 0.0
var _total := 0.0


func _ready() -> void:
	_sprite = Sprite2D.new()
	_sprite.texture = TEXTURE
	_sprite.centered = false
	_sprite.offset = Vector2(-16, -60)
	add_child(_sprite)
	var hurt := Hurtbox.new()
	hurt.team = Hurtbox.Team.ENEMY
	var shape := CollisionShape2D.new()
	var rect := RectangleShape2D.new()
	rect.size = Vector2(20, 50)
	shape.shape = rect
	shape.position = Vector2(0, -32)
	hurt.add_child(shape)
	add_child(hurt)
	hurt.handler = _on_hit


func _on_hit(hit: HitInfo) -> int:
	_shake = 0.2
	_total += hit.damage
	FloatingNumber.spawn(self, global_position + Vector2(0, -64), hit.damage)
	return HitInfo.Result.HIT


func _process(delta: float) -> void:
	if _shake > 0.0:
		_shake -= delta
		_sprite.position.x = 1.0 if int(_shake * 30.0) % 2 == 0 else -1.0
	else:
		_sprite.position.x = 0.0
