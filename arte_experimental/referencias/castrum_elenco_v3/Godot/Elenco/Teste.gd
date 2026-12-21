extends Node2D

const NOMES = ["Niketas","Guillaume","Theodoros","Anselmo","Eirene","Rurik","Devotano","Kenosiano","Almanasiano","Reanimado"]
const ROTULOS = ["Niketas de Tessalônica","Guillaume de Rouen","Padre Theodoros","Frei Anselmo","Eirene de Rossano","Rurik","Devotano Penitente","Kenosiano Contemplativo","Almanasiano","Soldado Imperial Reanimado"]
const POS = [46,103,155,211,261,333,408,467,537,600]
var anterior := false
const V2 = preload("res://Elenco/Anterior.png")
var equipado := true
var inverso := false
var foco := -1
var elenco: Array[Sprite2D] = []
var legenda := Label.new()

func _ready():
    for nome in NOMES:
        var figura := Sprite2D.new()
        figura.name = nome
        figura.offset = Vector2(0,-40)
        figura.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
        add_child(figura)
        elenco.append(figura)
    legenda.position = Vector2(0,306)
    legenda.size = Vector2(640,50)
    legenda.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
    legenda.add_theme_font_size_override("font_size",12)
    legenda.add_theme_color_override("font_color",Color("ffe6bb"))
    legenda.add_theme_constant_override("outline_size",4)
    legenda.add_theme_color_override("font_outline_color",Color("100d1c"))
    add_child(legenda)
    atualizar()

func atualizar():
    for i in range(10):
        var figura := elenco[i]
        var lado := "D" if ((i < 6) != inverso) else "E"
        var estado := "equipado" if equipado else "livre"
        figura.texture = load("res://Elenco/%s/%s_%s_%s.png" % [NOMES[i],NOMES[i],estado,lado])
        if anterior:
            var recorte := AtlasTexture.new()
            recorte.atlas = V2
            var linha := (0 if equipado else 2) + (0 if lado == "D" else 1)
            recorte.region = Rect2(i * 96, linha * 80, 96, 80)
            figura.texture = recorte
        figura.visible = foco == -1 or foco == i
        figura.position = Vector2(POS[i] if foco == -1 else 320,288)
        figura.scale = Vector2.ONE if foco == -1 else Vector2(3,3)
    var titulo: String = "Castrum Sancti Michaelis" if foco == -1 else ROTULOS[foco]
    legenda.text = ("V2    " if anterior else "V3    ") + titulo + ("   •   Equipado" if equipado else "   •   Livre") + "\n← →  Personagem     Espaço  Equipamento     V  Virar     Esc  Elenco     C  Comparar"

func _unhandled_key_input(event: InputEvent):
    if not event.pressed or event.echo:
        return
    match event.keycode:
        KEY_RIGHT: foco = (foco + 1) % 10
        KEY_LEFT: foco = 9 if foco <= 0 else foco - 1
        KEY_ESCAPE: foco = -1
        KEY_SPACE: equipado = not equipado
        KEY_V: inverso = not inverso
        KEY_C: anterior = not anterior
        _: return
    atualizar()
