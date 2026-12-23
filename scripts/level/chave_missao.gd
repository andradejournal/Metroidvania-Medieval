class_name ChaveMissao
extends Area2D
## A chave do portão da ponte (V03), que o Vardan carrega. Item de missão único.
##
## - Antes da vitória sobre o chefe (`boss_object_id` no save do MetSys): não existe.
## - Na vitória (sinal `victory` da `BossArena`): cai no chão da arena, visível, com um brilho.
## - Voltando à sala depois da vitória sem tê-la pego: continua lá (não há softlock).
## - Tocada pelo jogador: marca `chave_ponte` (PrologoMarcos), Niketas fala, e some de vez.
## Derrotar o chefe não é o mesmo que pegar a chave. A posição do nó é o ponto do chão.

@export var marco: StringName = &"chave_ponte"
@export var boss_object_id: StringName = &"prologo/D08/B01"
@export var arena: NodePath
@export var textura: Texture2D
## Luz fraca sobre a chave (a arena é escura: CanvasModulate). Vazio = sem luz.
@export var luz: Texture2D
@export var fala: PackedStringArray = PackedStringArray(["A chave do portão. Preciso voltar à ponte."])

var disponivel := false
var _sprite: Sprite2D
var _t := 0.0


func _ready() -> void:
	collision_layer = 0
	collision_mask = 1 << 2      # jogador
	var forma := CollisionShape2D.new()
	var rect := RectangleShape2D.new()
	rect.size = Vector2(24, 32)
	forma.shape = rect
	forma.position = Vector2(0, -16)
	add_child(forma)
	_sprite = Sprite2D.new()
	_sprite.texture = textura
	_sprite.position = Vector2(0, -8)
	add_child(_sprite)
	if luz != null:
		var l := PointLight2D.new()
		l.texture = luz
		l.texture_scale = 0.5
		l.energy = 0.9
		l.color = Color(0.85, 0.9, 1.0)
		l.position = Vector2(0, -10)
		l.add_to_group(&"dynamic_lights")
		_sprite.add_child(l)
	body_entered.connect(_on_body_entered)
	if PrologoMarcos.tem(marco):
		queue_free()
		return
	var a := get_node_or_null(arena)
	if a != null and a.has_signal(&"victory"):
		a.victory.connect(_cair)
	_ativar(MetSys.is_object_id_stored(boss_object_id))


func _ativar(sim: bool) -> void:
	disponivel = sim
	visible = sim
	set_deferred(&"monitoring", sim)


## O chefe caiu: a chave cai de onde ele estava até o chão.
func _cair() -> void:
	_ativar(true)
	_sprite.position.y = -64
	var tw := create_tween()
	tw.tween_property(_sprite, ^"position:y", -8.0, 0.45).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)


func _process(delta: float) -> void:
	if not disponivel:
		return
	_t += delta
	# Brilho em degraus (sem gradiente liso): pisca o metal a cada 0,6 s.
	_sprite.modulate = Color(1.35, 1.3, 1.15) if fmod(_t, 1.2) < 0.15 else Color.WHITE


func _on_body_entered(body: Node2D) -> void:
	if not disponivel or not body.is_in_group(&"player"):
		return
	disponivel = false
	PrologoMarcos.marcar(marco)
	# Fora do sinal de colisão: a fala cria uma área nova (o Godot não deixa durante o flush).
	FalaEvento.falar.call_deferred("Niketas", fala)
	queue_free()
