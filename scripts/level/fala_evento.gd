class_name FalaEvento
extends RefCounted
## Abre uma fala de evento (sem NPC com quem interagir) na caixa de diálogo do HUD.
## Espera o jogador estar no chão e livre (fora de golpe, esquiva etc.) por até `espera_max`
## quadros; se não der, mostra a primeira fala como aviso rápido.


static func falar(speaker: String, falas: PackedStringArray, perto: Node2D = null, espera_max := 240) -> void:
	var tree := Engine.get_main_loop() as SceneTree
	var fala := Interactable.new()
	fala.enabled = false                  # não aparece como aviso de interação
	fala.speaker = speaker
	fala.lines = falas
	# Adiado: quem chama costuma estar dentro de um sinal de colisão (golpe, item), e o Godot não
	# deixa criar área nova durante o flush da física.
	tree.current_scene.add_child.call_deferred(fala)
	await tree.physics_frame
	for i in espera_max:
		var player := tree.get_first_node_in_group(&"player") as Player
		if player == null:
			return
		fala.global_position = perto.global_position if perto != null and is_instance_valid(perto) else player.global_position
		if player.is_on_floor():
			player.dialogue_target = fala
			if player.change_state(Player.INTERACT):
				return
		await tree.physics_frame
	var hud := tree.get_first_node_in_group(&"hud")
	if hud != null and hud.has_method(&"show_toast") and not falas.is_empty():
		hud.show_toast(falas[0])
