class_name FrameCycler
extends Node2D
## Anima cenário simples: avança o `frame` de todos os Sprite2D filhos a `fps`
## quadros por segundo, todos em sincronia. Usado na água da frente da P01
## (agua_frente.png, 4 quadros em hframes). Sprites sem quadros extras ficam parados.
## `metadata/frame_offset` num Sprite2D o adianta esses quadros (estandartes da P03
## fora de compasso).

@export var fps := 6.0

var _t := 0.0


func _process(delta: float) -> void:
	_t += delta
	var n := int(_t * fps)
	for child in get_children():
		var s := child as Sprite2D
		if s != null and s.hframes * s.vframes > 1:
			s.frame = (n + int(s.get_meta("frame_offset", 0))) % (s.hframes * s.vframes)
