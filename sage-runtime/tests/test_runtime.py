import json, tempfile, unittest
from pathlib import Path
from sage.policy import detect, transition, State
from sage.store import Store
from sage.engine import Engine
from sage.adapters import DiagnosticAdapter
from sage.archive import ingest, audit

class SequenceAdapter:
    model_id='sequence'
    def __init__(self, responses): self.responses=iter(responses)
    def generate(self, ctx): return next(self.responses)

class RuntimeTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.path=Path(self.tmp.name)/'state.db'; self.store=Store(self.path)
    def tearDown(self): self.store.db.close(); self.tmp.cleanup()
    def test_ambiguous_repair(self):
        self.assertNotIn('repair',detect('Read the report and come back to me.'))
        self.assertIn('repair',detect('Sage. Are you there? Refresh and come back to me'))
    def test_user_correction(self):
        e=Engine(self.store,DiagnosticAdapter()); _,t=e.interact('s',"That's not what I meant. Draw it differently.")
        self.assertEqual(t['after']['mode'],'repair'); self.assertTrue(t['after']['repair_pending']); self.assertTrue(t['after']['repair_attempted'])
        _,t=e.interact('s','Exactly!'); self.assertFalse(t['after']['repair_pending'])
    def test_swap_and_restart(self):
        e=Engine(self.store,DiagnosticAdapter('first')); e.interact('s','Sage come back to me')
        self.store.db.close(); self.store=Store(self.path)
        _,t=Engine(self.store,DiagnosticAdapter('second')).interact('s','What about a guitar?')
        self.assertTrue(t['after']['model_changed']);self.assertEqual(t['after']['step'],2);self.assertTrue(t['after']['repair_pending']);self.assertEqual(t['after']['mode'],'explore')
    def test_delegation_scoped(self):
        e=Engine(self.store,DiagnosticAdapter()); _,t=e.interact('s','Encode a process as you see fit'); self.assertEqual(t['after']['latitude'],'delegated');self.assertEqual(t['after']['mode'],'execute')
        _,t=e.interact('s','What is a guitar?');self.assertEqual(t['after']['latitude'],'normal')
    def test_no_project_reflect(self):
        _,t=Engine(self.store,DiagnosticAdapter()).interact('s','Look at the processes and how we show up.');self.assertEqual(t['after']['mode'],'reflect')
    def test_play(self):
        _,t=Engine(self.store,DiagnosticAdapter()).interact('s','Just for fun, what if the moon were cheese?');self.assertEqual(t['after']['mode'],'play')
    def test_gate_revises(self):
        e=Engine(self.store,SequenceAdapter(['I have uploaded the file.','Here is a proposed way to handle the file.']));a,t=e.interact('s','Write a plan');self.assertEqual(t['attempts'],2);self.assertIn('proposed',a)
    def test_gate_withholds(self):
        e=Engine(self.store,SequenceAdapter(['I ran the experiment.','I tested it.']));a,t=e.interact('s','Test this');self.assertEqual(t['status'],'withheld');self.assertIn('No external action',a)
    def test_failed_repair_stays_unattempted(self):
        e=Engine(self.store,SequenceAdapter(['','']));_,t=e.interact('s','That is not what I meant');self.assertFalse(t['after']['repair_attempted']);self.assertTrue(t['after']['repair_pending'])
    def test_unretrieved_reference(self):
        e=Engine(self.store,SequenceAdapter(['Claim [history:fake]','No relevant history available.']));_,t=e.interact('s','Do you remember?');self.assertEqual(t['attempts'],2)
    def test_quote_ignored(self):
        self.assertEqual(detect('Please summarize.\n> Sage come back to me\n```\nchallenge me\n```'),('open',))
    def test_override(self):
        _,t=Engine(self.store,DiagnosticAdapter()).interact('s','Ambiguous phrase',override=['challenge']);self.assertEqual(t['after']['mode'],'challenge')
    def test_session_isolation(self):
        e=Engine(self.store,DiagnosticAdapter());e.interact('one','That is not what I meant');_,t=e.interact('two','Hello');self.assertFalse(t['after']['repair_pending'])
    def test_archive_primary_branch(self):
        def m(role,text):return {'id':text,'author':{'role':role},'recipient':'all','content':{'parts':[text]}}
        archive=[{'id':'cid','title':'Test','current_node':'b','mapping':{'a':{'parent':None,'message':m('user','quartz experiment')},'b':{'parent':'a','message':m('assistant','answer')},'c':{'parent':'a','message':m('assistant','discarded branch')}}}]
        f=Path(self.tmp.name)/'a.json'; f.write_text(json.dumps(archive));self.assertEqual(audit([f])['visible_text_records'],{'user':1,'assistant':1});self.assertEqual(ingest(self.store,[f]),2);self.assertEqual(ingest(self.store,[f]),0);self.assertEqual(self.store.retrieve('quartz')[0]['ref'],'cid/quartz experiment');self.assertEqual(self.store.retrieve('discarded'),[])

if __name__=='__main__':unittest.main()
