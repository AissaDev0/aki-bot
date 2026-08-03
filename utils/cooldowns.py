"""
Gestor de cooldowns simple para Ruki.
Usa un diccionario en memoria con timestamps.
"""

import time


class CooldownManager:
    """Controla los cooldowns por clave (e.g. user_id:command)."""

    def __init__(self):
        self._cooldowns: dict[str, float] = {}

    def check(self, key: str, cooldown_seconds: int) -> tuple[bool, float]:
        """
        Verifica si una acción está permitida.

        Args:
            key: Clave única, e.g. f'{user_id}:{command}'
            cooldown_seconds: Duración del cooldown en segundos.

        Returns:
            (is_allowed, remaining_seconds)
            - is_allowed: True si puede ejecutar la acción.
            - remaining_seconds: Segundos restantes si no puede (0.0 si puede).
        """
        now = time.time()
        last_used = self._cooldowns.get(key, 0.0)
        elapsed = now - last_used

        if elapsed >= cooldown_seconds:
            self._cooldowns[key] = now
            return True, 0.0

        remaining = cooldown_seconds - elapsed
        return False, round(remaining, 1)

    def reset(self, key: str) -> None:
        """Elimina el cooldown para una clave específica."""
        self._cooldowns.pop(key, None)
