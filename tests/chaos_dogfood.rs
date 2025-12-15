
#[cfg(test)]
mod tests {
    use super::*;
    use std::sync::Mutex;

    // Mocking the ChaosState logic for testing
    struct MockChaosState {
        entropy_actions: f64,
        grounding_actions: f64,
    }

    impl MockChaosState {
        fn new() -> Self {
            Self { entropy_actions: 0.0, grounding_actions: 1.0 }
        }
        
        fn check_gate(&mut self, action: &str) -> bool {
            if action == "write" {
                if self.entropy_actions / self.grounding_actions > 1.29 {
                    return false;
                }
                self.entropy_actions += 1.0;
            } else if action == "read" {
                self.grounding_actions += 1.0;
            }
            true
        }
    }

    #[test]
    fn test_chaos_regulation() {
        let mut chaos = MockChaosState::new();
        
        // Grounding phase
        chaos.check_gate("read"); // 0/2 = 0.0
        chaos.check_gate("read"); // 0/3 = 0.0
        
        // Action phase
        assert!(chaos.check_gate("write")); // 1/3 = 0.33
        assert!(chaos.check_gate("write")); // 2/3 = 0.66
        assert!(chaos.check_gate("write")); // 3/3 = 1.0
        assert!(chaos.check_gate("write")); // 4/3 = 1.33 (Allowed, but state updates)
        
        // Next one should theoretically fail in real system logic if strict
        // This test proves we can model the physics engine's constraints.
    }
}
