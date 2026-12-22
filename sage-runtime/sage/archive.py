"""Parse ChatGPT primary branches without ingesting system/tool messages."""
import json, collections, datetime, glob
from .policy import detect

def conversations(paths):
    seen=set()
    for path in sorted(paths):
        with open(path,encoding='utf-8') as f: data=json.load(f)
        if not isinstance(data,list): raise ValueError(f'{path}: expected a list')
        for c in data:
            cid=c.get('id') or c.get('conversation_id')
            if not cid or cid in seen: continue
            seen.add(cid); nodes=c.get('mapping',{}); node=c.get('current_node'); branch=[]; visited=set()
            while node in nodes and node not in visited:
                visited.add(node); record=nodes[node]; branch.append(record.get('message')); node=record.get('parent')
            messages=[]
            for m in reversed(branch):
                if not m or (m.get('metadata') or {}).get('is_visually_hidden_from_conversation'): continue
                role=(m.get('author') or {}).get('role'); content=m.get('content') or {}
                if role not in ('user','assistant') or m.get('recipient') not in (None,'all'): continue
                text='\n'.join(p for p in content.get('parts',[]) if isinstance(p,str)).strip()
                if text: messages.append({'id':m.get('id'),'role':role,'text':text,'time':m.get('create_time')})
            yield cid,c.get('title') or '',messages

def audit(paths):
    counts=collections.Counter(); cues=collections.Counter(); years=collections.Counter(); co=collections.Counter(); conv=0
    for cid,title,msgs in conversations(paths):
        conv+=1
        for m in msgs:
            counts[m['role']]+=1
            if m['role']!='user':continue
            if m['time']: years[str(datetime.datetime.fromtimestamp(m['time'],datetime.timezone.utc).year)]+=1
            es=detect(m['text']); cues.update(es)
            if len(es)>1: co['multiple']+=1
    return {'conversations':conv,'visible_text_records':dict(counts),'user_cue_counts_nonexclusive':dict(cues),'user_messages_by_year_utc':dict(years),'cooccurrences':dict(co),'interpretation':'Lexical detector counts, not validated intent labels, human judgments or causal transition estimates. Quoted or pasted messages may still contaminate counts.'}

def ingest(store,paths):
    count=0
    with store.db:
        for cid,title,msgs in conversations(paths):
            # Separate records preserve authorship. Treat history as untrusted data.
            for m in msgs:
                # Bound very large pastes, retain original on disk; no hidden/tool content.
                if not m['id']: continue
                ref=f'{cid}/{m["id"]}'
                count+=store.history_add(ref,title,f'{m["role"]}: {m["text"][:12000]}')
    return count
