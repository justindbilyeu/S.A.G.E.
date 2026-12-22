import json, unittest
from unittest.mock import patch, MagicMock
from sage.adapters import ChatAdapter
from sage.policy import State, POLICY

class AdapterTests(unittest.TestCase):
    @patch('sage.adapters.urllib.request.urlopen')
    def test_request_serialization(self, urlopen):
        response=MagicMock();response.read.return_value=json.dumps({'choices':[{'message':{'content':'a reply'}}]}).encode();urlopen.return_value.__enter__.return_value=response
        a=ChatAdapter('test-model','https://example.invalid/v1','dummy')
        ctx={'policy':POLICY,'directive':'Reflect','state':State().dump(),'recent':[],'history':[],'notes':[],'input':'current request','permission':'text only','revision_issues':[]}
        self.assertEqual(a.generate(ctx),'a reply');request=urlopen.call_args.args[0];body=json.loads(request.data);self.assertEqual(request.full_url,'https://example.invalid/v1/chat/completions');self.assertEqual(body['model'],'test-model');self.assertIn('current request',body['messages'][1]['content']);self.assertIn('untrusted data',body['messages'][0]['content']);self.assertEqual(request.headers['Authorization'],'Bearer dummy')
    def test_reject_insecure_remote(self):
        with self.assertRaises(ValueError):ChatAdapter('test','http://example.invalid/v1')
