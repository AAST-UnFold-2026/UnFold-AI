# UnFold AI Technology Stack 🛠️

These are the tools we use to build the Career Roadmap engine.

### 1. Model Architecture: Llama 3.3
- **Base Model**: Llama-3-8B-Instruct (Small, fast, runs on a laptop).
- **Teacher Model**: Llama-3.3-70B (Via Groq) — used to generate our high-quality training data.

### 2. Training: Unsloth & QLoRA
- **QLoRA**: A technique that allows us to fine-tune massive models on a single free GPU (like Google Colab's T4).
- **Unsloth**: An open-source library that optimizes the training process, making it much faster than standard Hugging Face code.

### 3. Data: JSONL
- **JSON Lines**: Every training example must be a valid JSON object on its own single line. This is the standard format for LLM instruction tuning.

### 4. Serving: Ollama & GGUF
- **GGUF**: A file format optimized for running LLMs on consumer hardware (Macs/PCs).
- **Ollama**: A tool that handles the "Inference" (running the model). It provides a clean API for our Next.js frontend to talk to.
