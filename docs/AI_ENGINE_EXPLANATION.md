# UnFold Career Roadmap AI Engine: Technical Architecture & Training Guide 🧠

This document serves as the academic and technical reference manual for the **UnFold Career Roadmap Engine**. It explains the theoretical, mathematical, and architectural decisions made to build a production-grade, local, and private career guidance artificial intelligence.

---

## 1. System Architecture & Lifecycle

The lifecycle of the UnFold AI Career Roadmap engine spans four distinct phases: **Data Synthesis**, **Parameter-Efficient Fine-Tuning (PEFT)**, **Model Quantization & Local Serving**, and **Dynamic Application Integration**.

```mermaid
graph TD
    %% Phase 1: Data Synthesis
    subgraph Phase 1: Data Synthesis
        A[10 Golden Roadmaps <br/> Hand-Curated JSON] --> B(scale_dataset.py)
        C[Llama 3.3 70B <br/> Teacher LLM via Groq] --> B
        D[cs_roles.py <br/> 114 Professional Roles] --> B
        B --> E[training_data.jsonl <br/> 158 Synthesized Examples]
    end

    %% Phase 2: Fine-Tuning
    subgraph Phase 2: Fine-Tuning
        E --> F[Unsloth Training Loop <br/> Google Colab GPU]
        G[Llama-3-8B-Instruct <br/> Base Model] --> F
        F --> H[Learned Weights <br/> LoRA Adapters]
    end

    %% Phase 3: Inference Serving
    subgraph Phase 3: Inference Serving
        H --> I(Merge Adapters & Export)
        I --> J[GGUF Format Model <br/> 4-bit/8-bit Quantized]
        J --> K[Ollama Instance <br/> Local Serve]
        L[Modelfile] --> K
    end

    %% Phase 4: Integration
    subgraph Phase 4: Dynamic Integration
        K --> M[Next.js API Route <br/> generate/route.ts]
        M --> N[Student UI <br/> interactive-roadmap]
    end

    style A fill:#e1f5fe,stroke:#0288d1,stroke-width:2px
    style E fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px
    style H fill:#fff9c4,stroke:#fbc02d,stroke-width:2px
    style J fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px
    style K fill:#ffe0b2,stroke:#f57c00,stroke-width:2px
```

---

## 2. Phase 1: LLM-as-a-Teacher Data Synthesis

Training a custom LLM requires a high-fidelity dataset. To maintain the exact style, tone, and JSON structure of "perfect" human-curated roadmaps without manual labor, UnFold implements a **Teacher-Student distillation paradigm**.

### The Synthesis Pipeline
1. **The Golden Seed**: We construct 10 highly comprehensive examples ([golden_roadmaps.json](file:///Users/mostafanasser/Desktop/Graduation%20Project/AAST-UNFOLD-2026/UnFold-AI/data/golden_roadmaps.json)) defining the structure: Milestone Title, Description, specific Tasks, and real Resources.
2. **Contextual Expansion**: A scaling script ([scale_dataset.py](file:///Users/mostafanasser/Desktop/Graduation%20Project/AAST-UNFOLD-2026/UnFold-AI/scripts/scale_dataset.py)) feeds the prompt styling guidelines alongside a target role to a highly capable Teacher Model (`Llama 3.3 70B`).
3. **Instruction Tuning Output**: The outputs are combined into [training_data.jsonl](file:///Users/mostafanasser/Desktop/Graduation%20Project/AAST-UNFOLD-2026/UnFold-AI/data/training_data.jsonl), formatted as instruction-response pairs:
   * **Instruction**: `Generate a career roadmap for a {Role} at {Level} level with {Commitment} hours/week.`
   * **Output**: The fully structured JSON roadmap.

---

## 3. Phase 2: Fine-Tuning Theory (LoRA & QLoRA)

Fine-tuning all 8 billion parameters of our target student model (`Llama-3-8B-Instruct`) is computationally expensive, requiring enterprise-grade cluster GPUs. To train on accessible free hardware (like Google Colab's T4 GPU), UnFold utilizes **PEFT (Parameter-Efficient Fine-Tuning)** with **QLoRA (Quantized Low-Rank Adaptation)**.

### Mathematical Formulation of LoRA
During standard fine-tuning, the model parameters (weights) are updated according to:
$$W = W_0 + \Delta W$$
where $W_0 \in \mathbb{R}^{d \times k}$ represents the frozen pre-trained weight matrix, and $\Delta W$ represents the matrix containing the learned weight updates.

LoRA parameterizes the update matrix $\Delta W$ by factorizing it into two low-rank matrices $A$ and $B$:
$$\Delta W = B \cdot A$$
where $B \in \mathbb{R}^{d \times r}$ and $A \in \mathbb{R}^{r \times k}$, with the rank $r \ll \min(d, k)$. 

```
   Input Vector (x)
      |         \
      |          \
      v           v
  +-------+   +-------+
  |  W_0  |   |   A   | (Down-projection matrix: dimension d -> r)
  |(Frozen|   +-------+
  | 8B ML |       |
  |Weights|       v
  +-------+   +-------+
      |       |   B   | (Up-projection matrix: dimension r -> k)
      |       +-------+
      |           |
      v           v
   (W_0 * x) + (B * A * x) * (alpha / r)
      \           /
       \         /
        v       v
         Output
```

* **Memory Savings**: If $d=4096$, $k=4096$, and $r=16$, the original weight matrix contains $4096 \times 4096 \approx 16.7$ million parameters. The LoRA matrices $A$ and $B$ only contain $(4096 \times 16) + (16 \times 4096) \approx 131,000$ parameters—a **99.2% reduction** in trainable parameters.

### QLoRA Optimizations
QLoRA improves upon LoRA by introducing:
1. **NF4 Quantization (4-bit NormalFloat)**: An information-theoretically optimal quantization scheme for normally distributed data (which LLM weights exhibit). NF4 maps the weights from 16-bit floating point to 4-bit representation without losing significant representation accuracy.
2. **Double Quantization (DQ)**: Quantizes the quantization constants (scales) themselves, saving an additional average of 0.37 bits per parameter.
3. **Paged Optimizers**: Prevents memory out-of-memory (OOM) spikes during backpropagation by leveraging CPU-to-GPU page transfers during memory-intensive optimization steps.

---

## 4. Phase 3: Model Serving & GGUF Quantization

To deliver local, private, and sub-second roadmap generation, the fine-tuned model adapters are merged into the base model and compiled into a single **GGUF** format file.

### GGUF Format vs. Traditional PyTorch Checkpoints
- **Traditional (SafeTensors/PyTorch)**: Requires loading model weights into VRAM using Python libraries (Transformers/Accelerate), consuming significant CPU/RAM overhead and slow initialization.
- **GGUF (GPT-Generated Unified Format)**: Designed by the `llama.cpp` project. It is a single binary file holding both hyperparameters and quantized weights, optimized for CPU/GPU split inference. GGUF maps directly to memory (using `mmap`), enabling instant loading and execution.

### Local Ollama Pipeline
The Next.js frontend calls the local serving API:

```mermaid
sequenceDiagram
    participant UI as Student UI (React)
    participant NextJS as Next.js API Route
    participant Ollama as Ollama API (Port 11434)
    participant Model as unfold-ai Model (GGUF)

    UI->>NextJS: POST /api/career-roadmap/generate { role, level, skills, commitment }
    Note over NextJS: Check LLM_PROVIDER env variable
    NextJS->>Ollama: POST /v1/chat/completions (OpenAI SDK / HTTP)
    Ollama->>Model: Load & Query Quantized GGUF
    Model-->>Ollama: Return JSON format roadmap
    Ollama-->>NextJS: Return JSON Response
    NextJS-->>UI: Serve formatted milestones & resources
```

---

## 5. Summary of Training Workflow (Google Colab)

To complete the fine-tuning process:
1. **Load Unsloth Framework**: Unsloth bypasses slow PyTorch code paths, achieving up to 2x speedups.
2. **Import Llama-3-8B-Instruct**: Use the instruction-tuned Llama model as the base.
3. **Apply PEFT configuration**: Target modules like `q_proj`, `k_proj`, `v_proj`, and `o_proj`.
4. **Compile & Execute**: Train on `training_data.jsonl` using a Supervised Fine-Tuning (SFT) Trainer.
5. **Quantize and Export**: Save directly to GGUF format (recommended: `q4_k_m` for 4-bit medium quantization to run easily on 8GB RAM laptops).
