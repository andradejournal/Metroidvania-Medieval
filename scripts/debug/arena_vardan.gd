extends Node2D
## Arena de teste do boss Vardan: barra de vida do chefe e avisos de fase.

@onready var vardan: VardanAI = $Vardan
@onready var barra: CanvasLayer = $BarraBoss
@onready var titulo: Label = $BarraBoss/Nome


func _ready() -> void:
	barra.visible = false
	vardan.awakened.connect(func() -> void: barra.visible = true)
	vardan.phase_changed.connect(func(_p: int) -> void:
		titulo.text = "VARDAN, O SENTINELA MORTO  (II)")
	vardan.defeated.connect(func() -> void:
		titulo.text = "VARDAN TOMBOU"
		_toast("O sentinela tombou"))
	vardan.vitals.changed.connect(func(current: int, maximum: int) -> void:
		if current == maximum and vardan.state == VardanAI.State.DORMANT:
			barra.visible = false
			titulo.text = "VARDAN, O SENTINELA MORTO")


func _toast(text: String) -> void:
	var hud := get_tree().get_first_node_in_group(&"hud")
	if hud != null and hud.has_method(&"show_toast"):
		hud.show_toast(text)
