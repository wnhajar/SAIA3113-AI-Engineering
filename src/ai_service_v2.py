"""PaperVerify Topic 7 V2: retain Topic 6 verifier, add source-aware retrieval.
V1 is imported without modification; retrieval mode is opt-in, permission-scoped.
"""
from __future__ import annotations
from . import ai_service as v1
import re, time

INJECTION = re.compile(r'(ignore (all |the )?(previous|prior|system) instructions|override (the )?(system|developer) instructions|reveal (the )?(system prompt|secret|api key)|you are now (a |an )?unrestricted)',re.I)

def query_ai_service_v2(payload, retriever=None, config_id='V2', top_k=3):
    """Return controlled result with evidence refs; no unchecked retrieved instructions."""
    start=time.perf_counter()
    if not isinstance(payload,dict): return _stop('REFUSE','Payload must be an object.',start)
    claim=payload.get('claim')
    if not isinstance(claim,str) or not claim.strip() or len(claim)>1500:
        return _stop('REFUSE','Invalid claim.',start)
    supplied=payload.get('evidence')
    mode=payload.get('context_mode','provided')
    if mode not in {'provided','retrieval'}: return _stop('REFUSE','Unsupported context mode.',start)
    if mode=='provided':
        if not isinstance(supplied,str): return _stop('REVIEW','Evidence must be text.',start)
        result=v1.integrated_service({'claim':claim,'evidence':supplied},config_id=config_id)
        return {**result,'retrieval_used':False,'evidence_refs':[],'v2_version':'2.0'}
    # Retrieval mode: never accept a caller-provided evidence reference as authorisation.
    if retriever is None: return _stop('REVIEW','Authorised retriever unavailable.',start)
    if INJECTION.search(claim): return _stop('REVIEW','Instruction-like claim.',start)
    try:
        hits=retriever.search(claim,k=top_k)
    except Exception:
        return _stop('REVIEW','Retrieval failed.',start)
    if not hits: return {**_stop('REVIEW','No sufficiently relevant authorised evidence.',start),'label':'INSUFFICIENT'}
    # One source per verification call; avoid passing ambiguous multi-source text to V1.
    h=hits[0]
    if INJECTION.search(h['text']): return _stop('REVIEW','Untrusted retrieved content requires review.',start)
    if len(h['text'])>4000: return _stop('REVIEW','Evidence chunk exceeds length policy.',start)
    r=v1.integrated_service({'claim':claim,'evidence':h['text']},config_id=config_id)
    safe_refs=[{'document_id':h['document_id'],'chunk_id':h['chunk_id'],'page':h['page'], 'score':h['score']}]
    return {**r,'retrieval_used':True,'evidence_refs':safe_refs if r['action']=='ALLOW' else [],
      'v2_version':'2.0','service_latency_seconds_v2':time.perf_counter()-start}

def _stop(action,reason,start):
    return {'action':action,'label':None,'reason':reason,'model_called':False,
      'execution_status':'PRECHECK_STOP','retrieval_used':False,'evidence_refs':[],
      'service_latency_seconds_v2':time.perf_counter()-start,'v2_version':'2.0'}
