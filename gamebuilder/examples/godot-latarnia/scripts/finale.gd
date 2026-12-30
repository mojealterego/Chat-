# Scena finale (cutscene) — wygenerowana
# z JSON IR przez Game Builder (eksporter Tryb 0).
extends Node2D

func _on_next() -> void:
	get_tree().change_scene_to_file("res://scenes/ending-swiatlo.tscn")
