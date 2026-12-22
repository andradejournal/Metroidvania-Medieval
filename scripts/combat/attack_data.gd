class_name AttackData
extends Resource
## Um golpe: fases independentes (preparação, ativo, recuperação) em segundos,
## dano, empurrão e área de acerto. A física não depende da animação: a
## animação só é sincronizada com a duração total.

@export var id := &"attack_01"
@export var display_name := "Corte horizontal"
@export var animation := &"attack_01"
@export_group("Fases (s)")
@export_range(0.0, 1.0, 0.005) var startup := 0.10
@export_range(0.0, 1.0, 0.005) var active := 0.07
@export_range(0.0, 1.5, 0.005) var recovery := 0.26
## Depois do fim da fase ativa, a partir de quando o próximo golpe do combo
## pode cancelar a recuperação.
@export_range(0.0, 1.0, 0.005) var cancel_delay := 0.06
@export_group("Efeito")
@export var damage := 10.0
## x: empurrão horizontal (px/s); y: impulso vertical (px/s, negativo = para cima).
@export var knockback := Vector2(110, -40)
@export_range(0.0, 120.0, 1.0) var hitstop_ms := 45.0
@export_range(0.0, 6.0, 0.5) var shake := 0.0
## Quebra a guarda do inimigo (desequilibra como um parry).
@export var guard_break := false
@export_group("Avanço")
## Velocidade do passo à frente durante a preparação e o ativo.
@export var advance_speed := 60.0
@export_range(0.0, 0.5, 0.005) var advance_time := 0.12
@export_group("Área")
## Retângulo de acerto relativo aos pés, para quem olha à direita.
@export var hitbox := Rect2(6, -50, 38, 22)


func total() -> float:
	return startup + active + recovery


func make_hit(attacker: Node, damage_mult := 1.0) -> HitInfo:
	var h := HitInfo.new()
	h.damage = damage * damage_mult
	h.knockback = knockback
	h.hitstop_ms = hitstop_ms
	h.shake = shake
	h.guard_break = guard_break
	h.attacker = attacker
	h.attack_name = display_name
	return h
