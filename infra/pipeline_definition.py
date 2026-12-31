"""Native SageMaker DAG adapted from the MIT-licensed workshop pipeline template.

No training step: the assessment explicitly allows an existing trained model.
Use only an immutable image digest and a hash-pinned dataset.
"""
import argparse
import json
import re
from pathlib import Path


def definition(bucket, image, role, manifest_sha, git_sha, config):
    if not re.fullmatch(r"[0-9a-f]{64}", manifest_sha):
        raise ValueError("Expected exact manifest SHA-256")
    if not re.fullmatch(r"[0-9a-f]{40}", git_sha):
        raise ValueError("Expected exact Git commit")
    if not re.fullmatch(r"[^@]+@sha256:[0-9a-f]{64}", image):
        raise ValueError("Image must be pinned by digest")
    checkpoint = config["model"]["checkpoint_sha256"]
    pfx = f"s3://{bucket}"
    release = [pfx + "/releases", {"Get": "Execution.PipelineExecutionId"}]
    def join(*parts):
        return {"Std:Join": {"On": "/", "Values": [*release, *parts]}}
    def input_uri(name, uri):
        return {"InputName": name, "S3Input": {"S3Uri": uri,
            "LocalPath": f"/opt/ml/processing/{name}", "S3DataType": "S3Prefix",
            "S3InputMode": "File", "S3DataDistributionType": "FullyReplicated"}}
    def output(name):
        return {"OutputName": name, "S3Output": {"S3Uri": join(name),
            "LocalPath": f"/opt/ml/processing/{name}", "S3UploadMode": "EndOfJob"}}
    evaluation = {"Name": "EvaluateExistingModel", "Type": "Processing",
        "PropertyFiles": [{"PropertyFileName": "EvaluationReport",
                           "OutputName": "evaluation", "FilePath": "evaluation.json"}],
        "Arguments": {"RoleArn": role,
            "AppSpecification": {"ImageUri": image,
                "ContainerEntrypoint": ["python", "-m", "src.ml.cloud_evaluate"],
                "ContainerArguments": ["--manifest-sha256", manifest_sha]},
            "ProcessingInputs": [input_uri("checkpoint", f"{pfx}/inputs/checkpoint/{checkpoint}/best.pt"),
                                 input_uri("data", f"{pfx}/inputs/eval/{manifest_sha}/")],
            "ProcessingResources": {"ClusterConfig": {"InstanceCount": 1,
                "InstanceType": config["aws"]["processing_instance"], "VolumeSizeInGB": 10}},
            "ProcessingOutputConfig": {"Outputs": [output("evaluation"), output("model")]},
            "NetworkConfig": {"EnableNetworkIsolation": True},
            "StoppingCondition": {"MaxRuntimeInSeconds": 1200}}}
    register = {"Name": "RegisterCandidate", "Type": "RegisterModel",
        "Arguments": {"ModelPackageGroupName": "assistive-photo-quality",
            "ModelPackageDescription": "Evaluation-gated existing capstone EfficientNet-B0",
            "ModelApprovalStatus": "PendingManualApproval", "SkipModelValidation": "All",
            "CustomerMetadataProperties": {"GitCommit": git_sha,
                "CheckpointSHA256": checkpoint, "ManifestSHA256": manifest_sha},
            "InferenceSpecification": {"Containers": [{"Image": image, "ModelDataUrl": join("model", "model.tar.gz")}],
                "SupportedContentTypes": ["image/jpeg", "image/png"], "SupportedResponseMIMETypes": ["application/json"],
                "SupportedRealtimeInferenceInstanceTypes": [config["aws"]["endpoint_instance"]]},
            "ModelMetrics": {"ModelQuality": {"Statistics": {"ContentType": "application/json",
                         "S3Uri": join("evaluation", "evaluation.json")}}}}}
    def condition(metric):
        return {"Type": "GreaterThanOrEqualTo",
                "LeftValue": {"Std:JsonGet": {"PropertyFile": {"Get": "Steps.EvaluateExistingModel.PropertyFiles.EvaluationReport"},
                                              "Path": f"metrics.{metric}"}},
                "RightValue": config["release_gate"][metric]}
    gate = {"Name": "EvaluationGate", "Type": "Condition",
            "Arguments": {"Conditions": [condition(m) for m in ("macro_ap", "unrec_recall", "unrec_precision")],
                          "IfSteps": [register], "ElseSteps": [{"Name": "RejectBelowThreshold", "Type": "Fail",
                            "Arguments": {"ErrorMessage": "Candidate did not meet all three release criteria."}}]}}
    return {"Version": "2020-12-01", "Parameters": [], "Steps": [evaluation, gate]}


def main():
    p = argparse.ArgumentParser()
    for name in ("bucket", "image", "role", "manifest-sha", "git-sha"):
        p.add_argument("--" + name, required=True)
    args = p.parse_args()
    config = json.loads(Path("config/release.json").read_text())
    print(json.dumps(definition(args.bucket, args.image, args.role, args.manifest_sha, args.git_sha, config), indent=2))


if __name__ == "__main__":
    main()
