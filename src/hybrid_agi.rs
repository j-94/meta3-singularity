// Hybrid AGI: Ruliad Graph + LLM in the Loop
// The graph tracks conversation state, LLM proposes transitions

use serde::{Deserialize, Serialize};
use std::collections::HashMap;
use crate::engine::router;
use tokio::fs;
use serde_json::json;

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ConversationNode {
    pub id: String,
    pub role: String,           // "user", "assistant", "system"
    pub content: String,
    pub timestamp: String,
    pub parent_id: Option<String>,
    pub children: Vec<String>,  // IDs of possible next states
    pub metadata: serde_json::Value,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ConversationGraph {
    pub root_id: String,
    pub current_id: String,
    pub nodes: HashMap<String, ConversationNode>,
    pub edges: Vec<(String, String, String)>, // (from, to, label)
}

impl ConversationGraph {
    pub fn new(system_prompt: &str) -> Self {
        let root_id = format!("node-{}", uuid::Uuid::new_v4());
        let mut nodes = HashMap::new();
        
        nodes.insert(root_id.clone(), ConversationNode {
            id: root_id.clone(),
            role: "system".to_string(),
            content: system_prompt.to_string(),
            timestamp: chrono::Utc::now().to_rfc3339(),
            parent_id: None,
            children: vec![],
            metadata: json!({}),
        });
        
        Self {
            root_id: root_id.clone(),
            current_id: root_id,
            nodes,
            edges: vec![],
        }
    }
    
    pub fn add_turn(&mut self, role: &str, content: &str) -> String {
        let new_id = format!("node-{}", uuid::Uuid::new_v4());
        let parent_id = self.current_id.clone();
        
        // Update parent's children
        if let Some(parent) = self.nodes.get_mut(&parent_id) {
            parent.children.push(new_id.clone());
        }
        
        // Add new node
        self.nodes.insert(new_id.clone(), ConversationNode {
            id: new_id.clone(),
            role: role.to_string(),
            content: content.to_string(),
            timestamp: chrono::Utc::now().to_rfc3339(),
            parent_id: Some(parent_id.clone()),
            children: vec![],
            metadata: json!({}),
        });
        
        // Add edge
        self.edges.push((parent_id, new_id.clone(), role.to_string()));
        
        // Update current
        self.current_id = new_id.clone();
        
        new_id
    }
    
    // Get conversation history from root to current node
    pub fn get_history(&self) -> Vec<(String, String)> {
        let mut path = vec![];
        let mut current = Some(self.current_id.clone());
        
        while let Some(id) = current {
            if let Some(node) = self.nodes.get(&id) {
                path.push((node.role.clone(), node.content.clone()));
                current = node.parent_id.clone();
            } else {
                break;
            }
        }
        
        path.reverse();
        path
    }
    
    // Navigate to a different branch
    pub fn navigate_to(&mut self, node_id: &str) -> bool {
        if self.nodes.contains_key(node_id) {
            self.current_id = node_id.to_string();
            true
        } else {
            false
        }
    }
    
    // Get all leaf nodes (possible "endings")
    pub fn get_leaves(&self) -> Vec<String> {
        self.nodes.values()
            .filter(|n| n.children.is_empty())
            .map(|n| n.id.clone())
            .collect()
    }
    
    // Generate DOT for visualization
    pub fn to_dot(&self) -> String {
        let mut dot = String::from("digraph conversation {\n  rankdir=TB;\n  bgcolor=\"#0a0a0f\";\n  node [style=filled, fontcolor=white, fontname=\"JetBrains Mono\", shape=box];\n  edge [fontcolor=\"#94a3b8\", fontname=\"JetBrains Mono\", fontsize=9];\n\n");
        
        for (id, node) in &self.nodes {
            let short_id = &id[..8.min(id.len())];
            let preview: String = node.content.chars().take(30).collect();
            let preview = preview.replace("\"", "'").replace("\n", " ");
            
            let (fill, border) = match node.role.as_str() {
                "system" => ("#1e3a5f", "#3b82f6"),
                "user" => ("#164e63", "#22d3ee"),
                "assistant" => ("#581c87", "#a855f7"),
                _ => ("#1a1a25", "#6366f1"),
            };
            
            let is_current = id == &self.current_id;
            let penwidth = if is_current { 3 } else { 1 };
            
            dot.push_str(&format!(
                "  \"{}\" [label=\"{}\\n{}\", fillcolor=\"{}\", color=\"{}\", penwidth={}];\n",
                id, node.role, preview, fill, border, penwidth
            ));
        }
        
        dot.push_str("\n");
        
        for (from, to, label) in &self.edges {
            let color = match label.as_str() {
                "user" => "#22d3ee",
                "assistant" => "#a855f7",
                _ => "#6366f1",
            };
            dot.push_str(&format!(
                "  \"{}\" -> \"{}\" [label=\"{}\", color=\"{}\"];\n",
                from, to, label, color
            ));
        }
        
        dot.push_str("}\n");
        dot
    }
}

// The Hybrid AGI Chat Handler
pub async fn hybrid_chat(
    graph: &mut ConversationGraph,
    user_message: &str,
) -> Result<String, String> {
    // 1. Add user message to graph
    graph.add_turn("user", user_message);
    
    // 2. Build conversation context from history
    let history = graph.get_history();
    let messages: Vec<serde_json::Value> = history.iter().map(|(role, content)| {
        json!({
            "role": role,
            "content": content
        })
    }).collect();
    
    // 3. Call LLM with full context
    let llm_response = router::chat_messages(messages).await
        .map_err(|e| format!("LLM failed: {}", e))?;
    
    let reply = llm_response.get("reply")
        .and_then(|v| v.as_str())
        .unwrap_or("I couldn't generate a response.")
        .to_string();
    
    // 4. Add assistant reply to graph
    graph.add_turn("assistant", &reply);
    
    Ok(reply)
}

// Alternative replies - explore multiple branches
pub async fn generate_alternatives(
    graph: &mut ConversationGraph,
    user_message: &str,
    n_alternatives: usize,
) -> Result<Vec<String>, String> {
    // Save current position
    let _original_position = graph.current_id.clone();
    
    // Add user message once
    let user_node_id = graph.add_turn("user", user_message);
    
    // Generate N alternative replies
    let mut alternatives = vec![];
    
    for i in 0..n_alternatives {
        // Reset to user message node for each alternative
        graph.current_id = user_node_id.clone();
        
        // Build messages with variation hint
        let history = graph.get_history();
        let mut messages: Vec<serde_json::Value> = history.iter().map(|(role, content)| {
            json!({ "role": role, "content": content })
        }).collect();
        
        // Add variation hint as system message
        messages.insert(0, json!({
            "role": "system",
            "content": format!("Generate alternative {} of {}. Be creative and explore different angles.", i + 1, n_alternatives)
        }));
        
        let llm_response = router::chat_messages(messages).await
            .map_err(|e| format!("LLM failed: {}", e))?;
        
        let reply = llm_response.get("reply")
            .and_then(|v| v.as_str())
            .unwrap_or("...")
            .to_string();
        
        // Add as branch
        graph.add_turn("assistant", &reply);
        alternatives.push(reply);
    }
    
    // Navigate to first alternative
    graph.current_id = graph.nodes.get(&user_node_id)
        .and_then(|n| n.children.first())
        .cloned()
        .unwrap_or(user_node_id);
    
    Ok(alternatives)
}

// Save graph state
pub async fn save_graph(graph: &ConversationGraph, run_id: &str) -> Result<String, String> {
    use std::path::Path;
    
    let out_dir = Path::new("runs").join("conversations").join(run_id);
    fs::create_dir_all(&out_dir).await.map_err(|e| e.to_string())?;
    
    // Save graph JSON
    fs::write(
        out_dir.join("graph.json"),
        serde_json::to_string_pretty(graph).unwrap()
    ).await.map_err(|e| e.to_string())?;
    
    // Save DOT
    fs::write(out_dir.join("conversation.dot"), graph.to_dot()).await.map_err(|e| e.to_string())?;
    
    // Generate HTML viewer
    let html = format!(
        r#"<!doctype html>
<html>
<head>
  <meta charset="UTF-8">
  <title>Conversation Graph</title>
  <style>
    :root {{ --bg: #0a0a0f; --card: #1a1a25; --text: #f1f5f9; --muted: #64748b; }}
    * {{ margin: 0; padding: 0; box-sizing: border-box; }}
    body {{ font-family: 'JetBrains Mono', monospace; background: var(--bg); color: var(--text); min-height: 100vh; }}
    .header {{ padding: 1rem 2rem; border-bottom: 1px solid rgba(99,102,241,0.2); display: flex; justify-content: space-between; align-items: center; }}
    .header h1 {{ font-size: 1.25rem; background: linear-gradient(90deg, var(--text), #a855f7); -webkit-background-clip: text; background-clip: text; -webkit-text-fill-color: transparent; }}
    .stats {{ display: flex; gap: 2rem; }}
    .stat span {{ font-size: 1.5rem; color: #22d3ee; }}
    .stat small {{ display: block; font-size: 0.75rem; color: var(--muted); }}
    #graph {{ width: 100%; height: calc(100vh - 60px); }}
    .loading {{ display: flex; align-items: center; justify-content: center; height: 100%; color: var(--muted); }}
  </style>
  <script src="https://unpkg.com/d3@7"></script>
  <script src="https://unpkg.com/@hpcc-js/wasm@2.13.0/dist/graphviz.umd.js"></script>
  <script src="https://unpkg.com/d3-graphviz@5.1.0/build/d3-graphviz.js"></script>
</head>
<body>
  <div class="header">
    <h1>◈ Conversation Graph</h1>
    <div class="stats">
      <div class="stat"><span>{}</span><small>Nodes</small></div>
      <div class="stat"><span>{}</span><small>Branches</small></div>
    </div>
  </div>
  <div id="graph"><div class="loading">Loading graph...</div></div>
  <script>
    async function loadGraph() {{
      try {{
        const res = await fetch('conversation.dot');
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
        graph.nodes.len(),
        graph.get_leaves().len()
    );
    
    fs::write(out_dir.join("index.html"), html).await.map_err(|e| e.to_string())?;
    
    Ok(format!("/{}", out_dir.join("index.html").display()))
}
