import unittest
from infra.pipeline_definition import definition

CONFIG = {
    "model": {"checkpoint_sha256": "a" * 64},
    "aws": {"processing_instance": "ml.t3.large", "endpoint_instance": "ml.m5.large"},
    "release_gate": {"macro_ap": 0.60, "unrec_recall": 0.75, "unrec_precision": 0.45},
}


class PipelineDefinitionTests(unittest.TestCase):
    def test_conditional_registration_only(self):
        d = definition("test-bucket", "repo@sha256:" + "b"*64, "role", "c"*64, "d"*40, CONFIG)
        evaluation, gate = d["Steps"]
        self.assertEqual(evaluation["Type"], "Processing")
        self.assertTrue(evaluation["Arguments"]["NetworkConfig"]["EnableNetworkIsolation"])
        args = gate["Arguments"]
        self.assertEqual(len(args["Conditions"]), 3)
        self.assertEqual([c["RightValue"] for c in args["Conditions"]], [0.60, 0.75, 0.45])
        self.assertEqual(args["IfSteps"][0]["Type"], "RegisterModel")
        self.assertEqual(args["IfSteps"][0]["Arguments"]["ModelApprovalStatus"], "PendingManualApproval")
        self.assertEqual(args["ElseSteps"][0]["Type"], "Fail")
        self.assertNotIn("Training", [s["Type"] for s in d["Steps"]])
    def test_reject_mutable_image(self):
        with self.assertRaises(ValueError):
            definition("test-bucket", "repo:latest", "role", "c"*64, "d"*40, CONFIG)
