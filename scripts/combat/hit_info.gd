class_name HitInfo
extends RefCounted
## Dados de um golpe no momento do contato (cópia feita pelo Hitbox).

enum Result { IGNORED, HIT, BLOCKED, PARRIED }

var damage := 0.0
## Força do empurrão: x sempre positivo (o receptor aplica o sentido), y para cima < 0.
var knockback := Vector2.ZERO
var hitstop_ms := 0.0
## Tremor de câmera em pixels (0 = sem tremor).
var shake := 0.0
## Golpes aparáveis podem sofrer parry.
var parryable := true
## Golpe pesado: quebra a guarda do alvo e o deixa desequilibrado (STAGGER).
var guard_break := false
## Posição global do atacante no momento do contato (decide o lado do golpe).
var source_position := Vector2.ZERO
## Ponto aproximado do contato, para o efeito de impacto.
var contact_point := Vector2.ZERO
var attacker: Node
var attack_name := ""


func duplicate_info() -> HitInfo:
	var h := HitInfo.new()
	h.damage = damage
	h.knockback = knockback
	h.hitstop_ms = hitstop_ms
	h.shake = shake
	h.parryable = parryable
	h.guard_break = guard_break
	h.source_position = source_position
	h.contact_point = contact_point
	h.attacker = attacker
	h.attack_name = attack_name
	return h


## Sentido horizontal do empurrão para quem está em `receiver_x`.
func push_direction(receiver_x: float) -> float:
	var d := signf(receiver_x - source_position.x)
	return d if d != 0.0 else 1.0
