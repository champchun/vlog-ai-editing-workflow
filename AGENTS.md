# Vlog project instructions

- Read WORKFLOW_V2.md first for the two real human approvals and artifact contracts, then AGENT_WORKFLOW.md and skill-registry.json.
- For end-to-end editing, load .agents/skills/vlog-director/SKILL.md and only the capability skills needed for the current state. For development, implement and test the actual engine; do not simulate successful edits or approvals. Existing stage scripts are legacy references, not V2.1 runtime.
- Preserve source media and private project data; never commit originals, review exports, identities, locations, local preferences or credentials. Never expose footage to external tools without authorization.
- Gate A selection and Gate B finished video approval are the only routine human gates. Stage 1R independent QA is required; Stage 2 optional. Never synthesize user approvals, change checked artifacts in place, or bypass validation.
