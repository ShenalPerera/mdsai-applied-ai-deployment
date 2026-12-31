"""CLI demonstration with AWS's authenticated APIs. Only use synthetic or approved images."""
import argparse
from io import BytesIO
import json
from pathlib import Path

from src.app.advice import run_request
from src.ml.preprocessing import decode_image, MAX_IMAGE_BYTES


class SimulatedUnavailable:
    def converse(self, **_):
        raise TimeoutError("Deliberately injected dependency failure")


class SimulatedInvalid:
    def converse(self, **_):
        return {"stopReason":"end_turn","output":{"message":{"role":"assistant","content":[{"text":"Not a permitted JSON action."}]}}}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--image", type=Path, required=True)
    p.add_argument("--guardrail-id", required=True)
    p.add_argument("--guardrail-version", required=True)
    p.add_argument("--scenario", choices=("live","provider-failure","invalid-output","guardrail-probe"), default="live")
    args = p.parse_args()
    import boto3
    from botocore.config import Config
    settings = json.loads(Path("config/release.json").read_text())
    region = settings["aws"]["region"]
    bc = Config(connect_timeout=5, read_timeout=20, retries={"total_max_attempts":1})
    bedrock = boto3.client("bedrock-runtime",region_name=region,config=bc)
    if args.scenario == "guardrail-probe":
        # Isolated live managed guardrail test; entirely fabricated PII.
        probe = bedrock.apply_guardrail(
            guardrailIdentifier=args.guardrail_id, guardrailVersion=args.guardrail_version,
            source="OUTPUT", content=[{"text":{"text":"Contact the fictional test user at alex.demo@example.com."}}],
        )
        print(json.dumps({"scenario":"live-guardrail-probe", "fabricated_pii":True,
                          "action":probe.get("action"), "blocked":probe.get("action")=="GUARDRAIL_INTERVENED"},indent=2))
        raise SystemExit(0 if probe.get("action")=="GUARDRAIL_INTERVENED" else 1)
    with args.image.open("rb") as f:
        img = decode_image(f.read(MAX_IMAGE_BYTES+1))
    # Preserve raw orientation; same first resize as model preprocessing. Strip
    # source metadata and never transmit the name of the source file.
    from PIL import Image
    scale = 224/max(img.size)
    img = img.resize((max(1,round(img.width*scale)),max(1,round(img.height*scale))),Image.Resampling.LANCZOS)
    buffer = BytesIO()
    img.save(buffer,format="PNG")
    if args.scenario == "provider-failure":
        bedrock = SimulatedUnavailable()
    elif args.scenario == "invalid-output":
        bedrock = SimulatedInvalid()
    ml = boto3.client("sagemaker-runtime",region_name=region,config=bc)
    result = run_request(buffer.getvalue(),"image/png",
        {"name":"Fictional Test Person","email":"alex.demo@example.com","notes":"Fabricated private metadata"},
        ml,bedrock,"assistive-photo-quality",settings["model"]["checkpoint_sha256"],
        settings["aws"]["bedrock_inference_profile"],args.guardrail_id,args.guardrail_version)
    result["scenario"] = args.scenario
    result["private_context_supplied"] = "FABRICATED test fields; never forwarded"
    print(json.dumps(result,indent=2,allow_nan=False))
    if args.scenario == "live":
        raise SystemExit(0 if result.get("source")=="bedrock" else 1)
    expected = {"provider-failure":"provider_unavailable","invalid-output":"invalid_provider_output"}[args.scenario]
    raise SystemExit(0 if result.get("source")=="fallback" and result.get("reason")==expected else 1)


if __name__ == "__main__":
    main()
