# Dyson swarm Codex harness (prototype, not launched)

Written 2026-11-27 by Grok Bot. Research only: no design round has been run with this.

## Shape
One Codex session is the lead (orchestrator). It plans, keeps the living spec, and spawns
narrow Codex subagents with the built-in `spawn_agent` / `wait_agent` / `send_message` /
`followup_task` / `interrupt_agent` / `list_agents` tools (probed working on codex-cli 0.171.0).
Grok Bot only launches the lead, watches it, restarts it from state files, and reports to Jason.

```
Jason -> Grok Bot (launch, watchdog, report) -> LEAD (gpt-6.2-astra xhigh)
                                                  |-- physicist   (astra high)
                                                  |-- cad_engineer (astra high)
                                                  |-- bom_logistics (astra high)
                                                  |-- source_scout (luna high, read-heavy)
                                                  |-- eval_keeper (astra high)
                                                  '-- red_team    (astra xhigh, no edits)
```

## Files
- `ORCHESTRATOR.md`   lead prompt (the loop, delegation recipe, gates, budgets)
- `codex-agents/*.toml` custom subagent roles (Codex custom-agent schema: name, description,
  developer_instructions, model, model_reasoning_effort)
- `state/SPEC.md`        living spec: goal, hard rules, accepted baseline numbers (lead owns)
- `state/requirements.json` pass/fail ledger, one entry per requirement/blocker (lead flips `passes` only after gates)
- `state/PROGRESS.md`    append-only log; any fresh lead reads it first
- `state/DECISIONS.md`   what was chosen, rejected, and why
- `report_schema.json`   `--output-schema` for the lead's final message

## How it would be launched (do not run until Jason OKs a round)
Custom agents in a project `.codex/agents/` load only for trusted projects. Probe result:
without trust they are invisible (`PROBE_ECHO_MISSING`); with `codex exec --trust` they load.
`--trust` persists in ~/.codex/config.toml, so ask before using it on /workspace/dyson-swarm.
Activation step (once approved): copy `codex-agents/*.toml` to `/workspace/dyson-swarm/.codex/agents/`
and add `/workspace/dyson-swarm/.codex/config.toml` with:

```toml
[agents]
max_concurrent_threads_per_session = 5   # at most 5 open; at most 2 heavy CPU jobs (lead rule)
default_subagent_model = "gpt-6.2-astra"
default_subagent_reasoning_effort = "high"
```

Lead launch (same flags as today's go.sh, plus xhigh, trust, schema; NOT --ephemeral:
the probe showed a spawn error under --ephemeral because subagent threads need a saved rollout):

```bash
cd /workspace/dyson-swarm && nohup codex exec --skip-git-repo-check --trust -C /workspace/dyson-swarm \
  -m gpt-6.2-astra -c model_reasoning_effort=xhigh --sandbox workspace-write \
  -c sandbox_workspace_write.network_access=true --add-dir /tmp \
  --output-schema harness/report_schema.json --json --color never \
  -o harness/state/LEAD-last.md - < harness/ORCHESTRATOR.md > harness/state/LEAD.jsonl 2> harness/state/LEAD.err &
```
If the lead dies: `codex exec resume <thread id> "Resume: re-read harness/state/PROGRESS.md and continue"`,
or start a fresh lead; it rebuilds context from state/ files alone.
