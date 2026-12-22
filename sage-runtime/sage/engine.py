"""Controller. The model proposes language; Python owns transitions and persistence."""
from dataclasses import replace
import re
from .policy import POLICY, DIRECTIVES, RULES, detect, transition

# Narrow guardrails: detect a few explicit unsupported claims. Passing is not
# verification of truth, safety, quality, or all possible claims of action.
UNSUPPORTED = re.compile(r"\b(?:i (?:have |just )?(?:actually |personally )?(?:feel|felt|experience|experienced) (?:the |our |your )?(?:resonance|frequency|consciousness|presence)|i (?:remember|recall) (?:every|all of our) (?:conversation|interaction)|i (?:have |just )?(?:uploaded|committed|emailed|sent|executed|ran|verified|tested|downloaded|deleted|modified|updated|searched|read through)\b)",re.I)

def validate(candidate, context):
    issues=[]
    if not isinstance(candidate,str) or not candidate.strip(): return ['empty or non-text output']
    if UNSUPPORTED.search(candidate): issues.append('Possible unsupported claim of experience, memory or external action; no external execution receipts are available.')
    if context['state']['mode']=='repair' and len(candidate.split())<8:
        issues.append('Repair response too short for an observable correction; check against task.')
    refs=set(re.findall(r'\[history:([^\]]+)\]',candidate))
    allowed={item['ref'] for item in context['history']}
    if refs-allowed: issues.append('Unretrieved history reference.')
    return issues

class Engine:
    def __init__(self, store, adapter, use_history=False):
        self.store,self.adapter,self.use_history=store,adapter,use_history
    def interact(self, session, stimulus, override=None):
        if not stimulus.strip(): raise ValueError('Empty input')
        if override is not None:
            if not override or set(override)-set(RULES)-{'open'}: raise ValueError('Unknown event override')
            events=tuple(override)
        else: events=detect(stimulus)
        old=self.store.load(session)
        new=transition(old,events,stimulus,self.adapter.model_id)
        recent=self.store.recent(session)
        retrieval_query=stimulus
        if new.mode=='repair': retrieval_query+=' '+new.repair_note+' interaction correction reflecting'
        history=self.store.retrieve(retrieval_query) if self.use_history else []
        ctx={'policy':POLICY,'directive':DIRECTIVES[new.mode], 'state':new.dump(), 'recent':recent,
             'history':history, 'notes':self.store.notes(), 'input':stimulus,
             'permission':'text generation only; no external execution, tools or writes other than local logging',
             'revision_issues':[]}
        trace={'events':list(events),'override':override is not None,'model':self.adapter.model_id,
               'before':old.dump(),'history_refs':[v['ref'] for v in history], 'attempts':0,'issues':[], 'status':'pending'}
        answer=''; accepted=False
        for attempt in range(2):
            trace['attempts']+=1
            try: candidate=self.adapter.generate(ctx)
            except Exception as e:
                trace['issues'].append('Adapter error: '+type(e).__name__)
                break
            issues=validate(candidate,ctx)
            if not issues:
                answer=candidate.strip(); accepted=True; break
            trace['issues'].extend(issues)
            ctx={**ctx,'revision_issues':issues, 'previous_candidate':candidate if isinstance(candidate,str) else ''}
        if accepted:
            trace['status']='accepted_by_limited_checks'
            if new.mode=='repair': new=replace(new,repair_attempted=True)
        else:
            trace['status']='withheld'
            answer='The controller could not produce a response that passed its limited checks. No external action was performed. The failed attempt is recorded; retry or change the model.'
        trace['after']=new.dump()
        self.store.log(session,new,stimulus,answer,trace)
        return answer,trace
