shader_type canvas_item;
// Pisca a silhueta numa cor sólida quando o personagem leva um golpe.
// A cor vem de Palette (definida por HitReaction); o alfa e o modulate são preservados.

uniform vec4 flash_color : source_color = vec4(1.0);
uniform float flash : hint_range(0.0, 1.0) = 0.0;

void fragment() {
	vec4 c = texture(TEXTURE, UV) * COLOR;
	COLOR = vec4(mix(c.rgb, flash_color.rgb, flash), c.a);
}
