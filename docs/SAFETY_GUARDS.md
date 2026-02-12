# Safety Guards

## Principles
- No action without traceable reasoning
- Every action is reversible
- Simulation before execution
- Human approval for high-risk changes

## Guardrails
- Risk scoring for all mitigations
- Required approvals by severity tier
- Automatic rollback on failed health checks
- Rate limits for automated actions

## Simulation requirements
- Estimate blast radius and dependency impact
- Predict request success rate impact
- Flag potential data-loss actions

## Approvals
- Low risk: automated with audit log
- Medium risk: on-call approval required
- High risk: change management window required

## Audit
- Full incident timeline
- Model versions used for each decision
- Human approval log and comments
