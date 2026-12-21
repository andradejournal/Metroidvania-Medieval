class_name ItemData
extends Resource
## Definição de um item (não a posse dele: quantos o jogador tem fica no Inventory).
##
## Cada item é um .tres em res://data/items/ com o nome do arquivo igual ao `id`,
## para que o save guarde só o id e o Inventory reencontre o recurso.

enum Category {
	CONSUMABLE, ## Empilhável; usar gasta uma unidade (ervas, pão, água benta).
	RELIC,      ## Equipável em um dos encaixes de relíquia; efeito passivo.
	KEY,        ## Único; não se gasta nem se equipa (chaves, cartas, objetos de missão).
	WEAPON,     ## Encaixe de arma.
	ARMOR,      ## Encaixe de armadura.
}

const ITEMS_DIR := "res://data/items/"

## Identificador estável; igual ao nome do arquivo .tres.
@export var id: StringName
@export var display_name := ""
@export_multiline var description := ""
@export var category := Category.CONSUMABLE
## Ícone do item (ainda sem arte; a tela de inventário não existe nesta fase).
@export var icon: Texture2D
## Quantas unidades o jogador pode carregar. Só consumíveis passam de 1.
@export_range(1, 99) var max_stack := 1

@export_group("Consumível")
## HP restaurado ao usar. Com HP cheio o item não é gasto.
@export_range(0, 999) var heal_amount := 0

@export_group("Equipável")
## Bônus somados enquanto equipado, por atributo (ex.: &"attack", &"defense", &"max_hp").
@export var modifiers: Dictionary[StringName, int] = {}


func is_consumable() -> bool:
	return category == Category.CONSUMABLE


func is_equippable() -> bool:
	return category in [Category.RELIC, Category.WEAPON, Category.ARMOR]


## Limite real de pilha: só consumíveis empilham.
func stack_limit() -> int:
	return max_stack if is_consumable() else 1


## Carrega um item pelo id (null se não existir).
static func find(item_id: StringName) -> ItemData:
	var path := ITEMS_DIR + String(item_id) + ".tres"
	if not ResourceLoader.exists(path):
		return null
	return load(path) as ItemData
