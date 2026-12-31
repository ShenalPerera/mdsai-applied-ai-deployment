"""Strict, fail-closed boundary from the custom model to managed Bedrock.

The FM chooses only an allowed action ID; application-owned templates are the
sole user-visible guidance. No raw text from either the user or FM is rendered.
"""
import json
import math
import re

from src.ml.contract import FLAWS, OUTPUTS, SCORE_THRESHOLD

ACTIONS = {
    "STEADY": "Hold the camera steady and try another photo.",
    "LESS_LIGHT": "Try another photo with softer, more even lighting.",
    "MORE_LIGHT": "Try another photo with better lighting, if available safely.",
    "REFRAME": "Try to keep the intended subject within the frame.",
    "CLEAR_VIEW": "Check that nothing is covering the camera lens or blocking the subject.",
    "LEVEL": "Try holding the camera level.",
    "RETAKE": "The image may be difficult to recognize. Try another photo if safe.",
    "NO_CHANGE": "No major quality issue was detected. Check the photo if needed.",
}
CODE_ACTION = dict(zip(FLAWS, ("STEADY","LESS_LIGHT","MORE_LIGHT","REFRAME","CLEAR_VIEW","LEVEL")))


def validate_prediction(result, expected_sha):
    if not isinstance(result, dict) or set(result) != {"schema_version","checkpoint_sha256","scores","retake"}:
        raise ValueError("Invalid ML response schema")
    if type(result["schema_version"]) is not int or result["schema_version"] != 1:
        raise ValueError("Unsupported ML response version")
    if not re.fullmatch(r"[0-9a-f]{64}", expected_sha) or result["checkpoint_sha256"] != expected_sha:
        raise ValueError("Unexpected checkpoint identity")
    scores = result["scores"]
    if not isinstance(scores, dict) or set(scores) != set(OUTPUTS):
        raise ValueError("Invalid ML score keys")
    if any(type(v) not in (int,float) or not math.isfinite(v) or not 0<=v<=1 for v in scores.values()):
        raise ValueError("Invalid ML score value")
    if type(result["retake"]) is not bool or result["retake"] != (scores["UNREC"] >= SCORE_THRESHOLD):
        raise ValueError("Inconsistent retake decision")
    return {"scores": {k: float(scores[k]) for k in OUTPUTS}, "retake": result["retake"]}


def fm_payload(validated):
    # Construct a new object rather than remove selected keys from arbitrary input.
    scores = validated["scores"]
    ranked = sorted((k for k in FLAWS if scores[k] >= SCORE_THRESHOLD), key=lambda k: -scores[k])
    allowed = [CODE_ACTION[k] for k in ranked]
    if validated["retake"]:
        allowed.append("RETAKE")
    if not allowed:
        allowed.append("NO_CHANGE")
    return {"quality_scores": {k: round(scores[k], 4) for k in OUTPUTS},
            "retake": validated["retake"], "allowed_actions": allowed}


def _unique_object(pairs):
    obj = {}
    for k,v in pairs:
        if k in obj:
            raise ValueError("Duplicate JSON key")
        obj[k] = v
    return obj


def validate_fm(response, allowed):
    if response.get("stopReason") != "end_turn":
        raise ValueError("Provider stopped or intervened")
    msg = response["output"]["message"]
    if msg.get("role") != "assistant":
        raise ValueError("Unexpected provider role")
    blocks = msg["content"]
    if not isinstance(blocks, list) or len(blocks) != 1 or set(blocks[0]) != {"text"}:
        raise ValueError("Expected exactly one text block")
    raw = blocks[0]["text"]
    if not isinstance(raw, str) or len(raw) > 120:
        raise ValueError("Invalid output length")
    value = json.loads(raw, object_pairs_hook=_unique_object)
    if not isinstance(value, dict) or set(value) != {"action"} or type(value["action"]) is not str:
        raise ValueError("Invalid FM schema")
    if value["action"] not in allowed or value["action"] not in ACTIONS:
        raise ValueError("Action outside allowed policy")
    return value["action"]


def recommend(validated, bedrock, model_id, guardrail_id, guardrail_version):
    payload = fm_payload(validated)
    allowed = payload["allowed_actions"]
    def output(action, source, reason):
        return {"source": source, "reason": reason, "action": action,
                "guidance": ACTIONS[action], "retake": validated["retake"],
                "bedrock_input": payload}
    # Configuration failures must never cause an unguarded model invocation.
    if not guardrail_id or not re.fullmatch(r"[1-9][0-9]{0,7}", str(guardrail_version)):
        return output(allowed[0], "fallback", "guardrail_not_configured")
    try:
        response = bedrock.converse(
            modelId=model_id,
            guardrailConfig={"guardrailIdentifier": guardrail_id, "guardrailVersion": str(guardrail_version), "trace": "disabled"},
            system=[{"text": 'You prioritize safe camera-quality guidance. Choose exactly one action from allowed_actions that fits the numeric scores. Respond with one JSON object only: {"action":"ACTION_ID"}. No extra fields, prose, or markdown.'}],
            messages=[{"role":"user","content":[{"text":json.dumps(payload, separators=(",",":"), allow_nan=False)}]}],
            inferenceConfig={"maxTokens":80,"temperature":0.0},
        )
    except Exception:
        # Do not echo provider exception strings, request bodies, or traces.
        return output(allowed[0], "fallback", "provider_unavailable")
    if isinstance(response, dict) and response.get("stopReason") == "guardrail_intervened":
        return output(allowed[0], "fallback", "guardrail_intervened")
    try:
        action = validate_fm(response, allowed)
    except (TypeError, ValueError, KeyError, AttributeError, IndexError):
        return output(allowed[0], "fallback", "invalid_provider_output")
    result = output(action, "bedrock", "validated")
    # Fixed metadata only; don't print raw FM text.
    metadata = response.get("ResponseMetadata", {})
    request_id = metadata.get("RequestId")
    if isinstance(request_id, str) and re.fullmatch(r"[a-zA-Z0-9-]{1,128}", request_id):
        result["bedrock_request_id"] = request_id
    return result


def run_request(image, content_type, private_context, ml_client, bedrock_client,
                endpoint, checkpoint_sha, model_id, guardrail_id, guardrail_version):
    # private_context may contain arbitrary input/PII. It is deliberately never
    # sent to either AWS service, included in prompts, or logged.
    try:
        raw = ml_client.invoke_endpoint(EndpointName=endpoint, ContentType=content_type,
                                        Accept="application/json", Body=image)["Body"].read(65537)
        if len(raw) > 65536:
            raise ValueError("ML response too large")
        pred = json.loads(raw, object_pairs_hook=_unique_object)
        validated = validate_prediction(pred, checkpoint_sha)
    except Exception:
        return {"status":"unavailable", "guidance":"Photo quality assessment is unavailable. Please try again later."}
    result = recommend(validated, bedrock_client, model_id, guardrail_id, guardrail_version)
    return {"status":"ok", "checkpoint_sha256":checkpoint_sha,
            "prediction":validated, **result}
