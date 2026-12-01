import os, json, base64
from typing import Literal
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
from google import genai
from google.genai import types

load_dotenv()
app = FastAPI(title="EduMate AI API")
origins = [os.getenv("FRONTEND_ORIGIN", "http://localhost:3000")]
origins += [x.strip() for x in os.getenv("FRONTEND_ORIGINS", "").split(",") if x.strip()]
app.add_middleware(CORSMiddleware, allow_origins=origins, allow_credentials=False,
                   allow_methods=["GET","POST","OPTIONS"], allow_headers=["Content-Type"])

MODELS = {
 "Gemini 3.5 Flash-Lite (Recommended)": "gemini-3.5-flash-lite",
 "Gemini 3.8 Flash": "gemini-3.8-flash",
 "Gemini 4 Hydrogen": "gemini-4-hydrogen",
 "Gemini 3.6 Flash": "gemini-3.6-flash",
}
CLASSES = ["Class 6","Class 7","Class 8","Class 9","Class 10","Class 11","Class 12","Ungraded","Pre-graduated"]
SUBJECTS = ["All Subjects","Mathematics","Physics","Chemistry","Biology","Computer Science","Artificial Intelligence","Robotics","English","Hindi","History","Geography","Civics","Economics","General Knowledge","Reasoning"]
MODES = {
 "Standard":"Give balanced, clear explanations.",
 "Smart Reasoning":"Explain the reasoning in logical steps.",
 "Maths Genius":"For mathematics, show formulas and calculations step by step.",
 "Research":"Give a structured, detailed explanation with useful examples."
}
class Message(BaseModel):
 role: Literal["user","assistant"]
 content: str = Field(max_length=10000)
 image_data: str | None = None
 image_mime_type: str | None = None
class ChatRequest(BaseModel):
 messages: list[Message] = Field(min_length=1,max_length=30)
 student_class: str = "Class 9"
 subject: str = "All Subjects"
 mode: str = "Standard"
 model: str = "gemini-3.5-flash-lite"
 max_output_tokens: int = Field(default=1000,ge=100,le=4000)
 temperature: float = Field(default=.7,ge=0,le=1)

def contents_for(messages):
 out=[]
 for m in messages:
  parts=[]
  if m.content.strip(): parts.append(types.Part.from_text(text=m.content))
  if m.role=="user" and m.image_data:
   try: raw=base64.b64decode(m.image_data,validate=True)
   except Exception: raise HTTPException(400,"Invalid image data.")
   mime=m.image_mime_type or "image/jpeg"
   if mime not in ("image/jpeg","image/png","image/webp"): raise HTTPException(400,"Only JPG, PNG and WEBP are supported.")
   parts.append(types.Part.from_bytes(data=raw,mime_type=mime))
  if parts: out.append(types.Content(role="model" if m.role=="assistant" else "user",parts=parts))
 if not out: raise HTTPException(400,"Chat history is empty.")
 return out

def prompt(r):
 c=r.student_class if r.student_class in CLASSES else "Class 9"
 s=r.subject if r.subject in SUBJECTS else "All Subjects"
 m=r.mode if r.mode in MODES else "Standard"
 return f"""You are EduMate AI, a friendly student-focused tutor.
Student level: {c}; Subject: {s}; Learning mode: {m}.
Answer the actual question directly. Use simple language suitable for the class.
Explain difficult ideas step by step. Show maths formulas and calculations clearly.
Use examples when useful. Do not invent facts; say when unsure.
Use Markdown headings and bullets when useful. Bold important keywords and formulas.
Include short Key takeaways when useful. {MODES[m]}"""

def stream_reply(r):
 key=os.getenv("GEMINI_API_KEY","").strip()
 if not key: raise RuntimeError("GEMINI_API_KEY is not configured on the backend.")
 model=r.model if r.model in MODELS.values() else "gemini-3.5-flash-lite"
 client=genai.Client(api_key=key)
 return client.models.generate_content_stream(model=model,contents=contents_for(r.messages),
  config=types.GenerateContentConfig(system_instruction=prompt(r),temperature=r.temperature,max_output_tokens=r.max_output_tokens))

@app.get("/")
def home(): return {"status":"online","app":"EduMate AI"}
@app.get("/config")
def config(): return {"models":MODELS,"classes":CLASSES,"subjects":SUBJECTS,"modes":list(MODES)}
@app.post("/chat/stream")
def chat_stream(r:ChatRequest):
 def generate():
  try:
   for chunk in stream_reply(r):
    t=getattr(chunk,"text",None)
    if t: yield "data: "+json.dumps({"text":t},ensure_ascii=False)+"\n\n"
   yield "data: [DONE]\n\n"
  except Exception as e:
   yield "data: "+json.dumps({"error":str(e)[:400]},ensure_ascii=False)+"\n\n"
 return StreamingResponse(generate(),media_type="text/event-stream",
  headers={"Cache-Control":"no-cache","X-Accel-Buffering":"no"})
