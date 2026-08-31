from __future__ import annotations


def validate_daily_phrases(phrase_1: str, phrase_2: str) -> list[str]:
    errors: list[str] = []
    if not phrase_1 or not phrase_1.strip():
        errors.append("A primeira frase de atualização é obrigatória.")
    if not phrase_2 or not phrase_2.strip():
        errors.append("A segunda frase de atualização é obrigatória.")
    return errors


def validate_pdf_upload(data: bytes, max_mb: int = 15) -> list[str]:
    errors: list[str] = []
    if not data:
        errors.append("O arquivo está vazio.")
        return errors
    if len(data) > max_mb * 1024 * 1024:
        errors.append(f"O PDF ultrapassa o limite de {max_mb} MB.")
    if not data.startswith(b"%PDF"):
        errors.append("O arquivo enviado não possui assinatura válida de PDF.")
    return errors
