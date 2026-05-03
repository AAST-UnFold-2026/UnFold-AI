# UnFold AI Master Workflow 🧠

This document explains the technical lifecycle of the UnFold Career Roadmap engine.

## Phase 1: Data Synthesis (Current Phase)
**Goal**: Create a large dataset of high-quality examples.
- **Golden Roadmaps**: 10 hand-curated "perfect" examples that define the style.
- **Scaling Script**: `scale_dataset.py` uses the Llama 3.3 70B "Teacher" model to generate 50-100 specialized roadmaps in the same style.
- **Result**: A `training_data.jsonl` file where each line is one training example.

## Phase 2: Fine-Tuning (The Brain Update)
**Goal**: Teach a small model (Llama-3-8B) to act exactly like the Teacher.
- **Platform**: Google Colab (using free GPUs).
- **Library**: [Unsloth](https://github.com/unslothai/unsloth). It makes training 2x faster and uses 70% less memory.
- **Process**:
    1. Upload `training_data.jsonl` to Colab.
    2. Load a base `Llama-3-8B-Instruct` model.
    3. Run the training loop for 1-3 epochs.
    4. Save the "LoRA adapters" (the learned changes).

## Phase 3: Inference (The Local API)
**Goal**: Run your custom model locally without needing external APIs.
- **Platform**: Local machine (Ollama or Python FastAPI).
- **Setup**:
    1. Export the fine-tuned model as a `.GGUF` file.
    2. Load it into **Ollama** (`ollama create unfold-ai -f Modelfile`).
    3. Start the server.
- **Next.js Integration**: Change the API URL in `.env` to point to `localhost:11434` (Ollama) or your FastAPI port.

## Phase 4: Dynamic Integration
**Goal**: Make the AI feel alive.
- **Dynamic Milestones**: The model is trained to decide between 3 and 8 milestones based on the user's role.
- **Domain Focus**: Currently optimized for Computer Science and Tech roles.

---

### 🛡️ Best Practices for the Team
- **Don't Push Weights**: Never `git push` files ending in `.bin`, `.safetensors`, or `.gguf`.
- **Verify JSON**: Always run `scripts/validate_roadmaps.py` before training.
- **Version the Data**: If you change the prompt, rename the output to `training_data_v2.jsonl`.
