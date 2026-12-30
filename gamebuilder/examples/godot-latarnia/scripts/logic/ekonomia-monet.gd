# Węzeł logiki ekonomia-monet (economy) z JSON IR.
extends RefCounted
class_name Logic_ekonomia_monet

const COIN_VALUE = 1
const REVIVE_COST = 10

static func params() -> Dictionary:
	return {
		"coin_value": 1,
		"revive_cost": 10,
	}
