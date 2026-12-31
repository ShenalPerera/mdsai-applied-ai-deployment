# Architecture

## Model release and deployment

```mermaid
flowchart LR
    GH[GitHub Actions CI via OIDC] --> ECR[Immutable ECR image]
    GH --> PIPE[SageMaker Pipeline]
    S3[(Private S3: pinned checkpoint and approved evaluation export)] --> EV[Network-isolated CPU evaluation and packaging]
    ECR --> EV
    PIPE --> EV
    EV --> G{All 3 gate criteria pass?}
    G -- No --> FAIL[Fail; no registration]
    G -- Yes --> REG[(Versioned Model Registry: pending approval)]
    REG --> HUMAN[Manual review / approve]
    HUMAN --> CD[Separate GitHub Actions CD via OIDC]
    ECR --> EP[Private IAM-authenticated endpoint]
    CD --> EP
    CD --> CHECK[Verify version and run synthetic inference]
```

## Authenticated inference and FM safety

```mermaid
flowchart TD
    U[Authorized CLI: approved photo or synthetic fixture] --> PRE[Validate image, strip metadata]
    PRE --> S[SageMaker Runtime invoke_endpoint via IAM]
    S --> V{Valid output and checkpoint?}
    V -- No --> X[Unavailable; no invented result]
    V -- Yes --> P[Allowlist scores, retake, permitted action IDs]
    Q[Fabricated private context] --> DROP[Discard; never send]
    P --> B[Bedrock Converse Nova Micro with published Guardrail]
    B --> R{Complete, valid and permitted action?}
    R -- Yes --> OK[Render fixed safe guidance]
    R -- No / block / timeout --> FB[Deterministic guidance fallback]
```

The diagram reflects the source implementation. AWS resource/run status is
recorded separately in the evidence matrix; it is not proof of live operation.
