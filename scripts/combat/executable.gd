class_name Executable
extends Node
## Componente de execução: qualquer inimigo que anexar este nó pode sofrer
## o golpe de misericórdia do jogador.
##
## O dono (o nó pai, um Node2D) diz quando está vulnerável pelo Callable
## `is_vulnerable` (por exemplo, "estou em STAGGER") e reage aos sinais:
## - `began`: o jogador começou a execução (prender o inimigo no lugar);
## - `released`: o jogador cancelou antes do golpe (soltar o inimigo);
## - `struck`: o golpe caiu (morrer, soltar efeitos).
## O Player procura os componentes pelo grupo `executable`.

signal began(executor: Node2D)
signal released
signal struck(executor: Node2D)

## func() -> bool. Sem ele, o dono nunca pode ser executado.
var is_vulnerable: Callable


func _ready() -> void:
	add_to_group(&"executable")


## O inimigo dono do componente.
func body() -> Node2D:
	return get_parent() as Node2D


func can_be_executed() -> bool:
	return is_vulnerable.is_valid() and bool(is_vulnerable.call())


func begin(executor: Node2D) -> void:
	began.emit(executor)


func release() -> void:
	released.emit()


func strike(executor: Node2D) -> void:
	struck.emit(executor)
