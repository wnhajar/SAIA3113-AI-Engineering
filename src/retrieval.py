"""PaperVerify Topic 7: bounded local text retrieval with auditable source refs.

No remote services, no automatic downloads, no permission to republish corpus.
TF-IDF is a transparent lightweight retrieval baseline (not FAISS or MiniLM).
"""
from pathlib import Path
import json
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

class EvidenceRetriever:
    def __init__(self, records, allowed_document_ids=None, min_score=0.05):
        self.records = []
        self.allowed_document_ids = None if allowed_document_ids is None else set(allowed_document_ids)
        self.min_score = float(min_score)
        if not 0 <= self.min_score <= 1: raise ValueError('Invalid score threshold')
        for row in records:
            meta = row.get('metadata', {})
            doc_id = str(meta.get('document_id') or row.get('document_id') or '')
            chunk_id = str(row.get('chunk_id') or meta.get('chunk_id') or '')
            body = row.get('text')
            if self.allowed_document_ids is not None and doc_id not in self.allowed_document_ids: continue
            if not isinstance(body,str) or not body.strip() or not doc_id or not chunk_id: continue
            self.records.append({'document_id':doc_id,'chunk_id':chunk_id,'text':body,
                'page':meta.get('page'), 'source_url':meta.get('source_url'), 'title':meta.get('title')})
        if not self.records: raise ValueError('No authorised usable evidence records')
        self.vectorizer = TfidfVectorizer(ngram_range=(1,2), lowercase=True, stop_words='english')
        self.matrix = self.vectorizer.fit_transform([r['text'] for r in self.records])

    @classmethod
    def from_jsonl(cls,path,allowed_document_ids=None,min_score=0.05):
        rows=[json.loads(line) for line in Path(path).read_text(encoding='utf-8').splitlines() if line.strip()]
        return cls(rows,allowed_document_ids,min_score)

    def search(self,question,k=3):
        if not isinstance(question,str) or not question.strip() or len(question)>1500:
            raise ValueError('Invalid search question')
        if not isinstance(k,int) or not 1 <= k <= 5: raise ValueError('k must be 1..5')
        q=self.vectorizer.transform([question]); similarities=cosine_similarity(q,self.matrix)[0]
        order=sorted(range(len(similarities)), key=lambda i:(-float(similarities[i]),self.records[i]['chunk_id']))
        return [{**self.records[i],'score':round(float(similarities[i]),6)} for i in order[:k] if similarities[i]>=self.min_score]
