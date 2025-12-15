#[derive(Clone, Debug)]
pub struct ChaosState {
    pub entropy_actions: f64,   // Writes
    pub grounding_actions: f64, // Reads
    pub error_count: usize,
}

impl ChaosState {
    pub fn new() -> Self {
        Self {
            entropy_actions: 0.0,
            grounding_actions: 1.0, // Start with non-zero to avoid div/0
            error_count: 0,
        }
    }
    
    pub fn current_ratio(&self) -> f64 {
        self.entropy_actions / self.grounding_actions
    }
    
    pub fn check_gate(&mut self, action_type: &str) -> (bool, String) {
        let target_ratio = 1.29; // From Brain Config
        
        match action_type {
            "write" | "edit" | "create" => {
                let ratio = self.current_ratio();
                if ratio > target_ratio {
                    return (false, format!("🛑 CHAOS LIMIT ({:.2} > {:.2}). Regulation Active.", ratio, target_ratio));
                }
                self.entropy_actions += 1.0;
            },
            "read" | "map" => {
                self.grounding_actions += 1.0;
            },
            _ => {}
        }
        (true, "OK".to_string())
    }
}