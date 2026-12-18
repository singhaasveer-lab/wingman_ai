import json
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
KB=Path(__file__).resolve().parents[1]/'knowledge_base.json'
def browse(category,top_k=5):
    """The category's own articles first, then the closest others."""
    with KB.open('r',encoding='utf-8') as f: own=[d for d in json.load(f) if d['category']==category]
    rest=[d for d in retrieve_context(category,top_k) if d['category']!=category]
    return (own+rest)[:top_k]
def retrieve_context(query,top_k=3):
    with KB.open('r',encoding='utf-8') as f: docs=json.load(f)
    texts=[f"{d['title']} {d['category']} {d['content']} {' '.join(d.get('tags',[]))}" for d in docs]
    if not texts:return []
    v=TfidfVectorizer(lowercase=True,stop_words='english',ngram_range=(1,2),sublinear_tf=True)
    m=v.fit_transform(texts); q=v.transform([str(query)]); s=cosine_similarity(q,m).flatten(); idx=s.argsort()[::-1][:top_k]
    return [{**docs[i],'retrieval_score':float(s[i])} for i in idx]
