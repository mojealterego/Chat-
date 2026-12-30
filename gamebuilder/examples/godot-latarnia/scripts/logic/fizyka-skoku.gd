# Węzeł logiki fizyka-skoku (physics) z JSON IR.
extends RefCounted
class_name Logic_fizyka_skoku

const GRAVITY = 980
const JUMP_VELOCITY = 420

static func params() -> Dictionary:
	return {
		"gravity": 980,
		"jump_velocity": 420,
	}
