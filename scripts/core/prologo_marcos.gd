class_name PrologoMarcos
extends RefCounted
## Marcos narrativos do Prólogo (comboio, ponte, chave, portão): uma única fonte de verdade.
##
## Os marcos ficam no save do MetSys (`stored_objects`, a mesma tabela da vitória do chefe),
## então valem ao trocar de sala e entram no save quando o MetSys gravar em disco.
## Quem depende de um marco entra no grupo `marcos_prologo` e implementa
## `_on_marco(nome: StringName)`: é chamado quando um marco é marcado.
##
## Marcos usados (ver contexto/level_design/Metroidvania_Medieval_Prologo_Level_Design.md):
##   comboio_instruido — o porta-voz em P04 pediu o reconhecimento da estrada.
##   estrada/<sala>/<nó> — inimigo obrigatório do reconhecimento derrotado.
##   estrada_limpa    — todos os obrigatórios derrotados.
##   comboio_partiu   — Niketas voltou e o comboio seguiu para a V03.
##   ponte_bloqueada  — os almanasianos fecharam o portão da V03; a caverna V03→D01 abre.
##   chave_ponte      — Niketas pegou a chave que o Vardan carregava (D08).
##   portao_aberto    — o portão da V03 foi aberto com a chave.

const PREFIXO := "prologo/marco/"
const GRUPO := &"marcos_prologo"


static func _dados() -> Object:
	var metsys: Node = Engine.get_main_loop().root.get_node_or_null(^"MetSys") if Engine.get_main_loop() is SceneTree else null
	if metsys == null:
		return null
	if metsys.save_data == null:
		metsys.set_save_data()
	return metsys.save_data


static func tem(nome: StringName) -> bool:
	var d := _dados()
	return d != null and bool(d.stored_objects.get(StringName(PREFIXO + String(nome)), false))


## Marca uma vez; repetir não faz nada (nem avisa de novo).
static func marcar(nome: StringName) -> void:
	var d := _dados()
	var chave := StringName(PREFIXO + String(nome))
	if d == null or bool(d.stored_objects.get(chave, false)):
		return
	d.stored_objects[chave] = true
	var tree := Engine.get_main_loop() as SceneTree
	tree.call_group(GRUPO, &"_on_marco", nome)


## Só para testes e para o debug: apaga um marco.
static func desmarcar(nome: StringName) -> void:
	var d := _dados()
	if d != null:
		d.stored_objects.erase(StringName(PREFIXO + String(nome)))
