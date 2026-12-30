# Scena menu (menu) — wygenerowana
# z JSON IR przez Game Builder (eksporter Tryb 0).
extends Control

func _on_choice_graj() -> void:
	get_tree().change_scene_to_file("res://scenes/poziom1.tscn")
