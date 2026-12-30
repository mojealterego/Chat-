# Scena poziom1 (level) — wygenerowana
# z JSON IR przez Game Builder (eksporter Tryb 0).
extends Node2D

func _on_choice_drzwi() -> void:
	if not (GameState.klucz == true):
		return
	get_tree().change_scene_to_file("res://scenes/finale.tscn")

func _on_choice_wroc() -> void:
	if not (GameState.klucz == false):
		return
	get_tree().change_scene_to_file("res://scenes/poziom1.tscn")

func _on_choice_odpusc() -> void:
	get_tree().change_scene_to_file("res://scenes/ending-dom.tscn")
