extends SceneTree
## Vídeo do Cais provisório usando as ações da própria cena (CastViewer):
## grupo, caminhada (W), golpe (J), equipado/livre (Espaço), virar (V) e foco um a um (←/→).
##   godot --display-driver x11 --path . --write-movie saida.avi --fixed-fps 30 -s res://scripts/debug/anim_reel.gd

const SCENE := "res://scenes/environments/cais_provisorio.tscn"

var _v: CastViewer
var _steps: Array = []  # [segundos, Callable]
var _i := 0
var _t := 0.0


func _initialize() -> void:
	var scene := (load(SCENE) as PackedScene).instantiate()
	root.add_child(scene)
	current_scene = scene
	_v = scene as CastViewer
	_build()
	_run_step()


func _build() -> void:
	var n := _v.get_node(_v.cast_path).get_child_count()
	_steps.append([2.0, func(): pass])
	_steps.append([3.0, func(): _v.walking = true])
	_steps.append([1.5, func(): _v.walking = false])
	_steps.append([1.4, func(): _attack_all()])
	_steps.append([1.4, func(): _attack_all()])
	_steps.append([2.0, func(): _v.equipped = false])
	_steps.append([1.5, func(): _v.equipped = true])
	_steps.append([2.0, func(): _v.flipped = true])
	_steps.append([2.0, func(): _v.flipped = false])
	for k in n:
		_steps.append([1.5, func(): _v.focus = k])
		_steps.append([2.5, func(): _v.walking = true])
		_steps.append([0.4, func(): _v.walking = false])
		_steps.append([1.4, func(): _attack_all()])
		_steps.append([1.5, func(): _v.equipped = false])
		_steps.append([0.1, func(): _v.equipped = true])
	_steps.append([1.5, func(): _v.focus = -1])


func _attack_all() -> void:
	for m in _v.get_node(_v.cast_path).get_children():
		if m is PixelCharacter and m.visible:
			m.play_attack()


func _run_step() -> void:
	(_steps[_i][1] as Callable).call()


func _process(delta: float) -> bool:
	_t += delta
	if _t >= _steps[_i][0]:
		_t = 0.0
		_i += 1
		if _i >= _steps.size():
			quit()
			return false
		_run_step()
	return false
