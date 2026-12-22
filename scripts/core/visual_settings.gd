extends Node
## Autoload "VisualSettings": estado global do protótipo visual.
##
## Registra as ações de input (feito em código para manter o
## project.godot legível) e transmite os toggles F1–F4 / F11 por sinais.
## Nenhum outro script lê teclas de função diretamente.
##
## Na cena jogável (Beta 0.1) as teclas F1–F9 pertencem às ferramentas de
## debug (DebugTools): a cena desliga `showcase_hotkeys` e os toggles da
## vitrine (nomes, luz, hora) deixam de responder.

signal labels_toggled(visible: bool)
signal debug_toggled(visible: bool)
signal lighting_toggled(enabled: bool)
signal time_of_day_changed(time: int)

enum TimeOfDay { DAY, DUSK, NIGHT }

const TIME_NAMES := {
	TimeOfDay.DAY: "Dia",
	TimeOfDay.DUSK: "Entardecer",
	TimeOfDay.NIGHT: "Noite",
}

## Mapa ação -> teclas. Botões do mouse ficam em ACTION_MOUSE.
const ACTION_KEYS := {
	"cam_left": [KEY_A, KEY_LEFT],
	"cam_right": [KEY_D, KEY_RIGHT],
	"cam_up": [KEY_UP],
	"cam_down": [KEY_DOWN],
	"cam_reset": [KEY_R],
	"sector_1": [KEY_1, KEY_KP_1],
	"sector_2": [KEY_2, KEY_KP_2],
	"sector_3": [KEY_3, KEY_KP_3],
	"toggle_labels": [KEY_F1],
	"toggle_debug": [KEY_F2],
	"toggle_lighting": [KEY_F3],
	"cycle_time": [KEY_F4],
	"toggle_fullscreen": [KEY_F11],
	# Visualizador do elenco (cena provisória do cais)
	"cast_next": [KEY_RIGHT],
	"cast_prev": [KEY_LEFT],
	"cast_clear_focus": [KEY_ESCAPE],
	"cast_toggle_equipment": [KEY_SPACE],
	"cast_flip": [KEY_V],
	"cast_toggle_walk": [KEY_W],
	# Teste de HP (scenes/test/teste_hp.tscn)
	"hp_attack": [KEY_J],
	"hp_take_hit": [KEY_K],
	"hp_heal": [KEY_H],
	"hp_reset": [KEY_R],
	# Inventário no teste de HP
	"inv_toggle_gear": [KEY_E],
	# Jogador (Beta 0.1). Esquema A: WASD + Espaço/J/K/L/E.
	# Esquema B: setas + Z/X/C/V.
	"move_left": [KEY_A, KEY_LEFT],
	"move_right": [KEY_D, KEY_RIGHT],
	"move_up": [KEY_W, KEY_UP],
	"move_down": [KEY_S, KEY_DOWN],
	"jump": [KEY_SPACE, KEY_Z],
	"attack": [KEY_J, KEY_X],
	"dash": [KEY_K, KEY_C],
	"block": [KEY_L, KEY_V],
	"heavy": [KEY_U, KEY_B],
	"interact": [KEY_E],
	"run": [KEY_SHIFT],
	"run_toggle": [KEY_CAPSLOCK],
	# Ferramentas de debug da cena jogável.
	"debug_panel": [KEY_F1],
	"debug_collisions": [KEY_F2],
	"debug_invincible": [KEY_F3],
	"debug_slowmo": [KEY_F4],
	"debug_restart": [KEY_F5],
	"debug_freeze": [KEY_F6],
	"debug_step": [KEY_F7],
	"debug_params": [KEY_F8],
	"debug_free_camera": [KEY_F9],
	"debug_rooms": [KEY_F10],
}
## Gamepad (layout Xbox): ação -> botões.
const ACTION_JOY_BUTTONS := {
	"move_left": [JOY_BUTTON_DPAD_LEFT],
	"move_right": [JOY_BUTTON_DPAD_RIGHT],
	"move_up": [JOY_BUTTON_DPAD_UP],
	"move_down": [JOY_BUTTON_DPAD_DOWN],
	"jump": [JOY_BUTTON_A],
	"attack": [JOY_BUTTON_X],
	"dash": [JOY_BUTTON_B],
	"block": [JOY_BUTTON_RIGHT_SHOULDER, JOY_BUTTON_LEFT_SHOULDER],
	"interact": [JOY_BUTTON_Y],
	"debug_restart": [JOY_BUTTON_BACK],
}
## Gamepad: ação -> [eixo, sentido]. Gatilho direito segura a corrida.
const ACTION_JOY_AXES := {
	"move_left": [JOY_AXIS_LEFT_X, -1.0],
	"move_right": [JOY_AXIS_LEFT_X, 1.0],
	"move_up": [JOY_AXIS_LEFT_Y, -1.0],
	"move_down": [JOY_AXIS_LEFT_Y, 1.0],
	"run": [JOY_AXIS_TRIGGER_RIGHT, 1.0],
	"heavy": [JOY_AXIS_TRIGGER_LEFT, 1.0],
}
const JOY_DEADZONE := 0.35
const ACTION_MOUSE := {
	"zoom_in": MOUSE_BUTTON_WHEEL_UP,
	"zoom_out": MOUSE_BUTTON_WHEEL_DOWN,
}

var labels_visible := false
var debug_visible := false
var lighting_enabled := true
var time_of_day: int = TimeOfDay.DUSK
## Toggles F1–F4 da vitrine (nomes, debug, luz, hora). A cena jogável desliga.
var showcase_hotkeys := true


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	_register_inputs()


func _register_inputs() -> void:
	for action: String in ACTION_KEYS:
		if not InputMap.has_action(action):
			InputMap.add_action(action)
		for key: Key in ACTION_KEYS[action]:
			var ev := InputEventKey.new()
			ev.physical_keycode = key
			InputMap.action_add_event(action, ev)
	for action: String in ACTION_MOUSE:
		if not InputMap.has_action(action):
			InputMap.add_action(action)
		var mb := InputEventMouseButton.new()
		mb.button_index = ACTION_MOUSE[action]
		InputMap.action_add_event(action, mb)
	for action: String in ACTION_JOY_BUTTONS:
		for button: JoyButton in ACTION_JOY_BUTTONS[action]:
			var jb := InputEventJoypadButton.new()
			jb.button_index = button
			InputMap.action_add_event(action, jb)
	for action: String in ACTION_JOY_AXES:
		var spec: Array = ACTION_JOY_AXES[action]
		var jm := InputEventJoypadMotion.new()
		jm.axis = spec[0]
		jm.axis_value = spec[1]
		InputMap.action_add_event(action, jm)
		InputMap.action_set_deadzone(action, JOY_DEADZONE)


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("toggle_fullscreen"):
		_toggle_fullscreen()
		get_viewport().set_input_as_handled()
		return
	if not showcase_hotkeys:
		return
	if event.is_action_pressed("toggle_labels"):
		labels_visible = not labels_visible
		labels_toggled.emit(labels_visible)
	elif event.is_action_pressed("toggle_debug"):
		debug_visible = not debug_visible
		debug_toggled.emit(debug_visible)
	elif event.is_action_pressed("toggle_lighting"):
		lighting_enabled = not lighting_enabled
		lighting_toggled.emit(lighting_enabled)
	elif event.is_action_pressed("cycle_time"):
		time_of_day = (time_of_day + 1) % TimeOfDay.size()
		time_of_day_changed.emit(time_of_day)
	else:
		return
	get_viewport().set_input_as_handled()


func _toggle_fullscreen() -> void:
	var win := get_window()
	if win.mode == Window.MODE_FULLSCREEN or win.mode == Window.MODE_EXCLUSIVE_FULLSCREEN:
		win.mode = Window.MODE_WINDOWED
	else:
		win.mode = Window.MODE_FULLSCREEN
