from pydantic import BaseModel, ConfigDict, Field


class NoteCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    title: str = Field(min_length=1, max_length=100)
    content: str = Field(default="", max_length=5000)


class Note(NoteCreate):
    id: int
    created_at: str
    updated_at: str