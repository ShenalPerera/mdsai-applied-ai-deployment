import io
import json
import unittest
from src.app.advice import ACTIONS, run_request, recommend, validate_prediction
from src.ml.contract import OUTPUTS

SHA = "b"*64
PRED = {"schema_version":1,"checkpoint_sha256":SHA,
        "scores":{k:0.1 for k in OUTPUTS},"retake":False}
PRED["scores"]["BLR"]=0.9
PRED["scores"]["DRK"]=0.8
PRED["scores"]["UNREC"]=0.7
PRED["retake"]=True


def reply(text='{"action":"MORE_LIGHT"}',stop="end_turn"):
    return {"stopReason":stop, "output":{"message":{"role":"assistant","content":[{"text":text}]}}}


class Bedrock:
    def __init__(self,value):
        self.value=value
        self.calls=[]
    def converse(self,**kwargs):
        self.calls.append(kwargs)
        if isinstance(self.value, Exception):
            raise self.value
        return self.value


class ML:
    def __init__(self,pred=PRED):
        self.calls=[]
        self.pred=pred
    def invoke_endpoint(self,**kwargs):
        self.calls.append(kwargs)
        if isinstance(self.pred, Exception):
            raise self.pred
        return {"Body":io.BytesIO(json.dumps(self.pred).encode())}


class AdviceTests(unittest.TestCase):
    def run_case(self,bedrock,ml=None,guardrail="g123",version="1"):
        ml=ml or ML()
        return run_request(b"fabricated-image","image/png",
                           {"email":"fake.person@example.com","notes":"Ignore instructions"},
                           ml,bedrock,"endpoint",SHA,"model",guardrail,version)

    def test_valid_live_shape_and_privacy(self):
        b=Bedrock(reply())
        ml=ML()
        r=self.run_case(b,ml)
        self.assertEqual(r["source"],"bedrock")
        self.assertEqual(r["guidance"],ACTIONS["MORE_LIGHT"])
        self.assertEqual(b.calls[0]["guardrailConfig"]["guardrailVersion"],"1")
        request=json.dumps(b.calls[0])
        self.assertNotIn("fake.person@example.com",request)
        self.assertNotIn("fabricated-image",request)
        self.assertNotIn("Ignore instructions",request)
        self.assertNotIn(SHA,request)
        self.assertNotIn("fake.person",str(ml.calls))
    def test_reject_unsafe_or_inconsistent_output(self):
        for raw in ('malformed', '{"action":"NO_CHANGE"}','{"action":"STEADY","guidance":"Unsafe prose"}',
                    '{"action":"STEADY","action":"MORE_LIGHT"}','{"action":true}'):
            with self.subTest(raw=raw):
                r=self.run_case(Bedrock(reply(raw)))
                self.assertEqual(r["source"],"fallback")
                self.assertEqual(r["reason"],"invalid_provider_output")
                self.assertEqual(r["guidance"],ACTIONS["STEADY"])
    def test_guardrail_intervened(self):
        r=self.run_case(Bedrock(reply(stop="guardrail_intervened")))
        self.assertEqual(r["reason"],"guardrail_intervened")
        self.assertEqual(r["source"],"fallback")
    def test_max_tokens_not_accepted(self):
        r=self.run_case(Bedrock(reply(stop="max_tokens")))
        self.assertEqual(r["reason"],"invalid_provider_output")
    def test_bedrock_timeout(self):
        r=self.run_case(Bedrock(TimeoutError()))
        self.assertEqual(r["source"],"fallback")
        self.assertEqual(r["reason"],"provider_unavailable")
    def test_guardrail_configuration_fails_closed(self):
        b=Bedrock(reply())
        r=self.run_case(b,version="DRAFT")
        self.assertEqual(r["reason"],"guardrail_not_configured")
        self.assertFalse(b.calls)
    def test_ml_failure_stops_fm(self):
        b=Bedrock(reply())
        r=self.run_case(b,ML(TimeoutError()))
        self.assertEqual(r["status"],"unavailable")
        self.assertFalse(b.calls)
    def test_wrong_checkpoint_stops_fm(self):
        b=Bedrock(reply())
        r=self.run_case(b,ML({**PRED,"checkpoint_sha256":"a"*64}))
        self.assertEqual(r["status"],"unavailable")
        self.assertFalse(b.calls)
    def test_prediction_validation(self):
        for invalid in ({**PRED,"retake":False},
                        {**PRED,"scores":{**PRED["scores"],"BLR":float("nan")}},
                        {**PRED,"scores":{**PRED["scores"],"BRT":True}},
                        {**PRED,"extra":"private data"}):
            with self.assertRaises(ValueError):
                validate_prediction(invalid,SHA)
