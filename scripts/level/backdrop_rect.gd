class_name BackdropRect
extends Node2D
## Retângulo chapado atrás do cenário (o fundo da cisterna, por exemplo).
## Não é arte final: só a cor da paleta mestre.

@export var rect := Rect2(0, 0, 640, 360)
@export var color: Color = Palette.SOMBRA_PROFUNDA


func _draw() -> void:
	draw_rect(rect, color)
