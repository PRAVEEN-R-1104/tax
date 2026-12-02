from fastapi import FastAPI, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from pypdf import PdfReader
from rank_bm25 import BM25Okapi
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from io import BytesIO
from pathlib import Path
import sqlite3, re, uuid
app=FastAPI(title='TAX-SHIELD')
app.add_middleware(CORSMiddleware,allow_origins=['http://localhost:5173','http://127.0.0.1:5173'],allow_methods=['*'],allow_headers=['*'])
DB=Path(__file__).resolve().parent.parent/'research.sqlite3'
def connect():
    c=sqlite3.connect(DB); c.row_factory=sqlite3.Row
    c.execute('CREATE TABLE IF NOT EXISTS passages (id TEXT PRIMARY KEY, document TEXT, source TEXT, page INTEGER, text TEXT)')
    return c
def tokens(s): return re.findall(r'\w+',s.lower())
@app.get('/health')
def health():
    with connect() as c:
        n,d=c.execute('SELECT count(*),count(distinct document) FROM passages').fetchone()
    return {'status':'ok','indexed_pages':n,'documents':d}
@app.get('/documents')
def documents():
    with connect() as c: return [dict(r) for r in c.execute('SELECT document AS id,source,count(*) AS passages FROM passages GROUP BY document,source')]
@app.post('/documents')
async def upload(file:UploadFile):
    data=await file.read(20*1024*1024+1)
    if len(data)>20*1024*1024: raise HTTPException(413,'PDF exceeds 20 MB')
    doc=str(uuid.uuid4()); rows=[]
    try:
        reader=PdfReader(BytesIO(data))
        for i,p in enumerate(reader.pages):
            t=' '.join((p.extract_text() or '').split())
            for start in range(0,len(t),1400):
                chunk=t[start:start+1600]
                if tokens(chunk): rows.append((str(uuid.uuid4()),doc,file.filename,i+1,chunk))
    except Exception: raise HTTPException(400,'Cannot read PDF')
    if not rows: raise HTTPException(400,'No searchable text found')
    with connect() as c: c.executemany('INSERT INTO passages VALUES (?,?,?,?,?)',rows)
    return {'indexed_pages':len(rows)}
class Question(BaseModel):
    question:str=Field(min_length=1,max_length=2000)
    period:str='Not specified'
@app.post('/ask')
def ask(q:Question):
    with connect() as c: pages=[dict(r) for r in c.execute('SELECT * FROM passages')]
    if not pages: return {'answer':'Upload a searchable tax PDF first.','citations':[]}
    query=q.question; corpus=[p['text'] for p in pages]; words=set(tokens(query))-{'the','a','is','of','in','and','what','are','to','for','how'}
    if not words: return {'answer':'Enter a more specific question.','citations':[]}
    bm=BM25Okapi([tokens(t) for t in corpus]).get_scores(tokens(query))
    v=TfidfVectorizer(token_pattern=r'(?u)\b\w+\b'); matrix=v.fit_transform(corpus); sim=cosine_similarity(v.transform([query]),matrix)[0]
    scores={}
    for values in (bm,sim):
        for rank,i in enumerate(sorted(range(len(pages)),key=lambda i:values[i],reverse=True)[:30],1):
            if words.intersection(tokens(corpus[i])): scores[i]=scores.get(i,0)+1/(60+rank)
    hits=[pages[i] for i in sorted(scores,key=scores.get,reverse=True)[:3]]
    return {'answer':('Retrieved passages for review. Tax period selection is recorded but not verified against document dates. No generated legal conclusion.' if hits else 'Insufficient matching evidence.'),'citations':hits}
