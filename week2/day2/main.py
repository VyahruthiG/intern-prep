from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(title="Items API")


class ItemCreate(BaseModel):
    name: str = Field(min_length=1, max_length=50)
    price: float = Field(gt=0)
    in_stock: bool = True
    description: str | None = None


class Item(ItemCreate):
    id: int


items: list[Item] = []
next_id = 1


def find_index(item_id):
    for index, item in enumerate(items):
        if item.id == item_id:
            return index
    raise HTTPException(status_code=404, detail=f"Item {item_id} not found")


@app.post("/items", response_model=Item, status_code=201)
def create_item(data: ItemCreate):
    global next_id
    item = Item(id=next_id, **data.model_dump())
    next_id += 1
    items.append(item)
    return item


@app.get("/items", response_model=list[Item])
def list_items(in_stock: bool | None = None, max_price: float | None = None):
    result = items
    if in_stock is not None:
        result = [item for item in result if item.in_stock == in_stock]
    if max_price is not None:
        result = [item for item in result if item.price <= max_price]
    return result


@app.get("/items/{item_id}", response_model=Item)
def get_item(item_id: int):
    return items[find_index(item_id)]


@app.put("/items/{item_id}", response_model=Item)
def update_item(item_id: int, data: ItemCreate):
    index = find_index(item_id)
    updated = Item(id=item_id, **data.model_dump())
    items[index] = updated
    return updated


@app.delete("/items/{item_id}", status_code=204)
def delete_item(item_id: int):
    index = find_index(item_id)
    items.pop(index)