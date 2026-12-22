import argparse, glob, json, os, sys
from pathlib import Path
from .archive import audit, ingest
from .adapters import DiagnosticAdapter, ChatAdapter
from .engine import Engine
from .store import Store
from .policy import RULES

def expand(patterns):
    paths=[]
    for p in patterns: paths.extend(glob.glob(p))
    if not paths: raise SystemExit('No archive files found.')
    return sorted(set(paths))

def main():
    p=argparse.ArgumentParser(description='SAGE v0.1 — local interaction runtime')
    p.add_argument('--db',default=str(Path.home()/'.sage-runtime'/'sage.sqlite3'))
    sub=p.add_subparsers(dest='cmd',required=True)
    a=sub.add_parser('audit'); a.add_argument('files',nargs='+')
    i=sub.add_parser('ingest'); i.add_argument('files',nargs='+')
    c=sub.add_parser('chat'); c.add_argument('--session'); c.add_argument('--adapter',choices=['diagnostic','chat'],default='diagnostic'); c.add_argument('--model',default=os.getenv('SAGE_MODEL')); c.add_argument('--base-url',default=os.getenv('SAGE_BASE_URL')); c.add_argument('--use-history',action='store_true'); c.add_argument('--allow-history-to-endpoint',action='store_true'); c.add_argument('--trace',action='store_true'); c.add_argument('--once'); c.add_argument('--event',action='append',choices=list(RULES)+['open'])
    s=sub.add_parser('state'); s.add_argument('session')
    args=p.parse_args()
    if args.cmd=='audit':
        print(json.dumps(audit(expand(args.files)),indent=2)); return
    store=Store(args.db)
    if args.cmd=='ingest': print(f'Indexed {ingest(store,expand(args.files))} visible text records locally.'); return
    if args.cmd=='state': print(json.dumps(store.load(args.session).dump(),indent=2)); return
    if args.adapter=='chat':
        if not args.model or not args.base_url: p.error('chat adapter requires --model and --base-url (or environment variables)')
        if args.use_history and not args.allow_history_to_endpoint: p.error('History may contain private data. To send retrieved excerpts to the configured endpoint, explicitly pass --allow-history-to-endpoint.')
        adapter=ChatAdapter(args.model,args.base_url,os.getenv('SAGE_API_KEY',''))
        print('Configured endpoint receives the current request, recent session text, explicit notes and selected history (if enabled).',file=sys.stderr)
    else: adapter=DiagnosticAdapter(args.model or 'diagnostic-a')
    engine=Engine(store,adapter,args.use_history); session=args.session or store.new_session()
    print(f'Session: {session}',file=sys.stderr)
    def turn(text,override=None):
        answer,trace=engine.interact(session,text,override); print(answer)
        if args.trace: print(json.dumps(trace,indent=2,ensure_ascii=False),file=sys.stderr)
    if args.once is not None: turn(args.once,args.event); return
    print('Commands: /quit, /state, /remember TEXT, /event EVENT TEXT. No archive retrieval unless enabled.',file=sys.stderr)
    while True:
        try: text=input('\nYou > ').strip()
        except (EOFError,KeyboardInterrupt): break
        if not text: continue
        if text=='/quit':break
        if text=='/state': print(json.dumps(store.load(session).dump(),indent=2));continue
        if text.startswith('/remember '): store.remember(text[10:].strip());print('Local explicit note stored.');continue
        if text.startswith('/event '):
            parts=text.split(' ',2)
            if len(parts)!=3 or parts[1] not in (*RULES,'open'): print('Specify a known event and text.');continue
            turn(parts[2],[parts[1]]);continue
        turn(text,args.event)
if __name__=='__main__':main()
