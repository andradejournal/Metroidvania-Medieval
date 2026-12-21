class_name PlayerState
extends RefCounted
## Estado da máquina de estados do jogador.
##
## Cada estado declara:
## - `id` e `animation` (manifesto em data/animations/niketas.json);
## - `allowed`: para quais estados pode ir (a máquina recusa o resto);
##   HURT e DEATH entram por `Player.receive_hit` quando `can_be_hurt()`;
## - `enter`/`exit`/`physics`: entrada, saída e controle de velocidade;
## - `uses_crouch_shape()` e `is_invulnerable()`: forma do corpo e da hurtbox.
## As condições de entrada ficam em quem chama `change_state` (geralmente os
## auxiliares `Player.try_ground_actions` e `Player.try_air_actions`).

var player: Player
var config: PlayerConfig
var id := &""
var animation := &""
var allowed: Array[StringName] = []


func _init(p_player: Player, p_id: StringName, p_animation: StringName, p_allowed: Array[StringName]) -> void:
	player = p_player
	config = p_player.config
	id = p_id
	animation = p_animation
	allowed = p_allowed


func enter(_previous: StringName) -> void:
	pass


func exit(_next: StringName) -> void:
	pass


func physics(_delta: float) -> void:
	pass


func uses_crouch_shape() -> bool:
	return false


func is_invulnerable() -> bool:
	return false


## Se golpes inimigos podem interromper este estado.
func can_be_hurt() -> bool:
	return true


## Tempo desde a entrada no estado (atalho).
func t() -> float:
	return player.state_time
