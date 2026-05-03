import json

def convert_to_jsonl(input_file, output_file):
    try:
        with open(input_file, 'r') as f:
            data = json.load(f)
        
        with open(output_file, 'w') as f:
            for entry in data:
                # This format is standard for Llama 3 Instruction Fine-tuning
                json_line = json.dumps(entry)
                f.write(json_line + '\n')
        
        print(f"✅ Successfully converted {len(data)} roadmaps to {output_file}")
    except Exception as e:
        print(f"❌ Conversion error: {e}")

if __name__ == "__main__":
    convert_to_jsonl('data/golden_roadmaps.json', 'data/training_data.jsonl')
