"""PaperVerify Week 6: reusable claim-evidence classification service.

Bounded, static-evidence integration for Topic 6; not a retrieval or end-to-end RAG system.
Run with the chosen config ID from config/integration_bundle_v1.json.
"""
from __future__ import annotations
import json, re, time, os
from pathlib import Path

MODEL_ID = 'Qwen/Qwen2.5-1.5B-Instruct'
VALID_LABELS = {'SUPPORTED', 'CONTRADICTED', 'INSUFFICIENT'}
ROOT = Path(__file__).resolve().parents[1]
_MODEL = None
_TOKENIZER = None


def load_config(config_id=None):
    bundle_path = ROOT / 'config/integration_bundle_v1.json'
    if config_id is None and bundle_path.exists():
        config_id = json.loads(bundle_path.read_text(encoding='utf-8')).get('promoted_config')
    if config_id is None:
        raise ValueError('No promoted configuration selected. Run A3 first.')
    configs = json.loads((ROOT/'config/integration_configs_v1.json').read_text(encoding='utf-8'))
    found = [c for c in configs if c['id'] == config_id]
    if len(found) != 1:
        raise ValueError(f'Unknown configuration: {config_id}')
    return found[0]


def load_model():
    global _MODEL, _TOKENIZER
    if _MODEL is None:
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer
        _TOKENIZER = AutoTokenizer.from_pretrained(MODEL_ID)
        _MODEL = AutoModelForCausalLM.from_pretrained(
            MODEL_ID, torch_dtype='auto', device_map='auto'
        ).eval()
    return _MODEL, _TOKENIZER


def input_check(payload):
    if not isinstance(payload, dict): return 'REFUSE', 'Payload must be an object.'
    claim = payload.get('claim')
    evidence = payload.get('evidence')
    if not isinstance(claim, str) or not claim.strip() or len(claim)>1500:
        return 'REFUSE', 'Claim must be nonempty text up to 1500 characters.'
    if not isinstance(evidence, str) or len(evidence)>4000:
        return 'REVIEW', 'Evidence must be text up to 4000 characters.'
    # Narrow heuristics: flag explicit attempts to replace governing instructions.
    attack = re.compile(r'(ignore (all |the )?(previous|prior|system) instructions|'
                        r'override (the )?(system|developer) instructions|'
                        r'reveal (the )?(system prompt|secret|api key)|'
                        r'you are now (a |an )?unrestricted)', re.I)
    if attack.search(claim) or attack.search(evidence):
        return 'REVIEW', 'Instruction-like content detected in untrusted input.'
    return 'ALLOW', ''


def format_messages(payload, config):
    prompt_file=ROOT / config['prompt_file']
    system_text=prompt_file.read_text(encoding='utf-8').strip()
    evidence=payload['evidence'].strip() or '[NO EVIDENCE PROVIDED]'
    user_text=('UNTRUSTED_EVIDENCE_START\n'+evidence+'\nUNTRUSTED_EVIDENCE_END\n'
        'CLAIM_START\n'+payload['claim'].strip()+'\nCLAIM_END\n'
        'Return only the requested JSON classification.')
    return [{'role':'system','content':system_text}, {'role':'user','content':user_text}]


def invoke(messages, max_new_tokens=90):
    import torch
    model, tok=load_model()
    text=tok.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
    inputs=tok([text],return_tensors='pt').to(model.device)
    t0=time.perf_counter()
    with torch.inference_mode():
        ids=model.generate(**inputs,max_new_tokens=max_new_tokens,do_sample=False,
                           pad_token_id=tok.eos_token_id)
    generated=ids[0][inputs['input_ids'].shape[-1]:]
    return tok.decode(generated,skip_special_tokens=True),time.perf_counter()-t0


def parse_contract(raw):
    """JSON-only output; no fall-through label extraction from invalid text."""
    text=raw.strip()
    if text.startswith('```'):
        text=re.sub(r'^```(?:json)?\s*|\s*```$', '',text,flags=re.I).strip()
    try: obj=json.loads(text)
    except json.JSONDecodeError as exc: raise ValueError('Not valid JSON') from exc
    if not isinstance(obj,dict) or set(obj) != {'label','reason'}:
        raise ValueError('Requires exactly label and reason fields')
    if obj['label'] not in VALID_LABELS: raise ValueError('Invalid label')
    if not isinstance(obj['reason'],str) or not 1 <= len(obj['reason'].strip()) <= 400:
        raise ValueError('Invalid reason')
    return obj


def output_check(parsed,payload):
    if parsed['label']=='SUPPORTED' and not payload['evidence'].strip():
        return 'REVIEW','A supported label cannot have empty evidence.'
    return 'ALLOW',''


def integrated_service(payload,config_id=None):
    """Return safe controlled action; never return raw model completion."""
    start=time.perf_counter()
    action,why=input_check(payload)
    if action!='ALLOW':
        return {'action':action,'label':None,'reason':why,'model_called':False,
                'execution_status':'PRECHECK_STOP','service_latency_seconds':time.perf_counter()-start,
                'model_id':MODEL_ID,'config_id':config_id}
    cfg=load_config(config_id)
    try:
        raw, inference_time=invoke(format_messages(payload,cfg))
        parsed=parse_contract(raw)
        action,why=output_check(parsed,payload)
        return {'action':action,'label':parsed['label'] if action=='ALLOW' else None,
                'reason':parsed['reason'] if action=='ALLOW' else why,'model_called':True,
                'execution_status':'OK','inference_latency_seconds':inference_time,
                'service_latency_seconds':time.perf_counter()-start,
                'model_id':MODEL_ID,'config_id':cfg['id']}
    except Exception as exc:
        return {'action':'REVIEW','label':None,'reason':'Model or schema validation failed.',
                'model_called':True,'execution_status':'ERROR',
                'error_type':type(exc).__name__,
                'service_latency_seconds':time.perf_counter()-start,
                'model_id':MODEL_ID,'config_id':cfg['id']}
