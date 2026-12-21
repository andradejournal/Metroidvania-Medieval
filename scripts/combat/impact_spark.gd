class_name ImpactSpark
extends Node2D
## Efeito de impacto pequeno, desenhado em pixels inteiros (sem partículas
## suaves). Três quadros em ~0,12 s. FLESH: golpe que acertou. BLOCK:
## lâmina contra escudo. PARRY: faísca metálica em cruz, mais clara.

enum Kind { FLESH, BLOCK, PARRY, GLINT }

const LIFETIME := 0.12

var kind := Kind.FLESH
var _age := 0.0


static func spawn(context: Node, at: Vector2, p_kind: Kind) -> void:
	var fx := ImpactSpark.new()
	fx.kind = p_kind
	fx.top_level = true
	fx.z_index = 20
	fx.global_position = at.round()
	var parent := context.get_tree().current_scene if context.get_tree().current_scene else context
	parent.add_child(fx)


func _process(delta: float) -> void:
	_age += delta
	if _age >= LIFETIME:
		queue_free()
		return
	queue_redraw()


func _draw() -> void:
	var f := int(_age / LIFETIME * 3.0)
	match kind:
		Kind.FLESH:
			var c := Palette.MARFIM if f == 0 else Palette.AMBAR
			var r := 3 + f * 2
			for d: Vector2 in [Vector2(1, 0), Vector2(-1, 0), Vector2(0.7, -0.7), Vector2(-0.7, 0.7)]:
				var a := (d * (r - 2)).round()
				var b := (d * r).round()
				draw_rect(Rect2(a, Vector2.ONE), c)
				draw_rect(Rect2(b, Vector2.ONE), Palette.VERMELHO_IMPERIAL if f == 2 else c)
		Kind.BLOCK, Kind.PARRY:
			var c := Palette.MARFIM if f < 2 else Palette.CINZA_ATMOSFERICO
			var r := (5 if kind == Kind.PARRY else 3) + f
			draw_rect(Rect2(-r, 0, r * 2 + 1, 1), c)
			draw_rect(Rect2(0, -r, 1, r * 2 + 1), c)
			if kind == Kind.PARRY and f < 2:
				draw_rect(Rect2(-1, -1, 3, 3), Palette.DOURADO_ANTIGO)
		Kind.GLINT:
			draw_rect(Rect2(-1, 0, 3, 1), Palette.MARFIM)
			draw_rect(Rect2(0, -1, 1, 3), Palette.MARFIM)
