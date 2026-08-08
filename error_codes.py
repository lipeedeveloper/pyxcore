ERROR_CODES = {
    "syntax": "E0001",
    "undefined_name": "E0101",
    "type_mismatch": "E0201",
    "invalid_assignment": "E0202",
    "unknown_field": "E0301",
    "unknown_variant": "E0302",
    "module_not_found": "E0401",
    "circular_import": "E0402",
    "runtime": "E9001",
}

def classify_error(message: str) -> str:
    low = message.lower()
    if "nome não definido" in low or "não definido" in low:
        return ERROR_CODES["undefined_name"]
    if "tipo inválido" in low or "esperado" in low or "incompatível" in low:
        return ERROR_CODES["type_mismatch"]
    if "atribuição" in low:
        return ERROR_CODES["invalid_assignment"]
    if "campo não existe" in low:
        return ERROR_CODES["unknown_field"]
    if "variante não existe" in low:
        return ERROR_CODES["unknown_variant"]
    if "módulo não encontrado" in low or "import não encontrado" in low:
        return ERROR_CODES["module_not_found"]
    if "import circular" in low:
        return ERROR_CODES["circular_import"]
    if "esperado" in low or "expressão esperada" in low:
        return ERROR_CODES["syntax"]
    return ERROR_CODES["runtime"]
