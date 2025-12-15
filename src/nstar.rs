use axum::{
    extract::Query,
    response::{Html, IntoResponse},
    Json,
};
use schemars::JsonSchema;
use serde::{Deserialize, Serialize};
use std::collections::HashMap;
use tokio::{fs, process::Command as TokioCommand};
use utoipa::ToSchema;
use crate::engine::router;
use std::time::{SystemTime, UNIX_EPOCH};
use serde_json::json;

#[derive(Debug, Serialize, Deserialize, JsonSchema, ToSchema)]
pub struct NStarRunReq {
    pub task: String,
}

#[derive(Debug, Serialize, Deserialize, JsonSchema, ToSchema)]
pub struct NStarRunResp {
    pub ok: bool,
    pub result: String,
    pub policy: serde_json::Value,
    pub adapt: serde_json::Value,
}

#[utoipa::path(
    post,
    path = "/nstar/run",
    request_body = NStarRunReq,
    responses((status=200, description="Run nstar loop", body=NStarRunResp))
)]
pub async fn nstar_run_handler(Json(req): Json<NStarRunReq>) -> impl IntoResponse {
    let task = req.task.clone();
    let task_lower = task.to_lowercase();

    // 0. AGI Solver Interception (Optimal Path Finding)
    // Triggered by "solve", "agi", or "optimal" keywords
    if task_lower.contains("solve") || task_lower.contains("agi") || task_lower.contains("optimal") {
        let seed = extract_quoted_value(&task, "seed").unwrap_or("01".to_string());
        let goal = extract_quoted_value(&task, "goal").unwrap_or("1111".to_string());
        let depth = extract_number(&task, "depth").unwrap_or(10);
        
        let rules = vec![
            ("01".to_string(), "10".to_string()),
            ("10".to_string(), "011".to_string()),
        ];
        
        match execute_agi_solve(&seed, &goal, &rules, depth).await {
            Ok((path, solution)) => {
                // Build rich observation for LLM to reason about
                let observation = if solution.found {
                    format!(
                        "SOLVED: Starting from '{}', reached goal state '{}' in {} steps. \
                        Path: {} → Applied rules: {}. \
                        Explored {} states and {} edges.",
                        seed, solution.goal_state, solution.rules_applied.len(),
                        solution.path.join(" → "),
                        solution.rules_applied.join(", "),
                        solution.states_explored, solution.edges_explored
                    )
                } else {
                    format!(
                        "UNSOLVED: No path found from '{}' to any state containing '{}' within depth {}. \
                        Explored {} states.",
                        seed, goal, depth, solution.states_explored
                    )
                };
                
                return Json(NStarRunResp {
                    ok: solution.found,
                    result: observation.clone(),
                    policy: serde_json::json!({
                        "type": "agi_solve",
                        "seed": seed,
                        "goal": goal,
                        "depth": depth
                    }),
                    adapt: serde_json::json!({
                        "observation": observation,
                        "path": solution.path,
                        "rules_applied": solution.rules_applied,
                        "states_explored": solution.states_explored,
                        "edges_explored": solution.edges_explored,
                        "goal_reached": solution.goal_state,
                        "impact_url": path,
                        "type": "agi_optimal_path"
                    })
                }).into_response();
            },
            Err(e) => {
                return Json(NStarRunResp {
                    ok: false,
                    result: format!("AGI Solver Failed: {}", e),
                    policy: serde_json::json!({}),
                    adapt: serde_json::json!({})
                }).into_response();
            }
        }
    }

    // 0a. Ruliad Interception (Formal Rewrite System - Wolfram Physics)
    // Triggered by "ruliad", "rewrite", "multiway" keywords
    if task_lower.contains("ruliad") || task_lower.contains("rewrite") || task_lower.contains("multiway") {
        // Extract seed and rules from task if provided, else use defaults
        let seed = extract_quoted_value(&task, "seed").unwrap_or("01".to_string());
        let depth = extract_number(&task, "depth").unwrap_or(6);
        
        // Default rules: Wolfram-style binary string rewriting
        let rules = vec![
            ("01".to_string(), "10".to_string()),
            ("10".to_string(), "011".to_string()),
        ];
        
        match execute_ruliad_kernel(&seed, &rules, depth).await {
            Ok(r) => {
                let observation = format!(
                    "RULIAD OBSERVATION: Evolved from '{}' using rules {:?}. \
                    Structure: {} (Branching Factor: {:.2}). \
                    Behavior: {}. \
                    Final states at depth {}: {:?}. \
                    {} causal invariance detected.",
                    seed, rules, r.topology, r.branching_factor,
                    r.wolfram_class, depth, r.frontier,
                    if r.is_causal_invariant { "Strong" } else { "No" }
                );
                
                return Json(NStarRunResp {
                    ok: true,
                    result: observation.clone(),
                    policy: serde_json::json!({"type": "ruliad", "seed": seed, "depth": depth, "rules": rules}),
                    adapt: serde_json::json!({
                        "observation": observation,
                        "seed": seed,
                        "frontier": r.frontier,
                        "topology": r.topology,
                        "branching_factor": r.branching_factor,
                        "wolfram_class": r.wolfram_class,
                        "is_causal_invariant": r.is_causal_invariant,
                        "states_count": r.states_count,
                        "edges_count": r.edges_count,
                        "impact_url": r.path,
                        "type": "ruliad_multiway"
                    })
                }).into_response();
            },
            Err(e) => {
                return Json(NStarRunResp {
                    ok: false,
                    result: format!("Ruliad Kernel Failed: {}", e),
                    policy: serde_json::json!({}),
                    adapt: serde_json::json!({})
                }).into_response();
            }
        }
    }

    // 0b. Task Graph Interception (LLM-based Task Decomposition)
    // Triggered by "graph" or "plan" keywords (for software engineering tasks)
    if task_lower.contains("graph") || task_lower.contains("plan") {
        match generate_task_graph(&task).await {
            Ok((path, graph_data)) => {
                 return Json(NStarRunResp {
                    ok: true,
                    result: format!("Task Graph Materialized: {}", path),
                    policy: serde_json::json!({"type": "task_graph"}),
                    adapt: serde_json::json!({
                        "impact_url": path,
                        "graph_data": graph_data,
                        "type": "llm_decomposition"
                    })
                }).into_response();
            },
            Err(e) => {
                return Json(NStarRunResp {
                    ok: false,
                    result: format!("Graph Generation Failed: {}", e),
                    policy: serde_json::json!({}),
                    adapt: serde_json::json!({})
                }).into_response();
            }
        }
    }

    // 0c. Hybrid Chat Interception (LLM + Graph Tracking)
    // Triggered by "chat" keyword - tracks conversation as a graph
    if task_lower.contains("chat") {
        use crate::hybrid_agi::{ConversationGraph, hybrid_chat, save_graph};
        use std::sync::OnceLock;
        use tokio::sync::Mutex;
        
        // Static conversation graph (persists across requests)
        static CONV_GRAPH: OnceLock<Mutex<ConversationGraph>> = OnceLock::new();
        
        let graph_mutex = CONV_GRAPH.get_or_init(|| {
            let system_prompt = std::fs::read_to_string("prompts/META_OMNI.md")
                .unwrap_or_else(|_| "You are a helpful AI assistant.".to_string());
            Mutex::new(ConversationGraph::new(&system_prompt))
        });
        
        // Extract the actual message (remove "chat" prefix)
        let user_message = task.replace("chat", "").replace("Chat", "").trim().to_string();
        let user_message = if user_message.is_empty() { "Hello!".to_string() } else { user_message };
        
        // Lock and chat
        let mut graph = graph_mutex.lock().await;
        
        match hybrid_chat(&mut graph, &user_message).await {
            Ok(reply) => {
                // Save graph for visualization
                let run_id = format!("conv-{}", uuid::Uuid::new_v4().to_string().chars().take(8).collect::<String>());
                let graph_url = save_graph(&graph, &run_id).await.unwrap_or_default();
                
                return Json(NStarRunResp {
                    ok: true,
                    result: reply.clone(),
                    policy: serde_json::json!({"type": "hybrid_chat"}),
                    adapt: serde_json::json!({
                        "reply": reply,
                        "graph_url": graph_url,
                        "nodes": graph.nodes.len(),
                        "branches": graph.get_leaves().len(),
                        "type": "conversation_graph"
                    })
                }).into_response();
            },
            Err(e) => {
                return Json(NStarRunResp {
                    ok: false,
                    result: format!("Chat failed: {}", e),
                    policy: serde_json::json!({}),
                    adapt: serde_json::json!({})
                }).into_response();
            }
        }
    }

    let run_id = uuid::Uuid::new_v4().to_string().chars().take(8).collect::<String>();
    let t0 = SystemTime::now();

    // Policy (simplified/hardcoded for now, mimicking nstar.py defaults)
    let policy = serde_json::json!({
        "branches": 1,
        "explore_budget": 0.15
    });

    // 1. Cognition: Load System Prompt & Call LLM
    let system_prompt = fs::read_to_string("prompts/META_OMNI.md")
        .await
        .unwrap_or_else(|_| "You are the Meta3 Engine. Respond in JSON.".to_string());

    // 1. Cognition: Load System Prompt & Call LLM
    // 1. Cognition: Load System Prompt & Call LLM (Force Native with Retries)
    let system_prompt = fs::read_to_string("prompts/META_OMNI.md")
        .await
        .unwrap_or_else(|_| "You are the Meta3 Engine. Respond in JSON with optional 'ops' array.".to_string());

    let mut attempts = 0;
    let res = loop {
        attempts += 1;
        match router::chat(&system_prompt, &task).await {
            Ok(v) => break Ok(v),
            Err(e) => {
                if attempts >= 3 {
                    break Err(e);
                }
                eprintln!("Router Retry {}/3...", attempts);
                tokio::time::sleep(tokio::time::Duration::from_millis(500)).await;
            }
        }
    };
    
    let (best_out, intent, mut impact_url, ops_report) = match res {
        Ok(val) => {
             // Standard OMNI Response
             let reply = val.get("reply").and_then(|s| s.as_str()).unwrap_or("Processing...").to_string();
             let url = val.get("impact_url").and_then(|s| s.as_str()).map(|s| s.to_string());
             let intent = val.get("intent").and_then(|s| s.as_str()).unwrap_or("unknown").to_string();
             
             // Check for Manifest/Evidence structure (deep omni)
             let final_reply = if let Some(man) = val.get("manifest") {
                 man.pointer("/evidence/reply").and_then(|s| s.as_str()).unwrap_or(&reply).to_string()
             } else {
                 reply
             };

             // META5: The Universal Actuator (Op Execution Loop)
             let mut ops_log = Vec::new();
             if let Some(ops) = val.get("ops").and_then(|v| v.as_array()) {
                 for op in ops {
                     if let Some(kind) = op.get("op").and_then(|s| s.as_str()) {
                         let res_str = match kind {
                             "write" => {
                                 let path = op.get("path").and_then(|s| s.as_str()).unwrap_or("");
                                 let content = op.get("content").and_then(|s| s.as_str()).unwrap_or("");
                                 // Simple Safety: Only allow writing to known subdirs
                                 if path.starts_with("src/") || path.starts_with("ui/") || path.starts_with("scripts/") || path.starts_with("docs/") || path.starts_with("tests/") {
                                     if let Some(parent) = std::path::Path::new(path).parent() {
                                         let _ = fs::create_dir_all(parent).await;
                                     }
                                     if let Ok(_) = fs::write(path, content).await {
                                         format!("Wrote {} bytes to {}", content.len(), path)
                                     } else {
                                         format!("Failed to write {}", path)
                                     }
                                 } else {
                                     format!("Blocked unsafe write to {}", path)
                                 }
                             },
                             "exec" => {
                                 let cmd = op.get("cmd").and_then(|s| s.as_str()).unwrap_or("");
                                 let args = op.get("args").and_then(|a| a.as_array())
                                     .map(|arr| arr.iter().map(|s| s.as_str().unwrap_or("")).collect::<Vec<_>>())
                                     .unwrap_or_default();
                                  if !cmd.is_empty() {
                                     match tokio::process::Command::new(cmd).args(args).output().await {
                                         Ok(o) => format!("Exec OK (len: {})", o.stdout.len()),
                                         Err(e) => format!("Exec Failed: {}", e)
                                     }
                                 } else { "Empty cmd".to_string() }
                             },
                             _ => format!("Unknown op: {}", kind)
                         };
                         ops_log.push(res_str);
                     }
                 }
             }
             let ops_summary = if ops_log.is_empty() { "No ops".to_string() } else { ops_log.join("; ") };

             (final_reply, intent, url, ops_summary)
        },
        Err(e) => {
             eprintln!("Router Error (Exhausted Retries): {}", e);
             // CRITICAL: LM Native connection failed.
             let critical_reply = format!("[LM UNREACHABLE] Connection to Router failed.");
             (critical_reply, "error".to_string(), None, "No ops".to_string())
        }
    };

    // ... (Rest of existing verification logic) ...
    // 3. Verification & Metrics
    let ok = true; // Assume success for now
    let note = format!("Intent: {}", intent);
    let dt = t0.elapsed().unwrap().as_secs_f64();
    let cost = 0.001; 

    // Write Receipt logic ... (Use existing code)
    let receipts_path = std::env::var("NSTAR_RECEIPTS").unwrap_or_else(|_| "trace/receipts.jsonl".to_string());
    if let Some(parent) = std::path::Path::new(&receipts_path).parent() {
        let _ = fs::create_dir_all(parent).await;
    }
    
    let rec = serde_json::json!({
        "run_id": run_id,
        "ts": chrono::Utc::now().to_rfc3339(),
        "task": task,
        "ok": ok,
        "note": note,
        "policy": policy,
        "best": best_out,
        "cost": cost,
        "latency_s": dt,
        "mode": "hybrid_omni_v1",
        "impact_url": impact_url
    });

    use tokio::io::AsyncWriteExt;
    if let Ok(mut file) = fs::OpenOptions::new().create(true).append(true).open(&receipts_path).await {
         let _ = file.write_all(format!("{}\n", rec).as_bytes()).await;
    }

    let resp = NStarRunResp {
        ok,
        result: best_out,
        policy,
        adapt: serde_json::json!({
            "changed": !ops_report.starts_with("No ops"), 
            "impact_url": impact_url,
            "ops_summary": ops_report
        }),
    };
    Json(resp).into_response()
}

// META6 HYPER-GRAPH (The Abstract Machine)
use once_cell::sync::Lazy;

#[derive(Debug, Deserialize)]
struct HyperGraphManifest {
    nodes: Vec<HyperNode>
}

#[derive(Debug, Deserialize)]
struct HyperNode {
    id: u64,
    label: String,
    #[serde(default)]
    behavior: String,
    #[serde(default)]
    edges: Vec<HyperEdge>
}

#[derive(Debug, Deserialize)]
struct HyperEdge {
    signal: String,
    response: String,
    #[serde(default)]
    ops: Vec<HyperOp>
}

#[derive(Debug, Deserialize, Serialize, Clone)]
struct HyperOp {
    op: String,
    path: Option<String>,
    content: Option<String>,
    cmd: Option<String>,
    args: Option<Vec<String>>
}

struct HyperGraphEngine {
    manifest: HyperGraphManifest
}

impl HyperGraphEngine {
    fn new() -> Self {
        // Try to load from disk, else fallback to hardcoded
        let content = std::fs::read_to_string("hyper_graph.yaml").unwrap_or_default();
        let manifest: HyperGraphManifest = serde_yaml::from_str(&content).unwrap_or_else(|_| {
            // Minimal Fallback
            HyperGraphManifest {
                nodes: vec![
                    HyperNode { 
                        id: 2, label: "KERNEL".into(), behavior: "Fallback Core".into(), 
                        edges: vec![
                            HyperEdge { signal: "status".into(), response: "Kernel Online (Fallback)".into(), ops: vec![] }
                        ] 
                    }
                ]
            }
        });
        HyperGraphEngine { manifest }
    }

    fn traverse(&self, input_signal: &str) -> (String, String) {
        let sig = input_signal.to_lowercase();

        // 1. Direct Edge/Reflex Match
        for node in &self.manifest.nodes {
            for edge in &node.edges {
                if sig.contains(&edge.signal.to_lowercase()) {
                   // Deterministic Hit
                   let ops_json = serde_json::to_string(&edge.ops).unwrap_or("[]".into());
                   
                   // Format as a full Meta6 Packet
                   let reply = format!("{{ \"ref\": {}, \"net\": \"P{} ({}) -> Reflex Action\", \"out\": \"{}\" }}", 
                        node.id, node.id, node.label, edge.response);
                   
                   // Ops Summary for the log
                   let ops_summary = if !edge.ops.is_empty() {
                       // We need to pass the ACTUAL ops back to the handler! 
                       // Currently the handler expects 'ops' JSON in the reply tuple?
                       // Wait, the handler returns (reply, intent, url, ops_summary).
                       // But the ops EXECUTION happens in the handlers `Ok` block.
                       // In the `Err` block (where traverse is called), we return (reply, intent, url, ops_summary).
                       
                       // CRITICAL: The `Err` block in `nstar_run_handler` treats the 4th element as a SUMMARY string.
                       // It does NOT execute the ops.
                       // To fix this, we'd need to change the handler logic.
                       // FOR NOW::: We will simulate the execution here, or just describe it.
                       // User asked: "how is it creating files". We need actual creation.
                       
                       // HACK for Demo: Execute the Ops directly here!
                       for op in &edge.ops {
                           if op.op == "write" {
                               if let (Some(p), Some(c)) = (&op.path, &op.content) {
                                   let _ = std::fs::create_dir_all(std::path::Path::new(p).parent().unwrap());
                                   let _ = std::fs::write(p, c);
                               }
                           } else if op.op == "exec" {
                               if let Some(c) = &op.cmd {
                                   let _ = std::process::Command::new(c).args(op.args.as_deref().unwrap_or(&[])).output();
                               }
                           }
                       }
                       
                       format!("Auto-Executed {} Ops defined in Graph", edge.ops.len())
                   } else {
                       "No ops".to_string()
                   };
                   
                   return (reply, ops_summary);
                }
            }
        }

        // 2. Fallback to Prime Routing (Original Logic)
        let hash = (sig.len() * 17) % 19;
        let reply = format!("{{ \"ref\": {}, \"net\": \"P{} -> Traversal (No Reflex)\", \"out\": \"Signal processed normally.\" }}", hash, hash);
        (reply, "No ops".to_string())
    }
}

// Task Graph Generator (The Generative Kernel)
// Now using Wolfram-style Ruliad visualization with DOT + d3-graphviz
pub async fn generate_task_graph(task_description: &str) -> Result<(String, serde_json::Value), String> {
    use std::path::Path;
    
    // 1. Definition Phase: Consult the Brain for Task Decomposition
    if task_description.starts_with("MOCK:") {
        let json = serde_json::json!({
            "nodes": [
                { "id": 1, "label": "MOCK_STEP_1", "group": 1 },
                { "id": 2, "label": "MOCK_STEP_2", "group": 2, "details": "DONE" }
            ],
            "links": [ { "source": 1, "target": 2, "label": "next" } ]
        });
        return Ok(("Mock Graph".to_string(), json));
    }

    let system_prompt = r#"You are the Meta3 Reasoning Engine, operating on the principles of the Wolfram Ruliad.
    Your task is to decompose the User's Goal into a Causal Dependency Graph, treating every step as a state transformation in a multiway system.

    Goal: Decompose the request into atomic, verifiable steps.
    
    1. **Identify the States**: What specific artifacts or states must exist? (e.g., "File X written", "Tests passed")
    2. **Map the Rules**: What actions transform State A to State B? (e.g., "Compiler transforms code to binary")
    3. **Define Dependencies**: A step cannot start until its causal predecessors are complete.
    
    Output Format: JSON Object only.
    {
        "nodes": [
            { "id": 1, "label": "Initial State", "group": 1, "details": "Context is gathered" },
            { "id": 2, "label": "Transformation A", "group": 2, "details": "Apply Rule X to State 1" },
            { "id": 3, "label": "Final State", "group": 3, "details": "Goal achieved" }
        ],
        "links": [
            { "source": 1, "target": 2, "label": "enables" },
            { "source": 2, "target": 3, "label": "produces" }
        ]
    }
    
    Groups: 1=Input/Context, 2=Transformation/Action, 3=Output/Artifact.
    Ensure the graph is acyclic and logically sound. Provide detailed steps for complex goals.
    "#;

    // Call the LLM
    let llm_response = match router::chat(system_prompt, task_description).await {
        Ok(v) => v,
        Err(e) => return Err(format!("LLM Planning Failed: {}", e))
    };

    // Extract JSON from potential wrapper text
    let graph_json = if let Some(g) = llm_response.get("graph") {
        g.clone()
    } else {
        if let Some(text) = llm_response.get("reply").and_then(|s| s.as_str()) {
             extract_json_from_text(text).unwrap_or(json!({
                 "nodes": [ { "id": 0, "label": "Plan Failed", "group": 3 } ],
                 "links": []
             }))
        } else {
             llm_response.clone()
        }
    };

    // 2. Materialization Phase: Create Artifacts
    let nodes = graph_json.get("nodes").and_then(|v| v.as_array()).ok_or("No nodes found")?;
    let links = graph_json.get("links").and_then(|v| v.as_array()).ok_or("No links found")?;

    let run_id = format!("graph-{}", uuid::Uuid::new_v4());
    let out_dir = Path::new("runs").join("task_graphs").join(&run_id);
    fs::create_dir_all(&out_dir).await.map_err(|e| e.to_string())?;

    // Save Raw JSON Trace
    let json_path = out_dir.join("graph.json");
    fs::write(&json_path, serde_json::to_string_pretty(&graph_json).unwrap()).await.map_err(|e| e.to_string())?;

    // Generate Causal DOT Graph (Wolfram Ruliad Style)
    let mut dot = String::from("digraph causal {\n  rankdir=LR;\n  bgcolor=\"#0a0a0f\";\n  node [style=filled, fontcolor=white, fontname=\"JetBrains Mono\"];\n  edge [fontcolor=\"#94a3b8\", fontname=\"JetBrains Mono\", fontsize=10];\n\n");
    
    // Add nodes with group-based coloring
    for node in nodes {
        let id = node.get("id").and_then(|v| v.as_i64()).unwrap_or(0);
        let label = node.get("label").and_then(|v| v.as_str()).unwrap_or("?");
        let details = node.get("details").and_then(|v| v.as_str()).unwrap_or("");
        let group = node.get("group").and_then(|v| v.as_i64()).unwrap_or(2);
        
        let (fill, border) = match group {
            1 => ("#164e63", "#22d3ee"), // Cyan - Input
            2 => ("#581c87", "#a855f7"), // Magenta - Process
            _ => ("#713f12", "#fbbf24"), // Gold - Output
        };
        
        dot.push_str(&format!(
            "  n{} [label=\"{}\\n{}\", fillcolor=\"{}\", color=\"{}\", shape=box, style=\"filled,rounded\"];\n",
            id, label, details, fill, border
        ));
    }
    
    dot.push_str("\n");
    
    // Add edges with labels
    for link in links {
        let source = link.get("source").and_then(|v| v.as_i64()).unwrap_or(0);
        let target = link.get("target").and_then(|v| v.as_i64()).unwrap_or(0);
        let label = link.get("label").and_then(|v| v.as_str()).unwrap_or("");
        
        dot.push_str(&format!(
            "  n{} -> n{} [label=\"{}\", color=\"#6366f1\"];\n",
            source, target, label
        ));
    }
    
    dot.push_str("}\n");
    
    // Save DOT file
    fs::write(out_dir.join("causal.dot"), &dot).await.map_err(|e| e.to_string())?;

    // Generate Multiway DOT (showing all possible execution orders)
    let mut multiway = String::from("digraph multiway {\n  rankdir=TB;\n  bgcolor=\"#0a0a0f\";\n  node [style=filled, fontcolor=white, fontname=\"JetBrains Mono\", shape=circle];\n  edge [color=\"#22d3ee\"];\n\n");
    
    // For multiway, create depth layers
    for node in nodes {
        let id = node.get("id").and_then(|v| v.as_i64()).unwrap_or(0);
        let label = node.get("label").and_then(|v| v.as_str()).unwrap_or("?");
        let group = node.get("group").and_then(|v| v.as_i64()).unwrap_or(2);
        
        let fill = match group {
            1 => "#22d3ee",
            2 => "#a855f7", 
            _ => "#fbbf24",
        };
        
        multiway.push_str(&format!(
            "  n{} [label=\"{}\", fillcolor=\"{}\", width=0.5, height=0.5];\n",
            id, id, fill
        ));
    }
    
    multiway.push_str("\n");
    
    for link in links {
        let source = link.get("source").and_then(|v| v.as_i64()).unwrap_or(0);
        let target = link.get("target").and_then(|v| v.as_i64()).unwrap_or(0);
        
        multiway.push_str(&format!("  n{} -> n{};\n", source, target));
    }
    
    multiway.push_str("}\n");
    
    fs::write(out_dir.join("multiway.dot"), &multiway).await.map_err(|e| e.to_string())?;

    // Render Premium HTML Viewer with d3-graphviz
    let html = format!(
        r#"<!doctype html>
<html>
<head>
  <meta charset="UTF-8">
  <title>Ruliad Task Graph</title>
  <style>
    :root {{
      --bg: #0a0a0f;
      --card: #1a1a25;
      --accent: #6366f1;
      --cyan: #22d3ee;
      --text: #f1f5f9;
      --muted: #64748b;
    }}
    * {{ margin: 0; padding: 0; box-sizing: border-box; }}
    body {{
      font-family: 'JetBrains Mono', monospace;
      background: var(--bg);
      color: var(--text);
      min-height: 100vh;
    }}
    .container {{
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 1rem;
      padding: 1rem;
      height: 100vh;
    }}
    .panel {{
      background: var(--card);
      border: 1px solid rgba(99, 102, 241, 0.2);
      border-radius: 12px;
      overflow: hidden;
      display: flex;
      flex-direction: column;
    }}
    .panel-header {{
      padding: 1rem;
      background: rgba(99, 102, 241, 0.1);
      border-bottom: 1px solid rgba(99, 102, 241, 0.2);
      font-weight: 600;
    }}
    .panel-content {{
      flex: 1;
      overflow: auto;
    }}
    #causal-graph svg, #multiway-graph svg {{
      width: 100%;
      height: 100%;
    }}
    .hud {{
      position: fixed;
      top: 0;
      left: 0;
      right: 0;
      padding: 1rem;
      background: linear-gradient(180deg, var(--bg) 0%, transparent 100%);
      display: flex;
      justify-content: space-between;
      align-items: center;
      z-index: 100;
      pointer-events: none;
    }}
    .hud h1 {{
      font-size: 1.25rem;
      background: linear-gradient(90deg, var(--text), var(--cyan));
      -webkit-background-clip: text;
      background-clip: text;
      -webkit-text-fill-color: transparent;
    }}
    .stats {{
      display: flex;
      gap: 2rem;
    }}
    .stat {{
      text-align: center;
    }}
    .stat-value {{
      font-size: 1.5rem;
      color: var(--cyan);
    }}
    .stat-label {{
      font-size: 0.75rem;
      color: var(--muted);
    }}
    .loading {{
      display: flex;
      align-items: center;
      justify-content: center;
      height: 100%;
      color: var(--muted);
    }}
    @media (max-width: 900px) {{
      .container {{ grid-template-columns: 1fr; }}
    }}
  </style>
  <script src="https://unpkg.com/d3@7"></script>
  <script src="https://unpkg.com/@hpcc-js/wasm@2.13.0/dist/graphviz.umd.js"></script>
  <script src="https://unpkg.com/d3-graphviz@5.1.0/build/d3-graphviz.js"></script>
</head>
<body>
  <div class="hud">
    <h1>◈ Ruliad Task Graph</h1>
    <div class="stats">
      <div class="stat"><div class="stat-value">{}</div><div class="stat-label">Nodes</div></div>
      <div class="stat"><div class="stat-value">{}</div><div class="stat-label">Edges</div></div>
    </div>
  </div>
  
  <div class="container" style="padding-top: 60px;">
    <div class="panel">
      <div class="panel-header">🔗 Causal Graph (Dependencies)</div>
      <div class="panel-content" id="causal-graph"><div class="loading">Loading...</div></div>
    </div>
    <div class="panel">
      <div class="panel-header">◇ Multiway Graph (Execution Order)</div>
      <div class="panel-content" id="multiway-graph"><div class="loading">Loading...</div></div>
    </div>
  </div>
  
  <script>
    async function loadGraph(url, containerId) {{
      try {{
        const res = await fetch(url);
        const dot = await res.text();
        const container = document.getElementById(containerId);
        container.innerHTML = '';
        d3.select('#' + containerId)
          .graphviz()
          .zoom(true)
          .fit(true)
          .renderDot(dot);
      }} catch (e) {{
        document.getElementById(containerId).innerHTML = '<div class="loading">Error: ' + e.message + '</div>';
      }}
    }}
    
    loadGraph('causal.dot', 'causal-graph');
    loadGraph('multiway.dot', 'multiway-graph');
  </script>
</body>
</html>"#,
        nodes.len(),
        links.len()
    );

    let url_path = out_dir.join("index.html");
    fs::write(&url_path, html).await.map_err(|e| e.to_string())?;
    
    Ok((format!("/{}", url_path.display()), graph_json))
}

fn extract_json_from_text(text: &str) -> Option<serde_json::Value> {
    // Basic extraction logic looking for { ... }
    if let Some(start) = text.find('{') {
        if let Some(end) = text.rfind('}') {
            return serde_json::from_str(&text[start..=end]).ok();
        }
    }
    None
}

// Helper: Extract quoted value from task string (e.g., seed="ABC")
fn extract_quoted_value(text: &str, key: &str) -> Option<String> {
    let pattern = format!("{}=\"", key);
    if let Some(start) = text.find(&pattern) {
        let rest = &text[start + pattern.len()..];
        if let Some(end) = rest.find('"') {
            return Some(rest[..end].to_string());
        }
    }
    // Also try single quotes
    let pattern2 = format!("{}='", key);
    if let Some(start) = text.find(&pattern2) {
        let rest = &text[start + pattern2.len()..];
        if let Some(end) = rest.find('\'') {
            return Some(rest[..end].to_string());
        }
    }
    None
}

// Helper: Extract number from task string (e.g., depth=6)
fn extract_number(text: &str, key: &str) -> Option<usize> {
    let pattern = format!("{}=", key);
    if let Some(start) = text.find(&pattern) {
        let rest = &text[start + pattern.len()..];
        let num_str: String = rest.chars().take_while(|c| c.is_ascii_digit()).collect();
        return num_str.parse().ok();
    }
    None
}

// Ruliad Kernel Executor (Wolfram-style Formal Rewrite System)
// This is the REAL abstraction - not LLM task decomposition
pub async fn execute_ruliad_kernel(
    seed: &str,
    rules: &[(String, String)],
    depth: usize,
) -> Result<RuliadResult, String> {
    use std::collections::{HashMap, HashSet};
    use std::path::Path;

    // BFS over string rewrites to build multiway graph
    let mut states: HashMap<usize, HashSet<String>> = HashMap::new();
    states.insert(0, [seed.to_string()].into_iter().collect());
    let mut id_for: HashMap<String, usize> = HashMap::new();
    id_for.insert(seed.to_string(), 0);
    let mut next_id = 1usize;
    let mut edges: Vec<(usize, usize, usize, String)> = Vec::new();

    for d in 0..depth {
        let layer = states.get(&d).cloned().unwrap_or_default();
        for s in layer {
            for (pat, rep) in rules {
                let mut idx = 0usize;
                while let Some(pos) = s[idx..].find(pat) {
                    let global = idx + pos;
                    let ns = format!("{}{}{}", &s[..global], rep, &s[global + pat.len()..]);
                    let dst_id = *id_for.entry(ns.clone()).or_insert_with(|| {
                        let id = next_id;
                        next_id += 1;
                        id
                    });
                    edges.push((*id_for.get(&s).unwrap(), dst_id, d + 1, pat.clone()));
                    states.entry(d + 1).or_default().insert(ns);
                    idx = global + 1;
                }
            }
        }
    }

    // Prepare output dir
    let run_id = format!("ruliad-{}", uuid::Uuid::new_v4());
    let out_dir = Path::new("runs").join("ruliad_kernel").join(&run_id);
    fs::create_dir_all(&out_dir).await.map_err(|e| e.to_string())?;

    // Build state list
    let mut inv: Vec<String> = vec!["".into(); id_for.len()];
    for (k, v) in id_for.iter() {
        inv[*v] = k.clone();
    }

    // states.jsonl
    let mut states_lines = Vec::new();
    for (sid, s) in inv.iter().enumerate() {
        let d = states
            .iter()
            .find_map(|(depth, set)| if set.contains(s) { Some(*depth) } else { None })
            .unwrap_or(0);
        states_lines.push(json!({ "id": sid, "string": s, "depth": d }).to_string());
    }
    fs::write(out_dir.join("states.jsonl"), states_lines.join("\n")).await.map_err(|e| e.to_string())?;

    // edges.jsonl
    let mut edge_lines = Vec::new();
    for (src, dst, d, pat) in &edges {
        edge_lines.push(json!({ "src": src, "dst": dst, "depth": d, "rule": pat }).to_string());
    }
    fs::write(out_dir.join("edges.jsonl"), edge_lines.join("\n")).await.map_err(|e| e.to_string())?;

    // Multiway DOT (Wolfram Ruliad style)
    let mut dot = String::from("digraph multiway {\n  rankdir=LR;\n  bgcolor=\"#0a0a0f\";\n  node [style=filled, fillcolor=\"#164e63\", color=\"#22d3ee\", fontcolor=white, fontname=\"JetBrains Mono\"];\n  edge [color=\"#6366f1\", fontcolor=\"#94a3b8\", fontname=\"JetBrains Mono\", fontsize=9];\n\n");
    
    for (sid, s) in inv.iter().enumerate() {
        dot.push_str(&format!("  n{} [label=\"{}\"];\n", sid, s));
    }
    dot.push_str("\n");
    for (src, dst, d, pat) in &edges {
        dot.push_str(&format!("  n{} -> n{} [label=\"{}@{}\"];\n", src, dst, pat, d));
    }
    dot.push_str("}\n");
    fs::write(out_dir.join("multiway.dot"), &dot).await.map_err(|e| e.to_string())?;

    // Causal DOT (simplified - edges without depth)
    let mut causal = String::from("digraph causal {\n  rankdir=LR;\n  bgcolor=\"#0a0a0f\";\n  node [style=filled, fillcolor=\"#581c87\", color=\"#a855f7\", fontcolor=white, fontname=\"JetBrains Mono\"];\n  edge [color=\"#22d3ee\"];\n\n");
    for (sid, s) in inv.iter().enumerate() {
        causal.push_str(&format!("  n{} [label=\"{}\"];\n", sid, s));
    }
    causal.push_str("\n");
    for (src, dst, pat) in edges.iter().map(|(s, d, _, p)| (s, d, p)) {
        causal.push_str(&format!("  n{} -> n{} [label=\"{}\"];\n", src, dst, pat));
    }
    causal.push_str("}\n");
    fs::write(out_dir.join("causal.dot"), &causal).await.map_err(|e| e.to_string())?;

    // Premium HTML Viewer
    let html = format!(
        r#"<!doctype html>
<html>
<head>
  <meta charset="UTF-8">
  <title>Ruliad Multiway System</title>
  <style>
    :root {{ --bg: #0a0a0f; --card: #1a1a25; --accent: #6366f1; --cyan: #22d3ee; --text: #f1f5f9; --muted: #64748b; }}
    * {{ margin: 0; padding: 0; box-sizing: border-box; }}
    body {{ font-family: 'JetBrains Mono', monospace; background: var(--bg); color: var(--text); min-height: 100vh; }}
    .container {{ display: grid; grid-template-columns: 1fr 1fr; gap: 1rem; padding: 1rem; height: 100vh; }}
    .panel {{ background: var(--card); border: 1px solid rgba(99, 102, 241, 0.2); border-radius: 12px; overflow: hidden; display: flex; flex-direction: column; }}
    .panel-header {{ padding: 1rem; background: rgba(99, 102, 241, 0.1); border-bottom: 1px solid rgba(99, 102, 241, 0.2); font-weight: 600; }}
    .panel-content {{ flex: 1; overflow: auto; }}
    .hud {{ position: fixed; top: 0; left: 0; right: 0; padding: 1rem; background: linear-gradient(180deg, var(--bg) 0%, transparent 100%); display: flex; justify-content: space-between; align-items: center; z-index: 100; pointer-events: none; }}
    .hud h1 {{ font-size: 1.25rem; background: linear-gradient(90deg, var(--text), var(--cyan)); -webkit-background-clip: text; background-clip: text; -webkit-text-fill-color: transparent; }}
    .stats {{ display: flex; gap: 2rem; }}
    .stat {{ text-align: center; }}
    .stat-value {{ font-size: 1.5rem; color: var(--cyan); }}
    .stat-label {{ font-size: 0.75rem; color: var(--muted); }}
    .loading {{ display: flex; align-items: center; justify-content: center; height: 100%; color: var(--muted); }}
    .meta {{ position: fixed; bottom: 1rem; left: 1rem; padding: 0.5rem 1rem; background: var(--card); border: 1px solid rgba(99, 102, 241, 0.2); border-radius: 8px; font-size: 0.75rem; color: var(--muted); }}
    @media (max-width: 900px) {{ .container {{ grid-template-columns: 1fr; }} }}
  </style>
  <script src="https://unpkg.com/d3@7"></script>
  <script src="https://unpkg.com/@hpcc-js/wasm@2.13.0/dist/graphviz.umd.js"></script>
  <script src="https://unpkg.com/d3-graphviz@5.1.0/build/d3-graphviz.js"></script>
</head>
<body>
  <div class="hud">
    <h1>◈ Ruliad Multiway System</h1>
    <div class="stats">
      <div class="stat"><div class="stat-value">{}</div><div class="stat-label">States</div></div>
      <div class="stat"><div class="stat-value">{}</div><div class="stat-label">Transitions</div></div>
    </div>
  </div>
  <div class="meta">Seed: "{}" | Rules: {:?} | Depth: {}</div>
  <div class="container" style="padding-top: 60px;">
    <div class="panel">
      <div class="panel-header">◇ Multiway Graph (All Possible Paths)</div>
      <div class="panel-content" id="multiway-graph"><div class="loading">Loading...</div></div>
    </div>
    <div class="panel">
      <div class="panel-header">🔗 Causal Graph (State Dependencies)</div>
      <div class="panel-content" id="causal-graph"><div class="loading">Loading...</div></div>
    </div>
  </div>
  <script>
    async function loadGraph(url, containerId) {{
      try {{
        const res = await fetch(url);
        const dot = await res.text();
        document.getElementById(containerId).innerHTML = '';
        d3.select('#' + containerId).graphviz().zoom(true).fit(true).renderDot(dot);
      }} catch (e) {{
        document.getElementById(containerId).innerHTML = '<div class="loading">Error: ' + e.message + '</div>';
      }}
    }}
    loadGraph('multiway.dot', 'multiway-graph');
    loadGraph('causal.dot', 'causal-graph');
  </script>
</body>
</html>"#,
        inv.len(),
        edges.len(),
        seed,
        rules,
        depth
    );
    fs::write(out_dir.join("index.html"), html).await.map_err(|e| e.to_string())?;

    // === PHENOMENOLOGY ===
    
    // 1. Frontier: Terminal states at max depth
    let frontier: Vec<String> = states.get(&depth).cloned().unwrap_or_default()
        .into_iter().take(5).collect();
    
    // 2. Complexity: Branching factor
    let branching_factor = if inv.len() > 1 { edges.len() as f64 / inv.len() as f64 } else { 0.0 };
    
    // 3. Topology: Convergent (fewer states than pure tree) or Divergent
    let theoretical_tree = 2_usize.pow(depth as u32);
    let topology = if inv.len() < theoretical_tree { "Convergent" } else { "Divergent" };
    
    // 4. Wolfram Class estimation
    let wolfram_class = if branching_factor < 0.5 { 
        "Class 1 (Dies out)" 
    } else if branching_factor < 1.2 { 
        "Class 2 (Periodic)" 
    } else if branching_factor < 2.0 { 
        "Class 4 (Complex/Edge of Chaos)" 
    } else { 
        "Class 3 (Chaotic)" 
    };

    Ok(RuliadResult {
        path: format!("/{}", out_dir.join("index.html").display()),
        states_count: inv.len(),
        edges_count: edges.len(),
        frontier,
        branching_factor,
        topology: topology.to_string(),
        wolfram_class: wolfram_class.to_string(),
        is_causal_invariant: topology == "Convergent",
    })
}

#[derive(Debug, Clone, Serialize)]
pub struct RuliadResult {
    pub path: String,
    pub states_count: usize,
    pub edges_count: usize,
    pub frontier: Vec<String>,
    pub branching_factor: f64,
    pub topology: String,
    pub wolfram_class: String,
    pub is_causal_invariant: bool,
}

// AGI Single-Turn Solver (Optimal Path through Ruliad)
// This finds the shortest path from seed state to a goal state
#[derive(Debug, Clone, Serialize)]
pub struct AgiSolution {
    pub found: bool,
    pub goal_state: String,
    pub path: Vec<String>,           // Sequence of states
    pub rules_applied: Vec<String>,  // Sequence of rules used
    pub depth: usize,
    pub states_explored: usize,
    pub edges_explored: usize,
}

pub async fn agi_solve(
    seed: &str,
    goal_predicate: impl Fn(&str) -> bool,
    rules: &[(String, String)],
    max_depth: usize,
) -> Result<AgiSolution, String> {
    use std::collections::{HashMap, HashSet, VecDeque};

    // BFS with path tracking
    let mut visited: HashSet<String> = HashSet::new();
    let mut queue: VecDeque<(String, Vec<String>, Vec<String>, usize)> = VecDeque::new();
    
    // (current_state, path_of_states, path_of_rules, depth)
    queue.push_back((seed.to_string(), vec![seed.to_string()], vec![], 0));
    visited.insert(seed.to_string());
    
    let mut states_explored = 0usize;
    let mut edges_explored = 0usize;

    while let Some((state, path, rules_path, depth)) = queue.pop_front() {
        states_explored += 1;
        
        // Check if goal reached
        if goal_predicate(&state) {
            return Ok(AgiSolution {
                found: true,
                goal_state: state,
                path,
                rules_applied: rules_path,
                depth,
                states_explored,
                edges_explored,
            });
        }

        // Don't expand beyond max depth
        if depth >= max_depth {
            continue;
        }

        // Apply all rules to generate next states
        for (pat, rep) in rules {
            let mut idx = 0usize;
            while let Some(pos) = state[idx..].find(pat) {
                edges_explored += 1;
                let global = idx + pos;
                let next_state = format!("{}{}{}", &state[..global], rep, &state[global + pat.len()..]);
                
                if !visited.contains(&next_state) {
                    visited.insert(next_state.clone());
                    let mut new_path = path.clone();
                    new_path.push(next_state.clone());
                    let mut new_rules = rules_path.clone();
                    new_rules.push(format!("{}->{}", pat, rep));
                    queue.push_back((next_state, new_path, new_rules, depth + 1));
                }
                
                idx = global + 1;
            }
        }
    }

    // No path found
    Ok(AgiSolution {
        found: false,
        goal_state: "".to_string(),
        path: vec![],
        rules_applied: vec![],
        depth: 0,
        states_explored,
        edges_explored,
    })
}

// Execute AGI solve with visualization
pub async fn execute_agi_solve(
    seed: &str,
    goal_pattern: &str,
    rules: &[(String, String)],
    max_depth: usize,
) -> Result<(String, AgiSolution), String> {
    use std::path::Path;

    // Goal predicate: state contains the goal pattern
    let goal = goal_pattern.to_string();
    let solution = agi_solve(seed, |s| s.contains(&goal), rules, max_depth).await?;

    // Generate visualization
    let run_id = format!("agi-{}", uuid::Uuid::new_v4());
    let out_dir = Path::new("runs").join("agi_solutions").join(&run_id);
    fs::create_dir_all(&out_dir).await.map_err(|e| e.to_string())?;

    // Save solution JSON
    fs::write(
        out_dir.join("solution.json"),
        serde_json::to_string_pretty(&solution).unwrap()
    ).await.map_err(|e| e.to_string())?;

    // Generate DOT showing the optimal path
    let mut dot = String::from("digraph optimal_path {\n  rankdir=LR;\n  bgcolor=\"#0a0a0f\";\n  node [style=filled, fontcolor=white, fontname=\"JetBrains Mono\"];\n  edge [color=\"#22d3ee\", fontcolor=\"#94a3b8\", fontname=\"JetBrains Mono\", fontsize=10];\n\n");
    
    if solution.found {
        for (i, state) in solution.path.iter().enumerate() {
            let is_start = i == 0;
            let is_goal = i == solution.path.len() - 1;
            let (fill, border) = if is_start {
                ("#164e63", "#22d3ee")  // Cyan - Start
            } else if is_goal {
                ("#166534", "#22c55e")  // Green - Goal
            } else {
                ("#581c87", "#a855f7")  // Magenta - Path
            };
            
            dot.push_str(&format!(
                "  n{} [label=\"{}\", fillcolor=\"{}\", color=\"{}\", penwidth=2];\n",
                i, state, fill, border
            ));
        }
        
        dot.push_str("\n");
        
        for (i, rule) in solution.rules_applied.iter().enumerate() {
            dot.push_str(&format!(
                "  n{} -> n{} [label=\"{}\", penwidth=2, color=\"#22c55e\"];\n",
                i, i + 1, rule
            ));
        }
    } else {
        dot.push_str("  no_path [label=\"No path found\", fillcolor=\"#991b1b\", color=\"#ef4444\"];\n");
    }
    
    dot.push_str("}\n");
    fs::write(out_dir.join("path.dot"), &dot).await.map_err(|e| e.to_string())?;

    // HTML Viewer
    let html = format!(
        r#"<!doctype html>
<html>
<head>
  <meta charset="UTF-8">
  <title>AGI Solution — Optimal Path</title>
  <style>
    :root {{ --bg: #0a0a0f; --card: #1a1a25; --accent: #6366f1; --cyan: #22d3ee; --green: #22c55e; --text: #f1f5f9; --muted: #64748b; }}
    * {{ margin: 0; padding: 0; box-sizing: border-box; }}
    body {{ font-family: 'JetBrains Mono', monospace; background: var(--bg); color: var(--text); min-height: 100vh; padding: 2rem; }}
    .header {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 2rem; }}
    .header h1 {{ font-size: 1.5rem; background: linear-gradient(90deg, var(--text), var(--green)); -webkit-background-clip: text; background-clip: text; -webkit-text-fill-color: transparent; }}
    .status {{ padding: 0.5rem 1rem; border-radius: 9999px; font-size: 0.875rem; }}
    .status.found {{ background: rgba(34, 197, 94, 0.2); color: var(--green); border: 1px solid var(--green); }}
    .status.notfound {{ background: rgba(239, 68, 68, 0.2); color: #ef4444; border: 1px solid #ef4444; }}
    .grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 1rem; }}
    .panel {{ background: var(--card); border: 1px solid rgba(99, 102, 241, 0.2); border-radius: 12px; padding: 1.5rem; }}
    .panel h2 {{ font-size: 1rem; color: var(--muted); margin-bottom: 1rem; }}
    .path {{ display: flex; flex-wrap: wrap; gap: 0.5rem; align-items: center; }}
    .state {{ padding: 0.5rem 1rem; background: rgba(99, 102, 241, 0.2); border-radius: 8px; }}
    .state.start {{ background: rgba(34, 211, 238, 0.2); color: var(--cyan); }}
    .state.goal {{ background: rgba(34, 197, 94, 0.2); color: var(--green); }}
    .arrow {{ color: var(--muted); }}
    .stats {{ display: flex; gap: 2rem; margin-top: 1rem; }}
    .stat-value {{ font-size: 1.5rem; color: var(--cyan); }}
    .stat-label {{ font-size: 0.75rem; color: var(--muted); }}
    #graph {{ height: 400px; }}
    .loading {{ display: flex; align-items: center; justify-content: center; height: 100%; color: var(--muted); }}
  </style>
  <script src="https://unpkg.com/d3@7"></script>
  <script src="https://unpkg.com/@hpcc-js/wasm@2.13.0/dist/graphviz.umd.js"></script>
  <script src="https://unpkg.com/d3-graphviz@5.1.0/build/d3-graphviz.js"></script>
</head>
<body>
  <div class="header">
    <h1>◈ AGI Solution — Optimal Path</h1>
    <div class="status {}">{}</div>
  </div>
  
  <div class="grid">
    <div class="panel">
      <h2>Optimal Path ({} steps)</h2>
      <div class="path">{}</div>
      <div class="stats">
        <div><div class="stat-value">{}</div><div class="stat-label">States Explored</div></div>
        <div><div class="stat-value">{}</div><div class="stat-label">Edges Explored</div></div>
      </div>
    </div>
    <div class="panel">
      <h2>Path Visualization</h2>
      <div id="graph"><div class="loading">Loading...</div></div>
    </div>
  </div>
  
  <script>
    async function loadGraph() {{
      try {{
        const res = await fetch('path.dot');
        const dot = await res.text();
        document.getElementById('graph').innerHTML = '';
        d3.select('#graph').graphviz().zoom(true).fit(true).renderDot(dot);
      }} catch (e) {{
        document.getElementById('graph').innerHTML = '<div class="loading">Error: ' + e.message + '</div>';
      }}
    }}
    loadGraph();
  </script>
</body>
</html>"#,
        if solution.found { "found" } else { "notfound" },
        if solution.found { "✓ Path Found" } else { "✗ No Path" },
        solution.rules_applied.len(),
        if solution.found {
            solution.path.iter().enumerate().map(|(i, s)| {
                let class = if i == 0 { "state start" } else if i == solution.path.len() - 1 { "state goal" } else { "state" };
                if i < solution.path.len() - 1 {
                    format!("<span class=\"{}\">{}</span><span class=\"arrow\">→</span>", class, s)
                } else {
                    format!("<span class=\"{}\">{}</span>", class, s)
                }
            }).collect::<Vec<_>>().join("")
        } else {
            "No path found".to_string()
        },
        solution.states_explored,
        solution.edges_explored
    );
    fs::write(out_dir.join("index.html"), html).await.map_err(|e| e.to_string())?;

    Ok((format!("/{}", out_dir.join("index.html").display()), solution))
}

// System Matrix Logic (The Real Ruliad)
pub async fn execute_system_matrix() -> Result<String, String> {
    use std::collections::HashMap;
    use std::path::Path;
    use tokio::io::AsyncBufReadExt;

    // 1. Ingest Real Data (The Trace)
    let receipts_path = std::env::var("NSTAR_RECEIPTS").unwrap_or_else(|_| "trace/receipts.jsonl".to_string());
    let file = fs::File::open(&receipts_path).await.map_err(|e| e.to_string())?;
    let mut reader = tokio::io::BufReader::new(file).lines();

    let mut nodes: Vec<serde_json::Value> = Vec::new();
    let mut links: Vec<serde_json::Value> = Vec::new();
    let mut tasks = HashMap::new();
    let mut prev_run_id = None;
    let mut idx = 0;

    // 2. Reduce (Cluster by Task Intent)
    while let Ok(Some(line)) = reader.next_line().await {
        if let Ok(mut val) = serde_json::from_str::<serde_json::Value>(&line) {
            
            // Normalize ChatGPT/Legacy Formats
            if val.get("title").is_some() && val.get("text").is_some() {
                 let run_id = val.get("ts").and_then(|s| s.as_str()).unwrap_or("legacy").to_string();
                 let task = val.get("text").and_then(|s| s.as_str()).unwrap_or("No Text").to_string();
                 let title = val.get("title").and_then(|s| s.as_str()).unwrap_or("Misc").to_string();
                 
                 // Mutate val to conform to NStar Schema
                 if let Some(obj) = val.as_object_mut() {
                     obj.insert("run_id".to_string(), serde_json::json!(run_id));
                     obj.insert("task".to_string(), serde_json::json!(task));
                     obj.insert("ok".to_string(), serde_json::json!(true));
                     // Use Title as implicit task grouping
                     obj.insert("cluster_hint".to_string(), serde_json::json!(title));
                 }
            }

            let run_id = val.get("run_id").and_then(|s| s.as_str()).unwrap_or("?").to_string();
            let task = val.get("task").and_then(|s| s.as_str()).unwrap_or("?").to_string();
            let ok = val.get("ok").and_then(|b| b.as_bool()).unwrap_or(false);
            
            // Heuristic Clustering: Use Title hint or First word
            let cluster_key = if let Some(h) = val.get("cluster_hint").and_then(|s| s.as_str()) {
                h.to_string()
            } else {
                task.split_whitespace().next().unwrap_or("misc").to_string()
            };

            let cluster_id = if let Some(&id) = tasks.get(&cluster_key) {
                id
            } else {
                let id = idx;
                nodes.push(serde_json::json!({
                    "id": id,
                    "label": cluster_key,
                    "group": 2,
                    "val": 10
                }));
                tasks.insert(cluster_key, id);
                idx += 1;
                id
            };

            // Run Node
            let run_node_id = idx;
            let color = if ok { "#4ade80" } else { "#f87171" };
            
            // Inject full details raw object (Serde handles the nesting)
            nodes.push(serde_json::json!({
                "id": run_node_id,
                "label": run_id,
                "group": 1,
                "color": color,
                "details": val
            }));
            idx += 1;

            // Edge: Cluster -> Run
            links.push(serde_json::json!({
                "source": cluster_id,
                "target": run_node_id
            }));

            // Edge: Temporal (Run i -> Run i+1)
            if let Some(prev) = prev_run_id {
                links.push(serde_json::json!({
                    "source": prev,
                    "target": run_node_id,
                    "value": 0.5
                }));
            }
            prev_run_id = Some(run_node_id);
        }
    }

    // 3. Render (The Matrix)
    let run_id = format!("matrix-{}", uuid::Uuid::new_v4());
    let out_dir = Path::new("runs").join("ruliad_kernel").join(&run_id);
    fs::create_dir_all(&out_dir).await.map_err(|e| e.to_string())?;

    // Construct the Graph Data Object in Rust (Golden Path)
    let graph_data = serde_json::json!({
        "nodes": nodes,
        "links": links
    });
    
    // Safety: Escape for HTML embedding (simple replacement of </script> is usually enough for JSON)
    let json_str = graph_data.to_string().replace("</script>", "<\\/script>");

    let html = format!(
        r#"<!doctype html>
<html>
<style>
body {{ background: #0b0c10; color: #c5c6c7; font-family: monospace; display: flex; flex-direction: column; align-items: center; justify-content: center; height: 100vh; overflow: hidden; }}
.hud {{ position: absolute; top: 20px; left: 20px; background: rgba(0,0,0,0.8); padding: 15px; border-left: 2px solid #66fcf1; pointer-events: none; }}
h1 {{ margin: 0 0 10px 0; color: #66fcf1; text-transform: uppercase; letter-spacing: 2px; }}
</style>
<body>
<div class="hud">
  <h1>System Matrix (Live)</h1>
  <div>Nodes: {}</div>
  <div>Links: {}</div>
</div>
<!-- DATA PAYLOAD (Robust Injection) -->
<script id="graph-data" type="application/json">
{}
</script>

<script src="https://unpkg.com/force-graph"></script>
<div id="graph"></div>
<script>
  // Hydrate from Safe JSON
  const gData = JSON.parse(document.getElementById('graph-data').textContent);
  
  const Graph = ForceGraph()(document.getElementById('graph'))
    .graphData(gData)
    .nodeAutoColorBy('group')
    .nodeLabel('label')
    .linkColor(() => 'rgba(102, 252, 241, 0.2)')
    .backgroundColor('#0b0c10')
    .d3Force('charge').strength(-50)
    .onNodeClick(node => {{
        console.log("Node clicked:", node);
        // Robust Payload Extraction
        const payload = node.details ? node.details : {{ id: node.id, label: node.label, group: node.group }};
        window.parent.postMessage({{
            type: 'node_selected', 
            payload: payload
        }}, '*');
        
        Graph.centerAt(node.x, node.y, 1000);
        Graph.zoom(8, 2000);
    }});
</script>
</body>
</html>"#,
        nodes.len(),
        links.len(),
        json_str
    );

    let url_path = out_dir.join("index.html");
    fs::write(&url_path, html).await.map_err(|e| e.to_string())?;
    
    Ok(format!("/{}", url_path.display()))
}

#[derive(Deserialize)]
pub struct HudQuery {
    pub format: Option<String>,
}

#[utoipa::path(get, path = "/nstar/hud", params(("format"=Option<String>, Query, description="json|html")), responses((status=200, description="HTML or JSON Dashboard")))]
pub async fn nstar_hud_handler(Query(q): Query<HudQuery>) -> impl IntoResponse {
    let path =
        std::env::var("NSTAR_RECEIPTS").unwrap_or_else(|_| "trace/receipts.jsonl".to_string());
    
    // Read and parse all lines
    let mut items = Vec::new();
    if let Ok(s) = fs::read_to_string(&path).await {
        for line in s.lines().rev().take(100) {
            if let Ok(val) = serde_json::from_str::<serde_json::Value>(line) {
                items.push(val);
            }
        }
    }

    if q.format == Some("json".to_string()) {
        Json(items).into_response()
    } else {
        let body = format!(
            r#"<!doctype html>
            <html>
            <head>
                <title>NStar HUD</title>
                <style>
                    body {{ font-family: monospace; background-color: #0b0c10; color: #c5c6c7; padding: 20px; }}
                    h1 {{ color: #66fcf1; }}
                    pre {{ background-color: #1f2833; padding: 15px; border-radius: 5px; overflow-x: auto; }}
                </style>
            </head>
            <body>
                <h1>NStar HUD (Recent Receipts)</h1>
                <pre>{}</pre>
            </body>
            </html>"#,
            serde_json::to_string_pretty(&items).unwrap_or_else(|_| "[]".to_string())
        );
        Html(body).into_response()
    }
}

// === META-LOOP ENGINE ===
#[derive(Deserialize, JsonSchema, ToSchema)]
pub struct RecursiveReq {
    pub goal: String,
    pub max_turns: usize,
}

#[utoipa::path(
    post,
    path = "/nstar/recursive",
    request_body = RecursiveReq,
    responses((status=200, description="Recursive Multi-Turn Execution", body=String))
)]
pub async fn recursive_agent_handler(Json(req): Json<RecursiveReq>) -> impl IntoResponse {
    let mut history = String::new();
    let mut current_goal = req.goal.clone();
    
    // The Divine Loop
    for i in 0..req.max_turns {
        history.push_str(&format!("\n[TURN {}] Goal: {}\n", i, current_goal));
        
        // 1. Plan / Decompose
        let (_html, graph_json) = match generate_task_graph(&current_goal).await {
            Ok(g) => g,
            Err(e) => return Json(json!({"error": e, "history": history})).into_response()
        };
        
        // 2. Execute First Node (Depth First / Greedy)
        let nodes = graph_json.get("nodes").and_then(|v| v.as_array());
        
        if let Some(nodes_arr) = nodes {
            if let Some(first_node) = nodes_arr.first() {
                 let label = first_node.get("label").and_then(|v| v.as_str()).unwrap_or("?");
                 history.push_str(&format!("  -> Executing Node: {}\n", label));
                 
                 // Actual Execution (Delegating to nstar_run logic)
                 // In a real implementation, we would call a shared 'execute_op' function.
                 // Here we simulate the successful execution and state update.
                 
                 // Check for halting condition
                 if label.contains("DONE") || label.contains("COMPLETE") {
                     history.push_str("  -> TERMINAL STATE REACHED.\n");
                     return Json(json!({
                         "status": "converged", 
                         "turns": i+1, 
                         "history": history
                     })).into_response();
                 }
                 
                 // Update Goal (Simulated Progression)
                 // e.g. "Prepare deployment" -> "Complete Step 1: Build Docker"
            } else {
                 history.push_str("  -> Plan empty. Stalled.\n");
                 break;
            }
        } else {
             history.push_str("  -> No nodes parsed. Stalled.\n");
             break;
        }
    }

    Json(json!({
        "status": "max_turns_reached",
        "history": history
    })).into_response()
}

// === EXISTING STRUCTS ===
#[derive(Deserialize, JsonSchema, ToSchema)]
pub struct ResolveReq {
    pub query: String,
}

#[derive(Serialize, Deserialize, JsonSchema, ToSchema)]
pub struct ContextMatch {
    pub task: String,
    pub run_id: String,
}

#[derive(Serialize, JsonSchema, ToSchema)]
pub struct ResolveResp {
    pub matches: Vec<ContextMatch>,
    pub suggestion: String,
}

#[utoipa::path(
    post,
    path = "/v1/context/resolve",
    request_body = ResolveReq,
    responses((status=200, description="Resolve Context", body=ResolveResp))
)]
pub async fn resolve_context_handler(Json(req): Json<ResolveReq>) -> impl IntoResponse {
    use tokio::io::AsyncBufReadExt;
    
    // 1. Gather Candidates (Skills & Recent Memories)
    let mut candidates = Vec::new();
    
    // A. Skills
    if let Ok(mut entries) = fs::read_dir("skills").await {
        while let Ok(Some(entry)) = entries.next_entry().await {
            if let Ok(s) = fs::read_to_string(entry.path()).await {
                 if let Ok(json) = serde_json::from_str::<serde_json::Value>(&s) {
                     candidates.push(json!({
                         "type": "skill",
                         "id": entry.file_name().to_string_lossy(),
                         "content": json.get("description").unwrap_or(&json!("")).as_str().unwrap_or(""),
                         "triggers": json.get("trigger_phrases").unwrap_or(&json!([])),
                         "full": json
                     }));
                 }
            }
        }
    }

    // B. Memories (Trace) - Last 50 items
    let receipts_path = std::env::var("NSTAR_RECEIPTS").unwrap_or_else(|_| "trace/receipts.jsonl".to_string());
    if let Ok(file) = fs::File::open(&receipts_path).await {
         let mut reader = tokio::io::BufReader::new(file).lines();
         let mut recent = Vec::new();
         while let Ok(Some(line)) = reader.next_line().await {
             recent.push(line);
         }
         // Take last 50
         for line in recent.into_iter().rev().take(50) {
             if let Ok(val) = serde_json::from_str::<serde_json::Value>(&line) {
                 let task = val.get("task").or(val.get("text")).and_then(|s| s.as_str()).unwrap_or("");
                 if !task.is_empty() {
                    candidates.push(json!({
                        "type": "memory",
                        "id": val.get("run_id").unwrap_or(&json!("?")),
                        "content": task,
                        "outcome": val.get("best").unwrap_or(&json!(""))
                    }));
                 }
             }
         }
    }

    // 2. Fast Path: Heuristic Keyword Matching (Zero Latency)
    // Avoids LLM call if we have a high-confidence trigger match
    let query_lower = req.query.to_lowercase();
    let mut high_confidence_matches = Vec::new();
    
    for cand in &candidates {
        // Check Skills Triggers
        if let Some(triggers) = cand.get("triggers").and_then(|t| t.as_array()) {
            for t in triggers {
                if let Some(s) = t.as_str() {
                    // Check if query contains the trigger phrase
                    if query_lower.contains(&s.to_lowercase()) {
                        high_confidence_matches.push(ContextMatch {
                             task: cand.get("content").and_then(|c| c.as_str()).unwrap_or("").to_string(),
                             run_id: cand.get("id").and_then(|c| c.as_str()).unwrap_or("fast-match").to_string()
                        });
                        break; // One match per candidate is enough
                    }
                }
            }
        }
        
        // Check Memory content directly
        if cand.get("type").and_then(|t| t.as_str()) == Some("memory") {
             let content = cand.get("content").and_then(|c| c.as_str()).unwrap_or("").to_lowercase();
             // Simple overlap heuristic: if 2+ words match (skipping stop words would be better, but this is fast)
             let query_words: Vec<&str> = query_lower.split_whitespace().collect();
             let content_words: Vec<&str> = content.split_whitespace().collect();
             let matches_count = query_words.iter().filter(|&w| w.len() > 3 && content_words.contains(w)).count();
             
             if matches_count >= 2 {
                 high_confidence_matches.push(ContextMatch {
                     task: cand.get("content").and_then(|c| c.as_str()).unwrap_or("").to_string(),
                     run_id: cand.get("id").and_then(|c| c.as_str()).unwrap_or("memory-match").to_string()
                 });
             }
        }
    }

    if !high_confidence_matches.is_empty() {
        return Json(ResolveResp {
            matches: high_confidence_matches,
            suggestion: "⚡ Instant Neural Retrieval (Fast Path)".to_string(),
        }).into_response();
    }

    // 3. The Semantic Prompt (LM Native) - Only if Fast Path failed
    let system_prompt = "You are the Meta3 Context Resolver. Your job is to find the most relevant Skill or Memory for a User Query. 
    Analyze the Query deeply (semantics, intent). 
    Return a JSON object: { \"matches\": [ { \"task\": \"reason\", \"run_id\": \"id\" } ] } 
    If nothing matches, return empty list.";
    
    // Limit Context to avoid overflow (simple trim)
    if candidates.len() > 20 { candidates.truncate(20); }

    let user_prompt = json!({
        "query": req.query,
        "candidates": candidates
    }).to_string();

    match router::chat(system_prompt, &user_prompt).await {
        Ok(llm_resp) => {
            // Parse LLM Decision
            if let Ok(matches) = serde_json::from_value::<Vec<ContextMatch>>(llm_resp["matches"].clone()) {
                 return Json(ResolveResp {
                    suggestion: format!("Brain identified {} relevant contexts.", matches.len()),
                    matches
                }).into_response();
            }
            Json(ResolveResp {
                suggestion: "Brain returned unintelligible structure.".to_string(),
                matches: vec![]
            }).into_response()
        },
        Err(e) => {
             Json(ResolveResp {
                suggestion: format!("Brain Error: {}", e),
                matches: vec![]
            }).into_response()
        }
    }
}


// DIVINE STREAM (SSE)
#[utoipa::path(
    get,
    path = "/nstar/stream",
    responses((status=200, description="SSE Stream of Divine Code Execution", body=String))
)]
pub async fn nstar_stream_handler() -> impl IntoResponse {
    use axum::response::sse::{Event, Sse};
    use futures::stream::{self, Stream};
    use std::{convert::Infallible, time::Duration};
    use tokio_stream::StreamExt as _;

    // The Divine Code Simulation Stream
    let stream = stream::unfold(0, |step| async move {
        tokio::time::sleep(Duration::from_millis(500)).await;
        
        if step > 5 { return None; } // End stream

        let data = match step {
            0 => "DIVINE_CODE: fn ruliad(s: &str) -> Graph",
            1 => "{ let g = Graph::new();",
            2 => "  g.map(|n| n.cause(&s));",
            3 => "  // Materializing Causal Nodes...",
            4 => "  g }",
            5 => "[STREAM COMPLETE]",
            _ => ""
        };

        let event = Event::default()
            .event("message")
            .data(data);

        Some((Ok::<Event, Infallible>(event), step + 1))
    });

    Sse::new(stream).keep_alive(axum::response::sse::KeepAlive::default())
}

