# UnFold AI Hub 🧠

This directory is the central repository for the UnFold AI Career Roadmap engine. It contains the data, training logic, and inference server for our custom-tuned LLMs.

## 📂 Structure
- `/data`: Contains `.json` and `.jsonl` files used for fine-tuning.
- `/notebooks`: Google Colab notebooks for training (QLoRA / Unsloth).
- `/scripts`: Data generation and cleaning utilities.
- `/server`: Python (FastAPI) inference server for local deployment.

## 🚀 Current Phase: Data Collection
We are currently generating "Golden Roadmaps" to fine-tune a Llama 3 model. 

### How to contribute:
1. Use the "Master Prompt" with Claude Pro / GPT-4 to generate roadmap JSONs.
2. Save the output as `data/golden_roadmaps.json`.
3. Run the validation script: `python3 scripts/validate_roadmaps.py`.
4. Ensure the JSON structure matches the `Milestone` interface in the frontend.

### ⚠️ Git Note
This is a dedicated repository (`UnFold-AI`). DO NOT push model weights (`.bin`, `.safetensors`) as they are ignored by `.gitignore`. Keep only code, notebooks, and small datasets here.

## 🛠️ Tools Used
- **Ollama**: For local model testing.
- **Unsloth**: For fast fine-tuning on Colab.
- **FastAPI**: For the future backend bridge.
