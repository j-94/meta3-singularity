# High Accuracy Retrieval & Skill Storage Protocol

## The Concept
To achieve **High Accuracy Retrieval**, we move beyond simple text matching and use **Vector Embeddings**. 
To **Store Successful States**, we "Crystalize" them into **Skill Artifacts**.

## The Architecture
1.  **The Trace (`trace/receipts.jsonl`)**: The raw stream of consciousness.
2.  **The Learner (`scripts/skill_learn.py`)**: A process that extracts "Gold" from the Trace.
3.  **The Vector Memory (`scripts/vector_resolve.py`)**: A semantic search engine that finds the right Skill for a vague User Query.

## How to Use It

### 1. Perform a Task
Just use the engine normally.
```bash
curl -X POST localhost:8080/nstar/run -d '{"task": "Deploy Docker Container"}'
```

### 2. Crystalize a Skill (The "Save Game")
When you see a Run ID you like (e.g., `run_999`), Crystalize it:
```bash
python3 scripts/skill_learn.py --run_id run_999
```
*Result:* A file `skills/DEPLOY_SKILL_run_999.json` is created.

### 3. Retrieve with High Accuracy
Ask a vague question. The Logic will find the Skill.
```bash
python3 scripts/vector_resolve.py --query "help me spin up a container"
```
*Result:*
```json
[
  {
    "task": "[SKILL] DEPLOY_SKILL: Standardized capability to Deploy Docker Container",
    "score": 0.85,
    "type": "skill"
  }
]
```

## The "Grand Unification" Benefit
The `nstar.rs` Kernel calls this subsystem automatically on `/v1/context/resolve`.
You don't need to manually run scripts. The **Engine** thinks in Vectors now.
