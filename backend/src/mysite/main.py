import os

from bson import ObjectId
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
from pydantic import BaseModel

MONGO_URL = os.getenv(
    "MONGO_URL",
    "mongodb://root:example@mongodb:27017/?authSource=admin",
)
MONGO_DB = os.getenv("MONGO_DB", "mysite")

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

client = AsyncIOMotorClient(MONGO_URL)
todos = client[MONGO_DB]["todos"]


class TodoIn(BaseModel):
    text: str


def serialize(doc: dict) -> dict:
    return {"id": str(doc["_id"]), "text": doc["text"]}


@app.get("/todos")
async def list_todos() -> list[dict]:
    return [serialize(doc) async for doc in todos.find()]


@app.post("/todos")
async def add_todo(todo: TodoIn) -> dict:
    result = await todos.insert_one({"text": todo.text})
    doc = await todos.find_one({"_id": result.inserted_id})
    return serialize(doc)


@app.delete("/todos/{todo_id}")
async def delete_todo(todo_id: str) -> dict:
    if not ObjectId.is_valid(todo_id):
        raise HTTPException(status_code=400, detail="Invalid id")
    result = await todos.delete_one({"_id": ObjectId(todo_id)})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Todo not found")
    return {"id": todo_id}
