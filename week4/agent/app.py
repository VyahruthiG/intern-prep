import json
import os
import re
import threading
from uuid import uuid4

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict, Field
from pypdf.errors import PyPdfError

from agent import MAX_STEPS, SYSTEM_PROMPT, converse
from llm import MODEL, LLMError
from rag.ingest import ingest_pdf
from rag.store import DATA_DIR, get_document_info

load_dotenv()

UPLOAD_DIR = os.getenv("UPLOAD_DIR", os.path.join(DATA_DIR, "uploads"))
MAX_UPLOAD_MB = int(os.getenv("MAX_UPLOAD_MB", "20"))
MAX_BYTES = MAX_UPLOAD_MB * 1024 * 1024
ALLOWED_ORIGINS = [
    origin.strip()
    for origin in os.getenv(
        "ALLOWED_ORIGINS", "http://localhost:5173,http://localhost:8080"
    ).split(",")
    if origin.strip()
]
MAX_SESSIONS = 50
READ_SIZE = 1024 * 1024

app = FastAPI(title="Document Agent API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

sessions = {}
lock = threading.Lock()


class ChatRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    message: str = Field(min_length=1, max_length=2000)
    session_id: str | None = Field(default=None, max_length=64, pattern=r"^[A-Za-z0-9_-]+$")


class ToolCall(BaseModel):
    step: int
    tool: str
    input: dict
    result_preview: str


class ChatResponse(BaseModel):
    session_id: str
    answer: str
    tools_used: list[ToolCall]
    pages: list[int]
    steps: int
    hit_limit: bool


class UploadResponse(BaseModel):
    filename: str
    pages: int
    chunks: int


def safe_name(filename):
    name = os.path.basename(filename.replace("\\", "/"))
    name = re.sub(r"[^A-Za-z0-9._-]", "_", name)
    return (name.strip("._") or "document.pdf")[:80]


def new_session_messages():
    info = get_document_info()
    if info:
        note = (
            f"The user has uploaded one PDF document: {info['name']} "
            f"({info['pages']} pages). Use search_documents to read it."
        )
    else:
        note = (
            "No document has been uploaded yet. If the user asks about a document, "
            "tell them to upload a PDF first."
        )
    return [{"role": "system", "content": SYSTEM_PROMPT + "\n\n" + note}]


@app.get("/health")
def health():
    return {"status": "ok", "model": MODEL, "document": get_document_info()}


@app.post("/upload", response_model=UploadResponse, status_code=201)
def upload_pdf(file: UploadFile):
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Please upload a file whose name ends in .pdf")

    os.makedirs(UPLOAD_DIR, exist_ok=True)
    display_name = safe_name(file.filename)
    stored_name = f"{uuid4().hex}_{display_name}"
    path = os.path.join(UPLOAD_DIR, stored_name)

    try:
        size = 0
        first_bytes = b""
        with open(path, "wb") as destination:
            while True:
                chunk = file.file.read(READ_SIZE)
                if not chunk:
                    break
                if size == 0:
                    first_bytes = chunk[:5]
                size += len(chunk)
                if size > MAX_BYTES:
                    raise HTTPException(
                        status_code=413, detail=f"File is larger than {MAX_UPLOAD_MB} MB"
                    )
                destination.write(chunk)

        if first_bytes != b"%PDF-":
            raise HTTPException(status_code=400, detail="This file is not a real PDF")

        with lock:
            try:
                info = ingest_pdf(path, display_name)
            except ValueError as error:
                raise HTTPException(status_code=422, detail=str(error))
            except PyPdfError:
                raise HTTPException(
                    status_code=422,
                    detail="Could not read this PDF. It may be damaged or password protected.",
                )
            sessions.clear()
    except Exception:
        if os.path.exists(path):
            os.remove(path)
        raise

    for name in os.listdir(UPLOAD_DIR):
        if name != stored_name:
            os.remove(os.path.join(UPLOAD_DIR, name))

    print(f"[upload] {info['name']}: {info['pages']} pages, {info['chunks']} chunks")
    return UploadResponse(filename=info["name"], pages=info["pages"], chunks=info["chunks"])


@app.post("/chat", response_model=ChatResponse)
def chat_endpoint(request: ChatRequest):
    session_id = request.session_id or uuid4().hex

    with lock:
        if session_id not in sessions:
            if len(sessions) >= MAX_SESSIONS:
                del sessions[next(iter(sessions))]
            sessions[session_id] = new_session_messages()
        messages = sessions[session_id]

        print(f"\n[chat] session {session_id[:8]}: {request.message}")
        try:
            result = converse(messages, request.message, max_steps=MAX_STEPS)
        except LLMError as error:
            raise HTTPException(status_code=error.status_code, detail=str(error))

    tools_used = []
    for item in result["tools_used"]:
        try:
            tool_input = json.loads(item["input"]) if item["input"] else {}
        except json.JSONDecodeError:
            tool_input = {"raw": item["input"]}
        if not isinstance(tool_input, dict):
            tool_input = {"value": tool_input}
        tools_used.append(
            ToolCall(
                step=item["step"],
                tool=item["tool"],
                input=tool_input,
                result_preview=item["result"][:200],
            )
        )

    return ChatResponse(
        session_id=session_id,
        answer=result["answer"],
        tools_used=tools_used,
        pages=result["pages_retrieved"],
        steps=result["steps"],
        hit_limit=result["hit_limit"],
    )