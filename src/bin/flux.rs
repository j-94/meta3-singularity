use tokio::io::{self, AsyncBufReadExt, AsyncWriteExt};
use reqwest::Client;
use serde_json::json;
use std::time::Duration;

// FLUX: The Meta6 High-Fidelity Interface
// "Streaming Bits into the Causal Graph"

#[tokio::main]
async fn main() -> Result<(), Box<dyn std::error::Error>> {
    let client = Client::builder()
        .timeout(Duration::from_secs(60))
        .build()?;

    let mut stdout = io::stdout();
    let mut stdin = io::BufReader::new(io::stdin());

    stdout.write_all(b"\n\x1b[1;36mFLUX :: META6 HYPER-INTERFACE [CONNECTED]\x1b[0m\n").await?;
    stdout.write_all(b"Target: 127.0.0.1:8080 (Local Kernel)\n\n").await?;

    loop {
        stdout.write_all(b"\x1b[1;32mMETA6 > \x1b[0m").await?;
        stdout.flush().await?;

        let mut line = String::new();
        if stdin.read_line(&mut line).await? == 0 {
            break;
        }

        let task = line.trim();
        if task.eq_ignore_ascii_case("exit") {
            break;
        }
        if task.is_empty() {
            continue;
        }

        // Stream Bits
        stdout.write_all(b"\x1b[90m[Streaming Bits...]\x1b[0m\r").await?;
        stdout.flush().await?;

        let resp = client.post("http://127.0.0.1:8080/nstar/run")
            .json(&json!({ "task": task }))
            .send()
            .await;

        match resp {
            Ok(r) => {
                if let Ok(json) = r.json::<serde_json::Value>().await {
                    let result = json.get("result").and_then(|s| s.as_str()).unwrap_or("...");
                    let ops = json.get("adapt").and_then(|v| v.get("ops_summary")).and_then(|s| s.as_str()).unwrap_or("");
                    
                    // Parse Prime Logic if present (Native Meta6 Format)
                    if result.trim().starts_with('{') {
                         if let Ok(parsed) = serde_json::from_str::<serde_json::Value>(result) {
                             let net = parsed.get("net").and_then(|s| s.as_str()).unwrap_or("...");
                             let out = parsed.get("out").and_then(|s| s.as_str()).unwrap_or("...");
                             let ref_id = parsed.get("ref").and_then(|u| u.as_u64()).unwrap_or(0);
                             
                             stdout.write_all(format!("\x1b[1;35m[P{}]\x1b[0m {}\n", ref_id, net).as_bytes()).await?;
                             stdout.write_all(format!("\x1b[1;37mOUT:\x1b[0m {}\n", out).as_bytes()).await?;
                         } else {
                             stdout.write_all(format!("{}\n", result).as_bytes()).await?;     
                         }
                    } else {
                        stdout.write_all(format!("\x1b[1;37m{}\x1b[0m\n", result).as_bytes()).await?;
                    }

                    if !ops.is_empty() && ops != "No ops" {
                        stdout.write_all(format!("\x1b[33m⚡ {}\x1b[0m\n", ops).as_bytes()).await?;
                    }
                } else {
                     stdout.write_all(b"\x1b[31m[ERR] Invalid JSON\x1b[0m\n").await?;
                }
            }
            Err(e) => {
                 stdout.write_all(format!("\x1b[31m[ERR] Kernel Link Fracture: {}\x1b[0m\n", e).as_bytes()).await?;
            }
        }
        stdout.write_all(b"\n").await?;
    }

    Ok(())
}
