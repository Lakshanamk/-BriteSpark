from typing import Protocol, List, Optional, Any, Dict

class SourceAdapter(Protocol):
    source_name: str

    async def get_by_id(self, item_id: str) -> Optional[Dict[str, Any]]:
        ...

    async def search(self, query: str) -> List[Dict[str, Any]]:
        ...

    async def check_health(self) -> Dict[str, Any]:
        ...
