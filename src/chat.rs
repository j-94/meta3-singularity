// Unified Chat Interface - Just talk, system figures out what to do
// The LLM routes to tools automatically based on intent

use axum::{response::IntoResponse, Json};
use serde::{Deserialize, Serialize};
use serde_json::json;
use tokio::fs;
use crate::engine::router;
use crate::hybrid_agi::{ConversationGraph, save_graph};
use std::sync::OnceLock;
use tokio::sync::Mutex;

#[derive(Debug, Serialize, Deserialize)]
pub struct ChatReq {
    pub message: String,
    #[serde(default)]
    pub reset: bool,  // Reset conversation if true
}

#[derive(Debug, Serialize, Deserialize)]
pub struct ChatResp {
    pub ok: bool,
    pub reply: String,
    pub capabilities_used: Vec<String>,
    pub artifacts: Vec<String>,
    pub graph_url: Option<String>,
}

// The unified chat system prompt that enables tool routing
const CHAT_SYSTEM_PROMPT: &str = r#"You are OMNI, an intelligent assistant with access to tools.

When the user asks you to do something, respond with a JSON object:
{
  "reply": "Your conversational response to the user",
  "intent": "chat|write_file|run_code|generate_graph|search|analyze",
  "capabilities": [
    {
      "capability": "FileSystem.Write",
      "params": { "target": "path/to/file.py", "content": "..." }
    }
  ]
}

Available capabilities:
- FileSystem.Write: Write content to a file (target, content)
- FileSystem.Read: Read a file (target)
- LangRuntime.Execute: Run code (language, target)
- TaskGraph.Generate: Create a task plan graph (goal)
- Ruliad.Compute: Run formal rewrite system (seed, rules, depth)
- Search.Web: Search for information (query)

If the user just wants to chat, set capabilities to [] and just reply.
If they want action, include the appropriate capabilities.

Always be helpful, concise, and execute what the user asks.
"#;

// Static conversation graph
static CHAT_GRAPH: OnceLock<Mutex<ConversationGraph>> = OnceLock::new();

pub async fn chat_handler(Json(req): Json<ChatReq>) -> impl IntoResponse {
    // Get or create conversation graph
    let graph_mutex = CHAT_GRAPH.get_or_init(|| {
        Mutex::new(ConversationGraph::new(CHAT_SYSTEM_PROMPT))
    });
    
    let mut graph = graph_mutex.lock().await;
    
    // Reset if requested
    if req.reset {
        *graph = ConversationGraph::new(CHAT_SYSTEM_PROMPT);
    }
    
    // Add user message to graph
    graph.add_turn("user", &req.message);
    
    // Build messages from history
    let history = graph.get_history();
    let messages: Vec<serde_json::Value> = history.iter().map(|(role, content)| {
        json!({ "role": role, "content": content })
    }).collect();
    
    // Call LLM
    let llm_response = match router::chat_messages(messages).await {
        Ok(v) => v,
        Err(e) => {
            return Json(ChatResp {
                ok: false,
                reply: format!("LLM error: {}", e),
                capabilities_used: vec![],
                artifacts: vec![],
                graph_url: None,
            }).into_response();
        }
    };
    
    // Extract reply
    let mut reply = llm_response.get("reply")
        .and_then(|v| v.as_str())
        .unwrap_or("I couldn't generate a response.")
        .to_string();
    
    // Add assistant reply to graph
    graph.add_turn("assistant", &reply);
    
    // Execute capabilities if present
    let mut capabilities_used = vec![];
    let mut artifacts = vec![];
    
    if let Some(caps) = llm_response.get("capabilities").and_then(|v| v.as_array()) {
        for cap in caps {
            let cap_name = cap.get("capability").and_then(|v| v.as_str()).unwrap_or("unknown");
            capabilities_used.push(cap_name.to_string());
            
            // Execute capability
            match cap_name {
                "FileSystem.Write" => {
                    if let (Some(target), Some(content)) = (
                        cap.pointer("/params/target").and_then(|v| v.as_str()),
                        cap.pointer("/params/content").and_then(|v| v.as_str())
                    ) {
                        // Ensure directory exists
                        if let Some(parent) = std::path::Path::new(target).parent() {
                            let _ = fs::create_dir_all(parent).await;
                        }
                        if fs::write(target, content).await.is_ok() {
                            artifacts.push(format!("File written: {} ({} bytes)", target, content.len()));
                        }
                    }
                },
                "TaskGraph.Generate" => {
                    if let Some(goal) = cap.pointer("/params/goal").and_then(|v| v.as_str()) {
                        if let Ok((path, _)) = crate::nstar::generate_task_graph(goal).await {
                            artifacts.push(format!("Task Graph Generated: {}", path));
                        }
                    }
                },
                "Ruliad.Compute" => {
                    let seed = cap.pointer("/params/seed").and_then(|v| v.as_str()).unwrap_or("01");
                    let depth = cap.pointer("/params/depth").and_then(|v| v.as_u64()).map(|n| n as usize)
                        .or(cap.pointer("/params/depth").and_then(|v| v.as_str()).and_then(|s| s.parse().ok()))
                        .unwrap_or(6);
                        
                    let rules = vec![
                        ("01".to_string(), "10".to_string()),
                        ("10".to_string(), "011".to_string()),
                    ];
                    if let Ok(r) = crate::nstar::execute_ruliad_kernel(seed, &rules, depth).await {
                        // RICH PHENOMENOLOGY for the LLM
                        let phenom = format!(
                            "Ruliad Simulation Result:\n\
                            - Output Path: {}\n\
                            - State Count: {}\n\
                            - Edges: {}\n\
                            - Frontier (Terminal States): {:?}\n\
                            - Topology: {}\n\
                            - Branching Factor: {:.2}\n\
                            - Wolfram Class Prediction: {}\n\
                            - Causal Invariance: {}", 
                            r.path, r.states_count, r.edges_count, r.frontier, 
                            r.topology, r.branching_factor, r.wolfram_class, 
                            if r.is_causal_invariant { "Yes, detected" } else { "No, divergent" }
                        );
                        artifacts.push(phenom);
                    }
                },
                "LangRuntime.Execute" => {
                    if let Some(target) = cap.pointer("/params/target").and_then(|v| v.as_str()) {
                        let lang = cap.pointer("/params/language").and_then(|v| v.as_str()).unwrap_or("python");
                        let cmd = match lang {
                            "python" => format!("python3 {}", target),
                            "node" | "javascript" => format!("node {}", target),
                            "bash" | "sh" => format!("bash {}", target),
                            _ => format!("cat {}", target),
                        };
                        // Execute in background, capture output
                        if let Ok(output) = tokio::process::Command::new("sh")
                            .arg("-c")
                            .arg(&cmd)
                            .output()
                            .await
                        {
                            let stdout = String::from_utf8_lossy(&output.stdout);
                            let stderr = String::from_utf8_lossy(&output.stderr);
                            artifacts.push(format!("OUTPUT:\nSTDOUT: {}\nSTDERR: {}", 
                                stdout.chars().take(500).collect::<String>(),
                                stderr.chars().take(500).collect::<String>()));
                        }
                    }
                },
                _ => {}
            }
        }
        
        // FEEDBACK LOOP (Re-Act Pattern)
        // If tools produced observations, feed them back to the LLM for a final explanation
        if !artifacts.is_empty() {
            let obs_text = format!("SYSTEM OBSERVATION - TOOL RESULTS:\n{}", artifacts.join("\n\n"));
            graph.add_turn("system", &obs_text);
            
            // Re-query LLM with the observations
            let history = graph.get_history();
            let messages: Vec<serde_json::Value> = history.iter().map(|(role, content)| {
                json!({ "role": role, "content": content })
            }).collect();
            
            if let Ok(second_response) = router::chat_messages(messages).await {
                if let Some(new_reply) = second_response.get("reply").and_then(|v| v.as_str()) {
                    reply = new_reply.to_string();
                    // Update graph with the final assistant response
                    graph.add_turn("assistant", &reply);
                }
            }
        }
    }
    
    // Save conversation graph
    let run_id = format!("chat-{}", uuid::Uuid::new_v4().to_string().chars().take(8).collect::<String>());
    let graph_url = save_graph(&graph, &run_id).await.ok();
    
    Json(ChatResp {
        ok: true,
        reply,
        capabilities_used,
        artifacts,
        graph_url,
    }).into_response()
}

// Reset conversation
pub async fn chat_reset_handler() -> impl IntoResponse {
    let graph_mutex = CHAT_GRAPH.get_or_init(|| {
        Mutex::new(ConversationGraph::new(CHAT_SYSTEM_PROMPT))
    });
    
    let mut graph = graph_mutex.lock().await;
    *graph = ConversationGraph::new(CHAT_SYSTEM_PROMPT);
    
    Json(json!({ "ok": true, "message": "Conversation reset" })).into_response()
}
