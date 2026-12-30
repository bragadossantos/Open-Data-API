import unicodedata


def normalizar(texto: str) -> str:
    """Minúsculas e sem acentos, para que "uige" encontre "Uíge"."""
    decomposto = unicodedata.normalize("NFD", texto)
    sem_acentos = "".join(c for c in decomposto if not unicodedata.combining(c))
    return " ".join(sem_acentos.casefold().split())
