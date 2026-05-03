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
2. Save the output as `data/golden_roadmaps_v1.json`.
3. Ensure the JSON structure matches the `Milestone` interface in the frontend.

## 🛠️ Tools Used
- **Ollama**: For local model testing.
- **Unsloth**: For fast fine-tuning on Colab.
- **FastAPI**: For the future backend bridge.
