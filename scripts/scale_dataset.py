import os
import json
import time
from groq import Groq
from cs_roles import ROLES

# Load API Key - ensure this matches your .env or environment variable
GROQ_API_KEY = os.environ.get("GROQ_API_KEY")

if not GROQ_API_KEY:
    print("❌ Error: GROQ_API_KEY not found in environment variables.")
    exit(1)

client = Groq(api_key=GROQ_API_KEY)

# Configuration
INPUT_FILE = 'data/golden_roadmaps.json'
OUTPUT_FILE = 'data/training_data.jsonl'
MODEL = "llama-3.1-8b-instant"

def generate_roadmap(role):
    prompt = f"""
    Act as a Senior Career Architect at UnFold. 
    Generate a high-fidelity career roadmap for the role: {role}.
    
    RULES:
    1. Decide the number of milestones based on complexity (between 3 and 8).
    2. Output ONLY a valid JSON object matching this schema:
    {{
      "instruction": "Generate a career roadmap for {role}.",
      "output": {{
        "role": "{role}",
        "milestones": [
          {{
            "title": "Milestone Title",
            "description": "Clear explanation.",
            "tasks": ["Task 1", "Task 2", "Task 3"],
            "resources": ["Resource 1", "Resource 2"]
          }}
        ]
      }}
    }}
    
    Ensure tasks are actionable and resources are real, high-quality named sources.
    """
    
    try:
        chat_completion = client.chat.completions.create(
            messages=[{"role": "user", "content": prompt}],
            model=MODEL,
            response_format={"type": "json_object"}
        )
        return json.loads(chat_completion.choices[0].message.content)
    except Exception as e:
        print(f"  ⚠️ Error generating {role}: {e}")
        return None

def main():
    print(f"🚀 Starting dataset scaling for {len(ROLES)} roles...")
    
    # Load existing roles to avoid duplicates
    existing_roles = set()
    if os.path.exists(OUTPUT_FILE):
        with open(OUTPUT_FILE, 'r') as f:
            for line in f:
                try:
                    data = json.loads(line)
                    role_name = data.get('output', {}).get('role')
                    if role_name:
                        existing_roles.add(role_name)
                except:
                    continue
    
    print(f"ℹ️ Found {len(existing_roles)} existing roadmaps. Skipping duplicates.")
    
    processed_count = 0
    with open(OUTPUT_FILE, 'a') as f:
        for i, role in enumerate(ROLES):
            if role in existing_roles:
                continue
                
            print(f"[{i+1}/{len(ROLES)}] Generating: {role}...", end="", flush=True)
            
            roadmap = generate_roadmap(role)
            if roadmap:
                f.write(json.dumps(roadmap) + '\n')
                print(" ✅")
                processed_count += 1
            
            # Rate limiting / polite pause
            time.sleep(1) 

    print(f"\n🎉 Finished! Added {processed_count} new roadmaps to {OUTPUT_FILE}")

if __name__ == "__main__":
    main()
