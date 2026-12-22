class_name SpriteAnimator
extends Sprite2D
## Toca animações quadro a quadro descritas num manifesto JSON.
##
## Para cada animação procura a folha `sheet_pattern` (_d/_e). Se a folha não
## existir, mostra a pose estática indicada em `placeholder` e marca a
## animação como PROVISÓRIA (o contador de quadros continua, para o debug).
## Nunca deforma, interpola ou espelha a imagem: virar de lado troca a folha.
## O tempo da animação é independente da física (só usa o delta do quadro).

@export_file("*.json") var manifest_path := ""
@export var autoplay: StringName = &""

var current := &""
var frame_index := 0
var facing_right := true:
	set(v):
		if facing_right != v:
			facing_right = v
			_apply()

var _anims: Dictionary = {}
var _pivot := Vector2(48, 79)
var _time := 0.0
## Progresso 0..1 imposto por um estado (golpes); -1 = usar o relógio.
var _progress := -1.0


func _ready() -> void:
	centered = false
	_load_manifest()
	offset = -Vector2(_pivot.x, _pivot.y + 1)
	if autoplay != &"":
		play(autoplay)


func _load_manifest() -> void:
	var text := FileAccess.get_file_as_string(manifest_path)
	var data: Variant = JSON.parse_string(text)
	if typeof(data) != TYPE_DICTIONARY:
		push_error("SpriteAnimator: manifesto inválido: %s" % manifest_path)
		return
	_pivot = Vector2(data["pivot"][0], data["pivot"][1])
	var placeholders: Dictionary = data["placeholders"]
	var pattern: String = data["sheet_pattern"]
	for anim_name: String in data["animations"]:
		var spec: Dictionary = data["animations"][anim_name]
		var entry := {
			"frames": int(spec["frames"]),
			"fps": float(spec["fps"]),
			"loop": bool(spec["loop"]),
			"placeholder": true,
		}
		var right := pattern.replace("{anim}", anim_name).replace("{dir}", "d")
		var left := pattern.replace("{anim}", anim_name).replace("{dir}", "e")
		if ResourceLoader.exists(right) and ResourceLoader.exists(left):
			entry["right"] = load(right)
			entry["left"] = load(left)
			entry["placeholder"] = false
		else:
			var pair: Array = placeholders[spec.get("placeholder", "equipado")]
			entry["right"] = load(pair[0])
			entry["left"] = load(pair[1])
		_anims[StringName(anim_name)] = entry


## Inimigos sem folha própria (perseguição, dor, queda) usam a pose mais próxima.
const ANIM_FALLBACK := {&"chase": &"walk", &"hurt": &"idle", &"stagger": &"idle", &"death": &"idle"}


func play(anim: StringName, restart := false) -> void:
	if not _anims.has(anim) and ANIM_FALLBACK.has(anim) and _anims.has(ANIM_FALLBACK[anim]):
		anim = ANIM_FALLBACK[anim]
	if not _anims.has(anim):
		push_warning("SpriteAnimator: animação ausente no manifesto: %s" % anim)
		return
	if anim == current and not restart:
		return
	current = anim
	_time = 0.0
	_progress = -1.0
	frame_index = 0
	_apply()


## Sincroniza um quadro com a duração de um estado (0..1). Usado pelos golpes,
## cujas fases são medidas em segundos pela física.
func set_progress(p: float) -> void:
	_progress = clampf(p, 0.0, 0.9999)


func _process(delta: float) -> void:
	if current == &"":
		return
	var e: Dictionary = _anims[current]
	var n: int = e["frames"]
	var idx: int
	if _progress >= 0.0:
		idx = int(_progress * n)
	else:
		_time += delta
		idx = int(_time * e["fps"])
		idx = idx % n if e["loop"] else mini(idx, n - 1)
	if idx != frame_index:
		frame_index = idx
		_apply()


func _apply() -> void:
	if current == &"" or not _anims.has(current):
		return
	var e: Dictionary = _anims[current]
	texture = e["right"] if facing_right else e["left"]
	if e["placeholder"]:
		hframes = 1
		frame = 0
	else:
		hframes = e["frames"]
		frame = clampi(frame_index, 0, e["frames"] - 1)


func frame_count() -> int:
	return _anims[current]["frames"] if _anims.has(current) else 0


func is_placeholder() -> bool:
	return _anims.has(current) and _anims[current]["placeholder"]


func animation_names() -> Array:
	return _anims.keys()
