extends SceneTree
func _initialize():
    var teste = load("res://Elenco/Teste.tscn").instantiate()
    root.add_child(teste)
    await process_frame
    var caminhos = {}
    for k in [KEY_SPACE,KEY_V,KEY_SPACE,KEY_V]:
        var entrada = InputEventKey.new()
        entrada.keycode = k
        entrada.pressed = true
        teste._unhandled_key_input(entrada)
        for sprite in teste.elenco:
            assert(sprite.texture.get_size() == Vector2(96,80))
            caminhos[sprite.texture.resource_path] = true
    assert(caminhos.size() == 40)
    for i in range(10):
        teste.foco = i
        teste.atualizar()
        assert(teste.elenco[i].visible and teste.elenco[i].scale == Vector2(3,3))
    for estado in [true,false]:
        teste.equipado = estado
        for lado in [true,false]:
            teste.inverso = lado
            teste.anterior = true
            teste.atualizar()
            for figura in teste.elenco:
                assert(figura.texture is AtlasTexture and figura.texture.get_size() == Vector2(96,80))
            teste.anterior = false
            teste.atualizar()
    print("OK: 40 texturas e 10 personagens em detalhe")
    quit()
