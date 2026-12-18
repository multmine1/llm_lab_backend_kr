from fastapi import APIRouter, HTTPException
from app.database import get_arango_db
from app.models import Dataset

router = APIRouter(prefix="/datasets", tags=["Datasets"])


@router.post("", status_code=201)
def create_dataset(data: Dataset):
    collection = get_arango_db().collection("datasets")
    result = collection.insert(data.model_dump())
    return {"_key": result["_key"]}


@router.get("/{key}")
def read_dataset(key: str):
    doc = get_arango_db().collection("datasets").get(key)
    if doc is None:
        raise HTTPException(status_code=404, detail="Датасет не найден")
    return {"_key": doc["_key"], "name": doc["name"], "rows": doc["rows"]}