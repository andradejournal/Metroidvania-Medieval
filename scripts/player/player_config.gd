class_name PlayerConfig
extends Resource
## Todos os parâmetros do jogador num só arquivo editável
## (`data/player/niketas_config.tres`). Unidades: pixels internos (640x360),
## segundos e px/s. O editor F8 muda estes valores durante o jogo.

@export_group("Chão")
@export var walk_speed := 70.0
@export var run_speed := 145.0
@export var ground_acceleration := 1400.0
@export var ground_deceleration := 1800.0
## Duração do estado TURN (só visual: a resposta do controle é imediata).
@export_range(0.0, 0.4, 0.01) var turn_time := 0.12
@export var crouch_speed := 35.0

@export_group("Ar")
@export var air_acceleration := 850.0
## Fração da aceleração aérea usada para frear sem direção apertada (inércia).
@export_range(0.0, 1.0, 0.05) var air_drag_factor := 0.45
@export var jump_velocity := 320.0
@export var gravity := 950.0
@export var fall_gravity_multiplier := 1.45
@export var max_fall_speed := 480.0
@export_range(0.0, 0.3, 0.005) var coyote_time := 0.10
@export_range(0.0, 0.3, 0.005) var jump_buffer := 0.12
@export_range(0.0, 1.0, 0.05) var jump_cut_multiplier := 0.45
## Duração da preparação do pulo (o impulso já sai no primeiro quadro).
@export_range(0.0, 0.2, 0.005) var jump_start_time := 0.05
## |velocidade vertical| abaixo da qual o salto está no ápice.
@export var apex_threshold := 55.0

@export_group("Aterrissagem")
## Queda mais rápida que isto conta como aterrissagem pesada.
@export var hard_landing_speed := 400.0
@export_range(0.0, 0.3, 0.005) var soft_landing_time := 0.06
@export_range(0.0, 0.5, 0.005) var hard_landing_time := 0.16
## Multiplicador da velocidade horizontal durante a aterrissagem pesada.
@export_range(0.0, 1.0, 0.05) var hard_landing_speed_factor := 0.5

@export_group("Esquiva")
@export var dash_distance := 72.0
@export_range(0.05, 0.5, 0.005) var dash_duration := 0.18
@export_range(0.0, 2.0, 0.01) var dash_cooldown := 0.45
@export_range(0.0, 0.5, 0.005) var dash_invulnerability := 0.10

@export_group("Defesa")
@export_range(0.0, 0.5, 0.005) var parry_window := 0.12
## Quanto do dano frontal passa pela defesa.
@export_range(0.0, 1.0, 0.05) var block_damage_factor := 0.2
@export var block_pushback := 70.0
## Depois de um parry: janela em que os golpes causam dano extra.
@export_range(0.0, 2.0, 0.05) var counter_window := 0.6
@export var counter_damage_multiplier := 1.5
@export_range(0.0, 0.6, 0.01) var parry_recover_time := 0.22
@export_range(0.0, 120.0, 1.0) var parry_hitstop_ms := 70.0

@export_group("Combate")
## Ataque apertado até este tempo antes de poder sair ainda é aceito.
@export_range(0.0, 0.5, 0.01) var attack_buffer := 0.18
## Depois de um golpe terminar, tempo para o próximo continuar o combo.
@export_range(0.0, 1.0, 0.01) var combo_window := 0.25
@export var attacks: Array[AttackData] = []
@export var air_attack: AttackData

@export_group("Dano e vida")
@export var max_health := 100.0
@export_range(0.0, 1.0, 0.01) var hurt_time := 0.3
@export_range(0.0, 3.0, 0.05) var hurt_invulnerability := 0.8
@export_range(0.0, 5.0, 0.1) var death_time := 1.8
## Dano ao cair no abismo (volta ao último ponto seguro).
@export var abyss_damage := 15.0

@export_group("Escadas, bordas e interação")
@export var climb_speed := 60.0
@export_range(0.05, 1.0, 0.01) var ledge_climb_time := 0.32
@export_range(0.1, 2.0, 0.05) var kneel_time := 0.6
@export_range(0.5, 6.0, 0.1) var pray_time := 2.4
