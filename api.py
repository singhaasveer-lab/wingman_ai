from fastapi import FastAPI,File,HTTPException,UploadFile
from typing import Annotated
from pydantic import BaseModel,StringConstraints
from core.coach import analyze
from core.ocr import extract_text
app=FastAPI(title='Wingman AI API',version='3.0.0',description='Conversation intelligence, screenshot OCR and reply generation.')
class AnalyzeRequest(BaseModel):conversation:Annotated[str,StringConstraints(strip_whitespace=True,min_length=1,max_length=15000)]
@app.get('/')
def root():return {'name':'Wingman AI','status':'online','version':'3.0.0'}
@app.get('/health')
def health():return {'status':'healthy'}
@app.post('/analyze')
def analyze_route(request:AnalyzeRequest):
    try:return analyze(request.conversation)
    except Exception as exc:raise HTTPException(status_code=500,detail=str(exc)) from exc
@app.post('/analyze-screenshot')
async def screenshot_route(file:UploadFile=File(...)):
    if not file.content_type or not file.content_type.startswith('image/'):raise HTTPException(status_code=400,detail='Upload an image file.')
    data=await file.read()
    text,msg=extract_text(data)
    if not text:raise HTTPException(status_code=422,detail=msg)
    return {'message':msg,'extracted_text':text,'analysis':analyze(text)}
