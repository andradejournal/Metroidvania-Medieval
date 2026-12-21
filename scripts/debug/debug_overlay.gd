extends CanvasLayer
## Painel técnico (F2). Fica oculto por padrão: o protótipo não tem HUD.

@export var camera_path: NodePath

@onready var _label: Label = $Panel/Info
@onready var _panel: Control = $Panel
var _camera: ShowcaseCamera


func _ready() -> void:
	layer = 100
	_camera = get_node_or_null(camera_path) as ShowcaseCamera
	_panel.visible = VisualSettings.debug_visible
	VisualSettings.debug_toggled.connect(func(v: bool) -> void: _panel.visible = v)


func _process(_delta: float) -> void:
	if not _panel.visible:
		return
	var lines: PackedStringArray = []
	lines.append("FPS %d" % Engine.get_frames_per_second())
	lines.append("Interno %dx%d  Janela %dx%d" % [
		get_viewport().get_visible_rect().size.x, get_viewport().get_visible_rect().size.y,
		get_window().size.x, get_window().size.y,
	])
	if _camera:
		lines.append("Camera %d,%d  Zoom %sx" % [
			_camera.global_position.x, _camera.global_position.y, _camera.zoom_level(),
		])
		var s := _camera.current_sector()
		if s >= 0:
			lines.append("Setor %d %s" % [s + 1, _camera.sector_names[s]])
	lines.append("Periodo %s  Luzes %s" % [
		VisualSettings.TIME_NAMES[VisualSettings.time_of_day],
		"on" if VisualSettings.lighting_enabled else "off",
	])
	lines.append("Nos %d  Draw %d" % [
		Performance.get_monitor(Performance.OBJECT_NODE_COUNT),
		Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME),
	])
	_label.text = "\n".join(lines)
