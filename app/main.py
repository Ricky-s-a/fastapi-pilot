import os
import secrets
from itertools import count

from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field

app = FastAPI(title="FastAPI Pilot", version="0.1.0")

# Pilot-only default. Override with FASTAPI_PILOT_TOKEN in any real deployment.
PILOT_TOKEN = os.getenv("FASTAPI_PILOT_TOKEN", "pilot-token")

bearer_scheme = HTTPBearer(auto_error=False)


class ItemCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    description: str | None = Field(default=None, max_length=500)
    price: float = Field(ge=0)


class Item(ItemCreate):
    id: int


_items: dict[int, Item] = {}
_ids = count(1)


def require_token(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
) -> None:
    if credentials is None or not secrets.compare_digest(
        credentials.credentials, PILOT_TOKEN
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing Bearer token",
            headers={"WWW-Authenticate": "Bearer"},
        )


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post(
    "/items",
    response_model=Item,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_token)],
)
def create_item(payload: ItemCreate) -> Item:
    item = Item(id=next(_ids), **payload.model_dump())
    _items[item.id] = item
    return item


@app.get(
    "/items",
    response_model=list[Item],
    dependencies=[Depends(require_token)],
)
def list_items() -> list[Item]:
    return list(_items.values())


@app.get(
    "/items/{item_id}",
    response_model=Item,
    dependencies=[Depends(require_token)],
)
def get_item(item_id: int) -> Item:
    item = _items.get(item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Item not found")
    return item
