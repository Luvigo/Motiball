"""
Sistema de caché en memoria simple.
En esta fase no implementa expiración automática por TTL,
pero el parámetro está preparado para futuras implementaciones.
"""
from typing import Any, Optional


class InMemoryCache:
    """
    Caché simple en memoria usando un diccionario.
    
    NOTA: En esta fase, el TTL no se implementa automáticamente.
    El parámetro ttl_seconds está preparado para una futura implementación
    con expiración real de entradas.
    """
    
    def __init__(self):
        """Inicializa el caché vacío."""
        self._store: dict[str, Any] = {}
    
    def get(self, key: str) -> Optional[Any]:
        """
        Obtiene un valor del caché.
        
        Args:
            key: Clave del valor a obtener
            
        Returns:
            El valor almacenado o None si no existe
        """
        return self._store.get(key)
    
    def set(
        self,
        key: str,
        value: Any,
        ttl_seconds: Optional[int] = None
    ) -> None:
        """
        Almacena un valor en el caché.
        
        Args:
            key: Clave para almacenar el valor
            value: Valor a almacenar
            ttl_seconds: Tiempo de vida en segundos (no implementado aún)
            
        Note:
            El parámetro ttl_seconds está preparado para futuras implementaciones.
            Actualmente todas las entradas se almacenan sin expiración automática.
        """
        self._store[key] = value
    
    def clear(self) -> None:
        """
        Limpia todo el caché.
        Útil para tests o reinicio manual.
        """
        self._store.clear()
    
    def delete(self, key: str) -> bool:
        """
        Elimina una clave específica del caché.
        
        Args:
            key: Clave a eliminar
            
        Returns:
            True si la clave existía y fue eliminada, False en caso contrario
        """
        if key in self._store:
            del self._store[key]
            return True
        return False

