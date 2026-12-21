class_name Health
extends Node
## Pontos de vida de um personagem ou inimigo.
##
## Componente puro: não desenha nada nem conhece o dono. Quem quiser reagir
## (barra, piscar, morte) escuta os sinais. Valores inteiros, como nos
## metroidvanias clássicos.

signal changed(current: int, maximum: int)
signal damaged(amount: int)
signal healed(amount: int)
signal died
signal revived

@export_range(1, 999) var max_hp := 100:
	set(v):
		max_hp = maxi(1, v)
		current = mini(current, max_hp)
## Segundos de invulnerabilidade depois de cada golpe (0 = nenhuma).
@export_range(0.0, 3.0, 0.05) var invulnerability_time := 0.0

var current := 100
var _invulnerable_left := 0.0


func _ready() -> void:
	current = max_hp


func _process(delta: float) -> void:
	_invulnerable_left = maxf(0.0, _invulnerable_left - delta)


func is_dead() -> bool:
	return current <= 0


func is_invulnerable() -> bool:
	return _invulnerable_left > 0.0


func ratio() -> float:
	return float(current) / float(max_hp)


## Aplica dano e devolve quanto foi de fato tirado (0 se morto ou invulnerável).
func take_damage(amount: int) -> int:
	if amount <= 0 or is_dead() or is_invulnerable():
		return 0
	var dealt := mini(amount, current)
	current -= dealt
	_invulnerable_left = invulnerability_time
	damaged.emit(dealt)
	changed.emit(current, max_hp)
	if current == 0:
		died.emit()
	return dealt


## Cura sem passar do máximo. Não revive: use revive().
func heal(amount: int) -> int:
	if amount <= 0 or is_dead():
		return 0
	var gained := mini(amount, max_hp - current)
	if gained == 0:
		return 0
	current += gained
	healed.emit(gained)
	changed.emit(current, max_hp)
	return gained


## Volta à vida com HP cheio.
func revive() -> void:
	var was_dead := is_dead()
	current = max_hp
	_invulnerable_left = 0.0
	changed.emit(current, max_hp)
	if was_dead:
		revived.emit()
