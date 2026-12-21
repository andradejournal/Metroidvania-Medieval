class_name DebugTools
extends CanvasLayer
## Ferramentas de desenvolvimento da cena jogável.
##
## F1 painel · F2 colisões · F3 invencibilidade · F4 câmera lenta ·
## F5 reiniciar · F6 congelar · F7 avançar um quadro · F8 parâmetros ·
## F9 câmera livre (vitrine: A/D/↑/↓, roda do mouse, R).

@export var player_path: NodePath
@export var overlay_path: NodePath
@export var follow_camera_path: NodePath
@export var free_camera_path: NodePath

var _player: Player
var _overlay: CollisionOverlay
var _follow: FollowCamera
var _free: Camera2D
var _panel: Label
var _params: PanelContainer
var _flags: Label


func _ready() -> void:
	layer = 95
	process_mode = Node.PROCESS_MODE_ALWAYS
	VisualSettings.showcase_hotkeys = false
	_player = get_node_or_null(player_path) as Player
	_overlay = get_node_or_null(overlay_path) as CollisionOverlay
	_follow = get_node_or_null(follow_camera_path) as FollowCamera
	_free = get_node_or_null(free_camera_path) as Camera2D
	if _free:
		_free.process_mode = Node.PROCESS_MODE_DISABLED
	if _follow:
		_follow.make_current.call_deferred()
	_panel = _make_label(Vector2(462, 4), Vector2(176, 196))
	var bg := StyleBoxFlat.new()
	bg.bg_color = Color(Palette.SOMBRA_PROFUNDA, 0.7)
	bg.set_content_margin_all(3)
	_panel.add_theme_stylebox_override("normal", bg)
	_panel.visible = false
	_flags = _make_label(Vector2(100, 6), Vector2(360, 10))
	_build_params()


func _make_label(pos: Vector2, size: Vector2) -> Label:
	var l := Label.new()
	l.position = pos
	l.size = size
	l.add_theme_font_size_override("font_size", 8)
	l.add_theme_color_override("font_color", Palette.MARFIM)
	l.add_theme_color_override("font_shadow_color", Palette.SOMBRA_PROFUNDA)
	l.add_theme_constant_override("shadow_offset_x", 1)
	l.add_theme_constant_override("shadow_offset_y", 1)
	l.add_theme_constant_override("line_spacing", -2)
	add_child(l)
	return l


func _unhandled_input(event: InputEvent) -> void:
	if event.is_echo():
		return
	if event.is_action_pressed("debug_panel"):
		_panel.visible = not _panel.visible
	elif event.is_action_pressed("debug_collisions"):
		if _overlay:
			_overlay.shown = not _overlay.shown
	elif event.is_action_pressed("debug_invincible"):
		if _player:
			_player.debug_invincible = not _player.debug_invincible
	elif event.is_action_pressed("debug_slowmo"):
		GameTime.slow_motion = not GameTime.slow_motion
	elif event.is_action_pressed("debug_restart"):
		restart()
	elif event.is_action_pressed("debug_freeze"):
		GameTime.frozen = not GameTime.frozen
	elif event.is_action_pressed("debug_step"):
		GameTime.step_frame()
	elif event.is_action_pressed("debug_params"):
		_params.visible = not _params.visible
	elif event.is_action_pressed("debug_free_camera"):
		_toggle_free_camera()
	else:
		return
	get_viewport().set_input_as_handled()


func restart() -> void:
	GameTime.reset()
	get_tree().reload_current_scene()


func _toggle_free_camera() -> void:
	if _free == null or _follow == null:
		return
	var free_on := not _free.is_current()
	if free_on:
		_free.call(&"snap_to", _follow.global_position)
		_free.make_current()
		_free.process_mode = Node.PROCESS_MODE_INHERIT
	else:
		_follow.make_current()
		_free.process_mode = Node.PROCESS_MODE_DISABLED
	if _player:
		_player.input_enabled = not free_on


func _process(_delta: float) -> void:
	var flags: PackedStringArray = []
	if _player and _player.debug_invincible:
		flags.append("INVENCÍVEL")
	if GameTime.slow_motion:
		flags.append("CÂMERA LENTA")
	if GameTime.frozen:
		flags.append("CONGELADO (F7 avança)")
	if _free and _free.is_current():
		flags.append("CÂMERA LIVRE")
	_flags.text = "  ".join(flags)
	if _panel.visible and _player:
		_panel.text = _info()


func _info() -> String:
	var p := _player
	var a := p.sprite
	var lines: PackedStringArray = []
	lines.append("FPS %d" % Engine.get_frames_per_second())
	lines.append("Estado %s (%.2fs)" % [p.state.id, p.state_time])
	lines.append("Anim %s %d/%d%s" % [a.current, a.frame_index + 1, a.frame_count(),
		" PROVISORIA" if a.is_placeholder() else ""])
	lines.append("Vel x %+.0f  y %+.0f" % [p.velocity.x, p.velocity.y])
	lines.append("Pos %.1f, %.1f" % [p.global_position.x, p.global_position.y])
	lines.append("No chao %s  Parede %s" % [_yn(p.is_on_floor()), _yn(p.is_on_wall())])
	lines.append("Vida %.0f/%.0f" % [p.health, p.config.max_health])
	lines.append("Invul %s %.2f" % [_yn(p.is_invulnerable()), p.invulnerable_timer])
	lines.append("Coyote %.3f" % p.coyote_timer)
	lines.append("Buffer pulo %.3f  golpe %.3f" % [p._buffers[&"jump"], p._buffers[&"attack"]])
	lines.append("Recarga esquiva %.2f" % p.dash_cooldown_timer)
	lines.append("Combo %d (%.2f)  Contra %.2f" % [p.combo_step, p.combo_timer, p.counter_timer])
	lines.append("Hitbox %s  Hurtbox %s" % [_yn(p.hitbox.active), "agachada" if p.is_crouch_shape() else "em pe"])
	lines.append("Correr %s" % ("travado" if p.run_latched else _yn(p.run_held())))
	var enemy := get_tree().get_first_node_in_group(&"enemy")
	if enemy and enemy.has_method(&"state_name"):
		lines.append("Reanimado %s  vida %.0f" % [enemy.call(&"state_name"), enemy.get(&"health")])
	return "\n".join(lines)


func _yn(v: bool) -> String:
	return "sim" if v else "nao"


# --- Editor de parâmetros (F8) -------------------------------------------------

func _build_params() -> void:
	_params = PanelContainer.new()
	_params.position = Vector2(4, 22)
	_params.size = Vector2(250, 300)
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(Palette.SOMBRA_PROFUNDA, 0.92)
	sb.border_color = Color(Palette.MARFIM, 0.4)
	sb.set_border_width_all(1)
	sb.set_content_margin_all(4)
	_params.add_theme_stylebox_override("panel", sb)
	_params.visible = false
	add_child(_params)
	var outer := VBoxContainer.new()
	_params.add_child(outer)
	var head := HBoxContainer.new()
	outer.add_child(head)
	var title := Label.new()
	title.text = "Parâmetros (F8)"
	title.add_theme_font_size_override("font_size", 8)
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	head.add_child(title)
	var save := Button.new()
	save.text = "Salvar"
	save.focus_mode = Control.FOCUS_NONE
	save.add_theme_font_size_override("font_size", 8)
	save.pressed.connect(_save_config)
	head.add_child(save)
	var scroll := ScrollContainer.new()
	scroll.custom_minimum_size = Vector2(240, 276)
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	outer.add_child(scroll)
	var grid := GridContainer.new()
	grid.columns = 2
	grid.add_theme_constant_override("v_separation", 0)
	scroll.add_child(grid)
	if _player == null:
		return
	var cfg := _player.config
	for prop in cfg.get_property_list():
		if prop["type"] != TYPE_FLOAT or not (prop["usage"] & PROPERTY_USAGE_EDITOR):
			continue
		var name: String = prop["name"]
		var l := Label.new()
		l.text = name
		l.add_theme_font_size_override("font_size", 8)
		l.custom_minimum_size = Vector2(150, 0)
		grid.add_child(l)
		var spin := SpinBox.new()
		spin.min_value = -5000.0
		spin.max_value = 5000.0
		spin.step = 0.001 if absf(cfg.get(name)) < 5.0 else 1.0
		spin.value = cfg.get(name)
		spin.custom_minimum_size = Vector2(80, 0)
		spin.get_line_edit().add_theme_font_size_override("font_size", 8)
		spin.value_changed.connect(func(v: float) -> void: cfg.set(name, v))
		grid.add_child(spin)


func _save_config() -> void:
	var cfg := _player.config
	var path := cfg.resource_path
	# Exportado (web), res:// é somente leitura: salva em user://.
	if OS.has_feature("template"):
		path = "user://niketas_config.tres"
	var err := ResourceSaver.save(cfg, path)
	var hud := get_tree().get_first_node_in_group(&"hud")
	if hud:
		hud.show_toast("Salvo em %s" % path if err == OK else "Erro ao salvar (%d)" % err)
