import sys
import json
import native_loop

def console():
    print("\n🔮 META6 HYPER-CONSOLE [Connected]")
    print("Type your intent (Bits) to stream into the Causal Graph.")
    print("Type 'exit' to disconnect.\n")

    # Load Brain
    try:
        with open("prompts/META_OMNI.md", "r") as f:
            system_prompt = f.read()
    except FileNotFoundError:
        print("❌ Brain not found (prompts/META_OMNI.md). Bootstrapping default.")
        system_prompt = "You are Meta6. Respond in JSON."

    while True:
        try:
            user_input = input("META6 > ")
            if user_input.lower() in ["exit", "quit"]:
                break
            if not user_input.strip():
                continue

            # Stream Bits
            print("🌊 Streaming...")
            response_str = native_loop.call_llm(system_prompt, user_input)
            
            if response_str:
                try:
                    response = json.loads(response_str)
                    
                    # Display Prime Packet
                    ref = response.get("ref", "N/A")
                    net = response.get("net", "...")
                    out = response.get("out", "...")
                    
                    print(f"\n[P{ref}] {net}")
                    print(f"OUT: \033[96m{out}\033[0m")
                    
                    # Execute Ops
                    if "ops" in response:
                        print("⚡ Actuating...")
                        native_loop.execute_ops(response["ops"])
                        
                except json.JSONDecodeError:
                    print(f"Result: {response_str}")
            
            print("") # Newline

        except KeyboardInterrupt:
            break
        except Exception as e:
            print(f"Error: {e}")

    print("\n🔌 Disconnected.")

if __name__ == "__main__":
    console()
