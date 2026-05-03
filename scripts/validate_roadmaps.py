import json
import os

def validate_roadmaps(file_path):
    if not os.path.exists(file_path):
        print(f"❌ Error: {file_path} not found.")
        return

    try:
        with open(file_path, 'r') as f:
            data = json.load(f)
        
        print(f"✅ JSON is valid. Found {len(data)} roadmaps.")
        
        for i, roadmap in enumerate(data):
            role = roadmap.get('output', {}).get('role', 'Unknown')
            milestones = roadmap.get('output', {}).get('milestones', [])
            
            if len(milestones) == 6:
                print(f"  - {i+1}. {role}: 6 Milestones (Correct)")
            else:
                print(f"  - {i+1}. {role}: {len(milestones)} Milestones (Expected 6) ⚠️")
                
    except Exception as e:
        print(f"❌ JSON parsing error: {e}")

if __name__ == "__main__":
    # Path relative to repo root
    validate_roadmaps('data/golden_roadmaps.json')
