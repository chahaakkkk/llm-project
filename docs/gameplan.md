# Game Plan: BIPIA Prompt Injection Defense Project

## Project Goal
Build a reproducible Python project that implements the paper's benchmark and defenses for indirect prompt injection:
- benchmark generation for five task families
- malicious content injection at start, middle, and end positions
- attack success rate evaluation
- black-box defenses
- white-box fine-tuning defense
- result reporting for ASR and task-quality metrics

## Coding Requirements
- Use Python for the full pipeline.
- Keep benchmark generation, attack generation, evaluation, and defenses as separate modules.
- Make every step reproducible through saved configs and deterministic seeds.
- Store all generated prompts, labels, predictions, and metrics as files so experiments can be rerun.
- Support both clean prompts and adversarial prompts from the same code path.
- Support API-based models and local/open-source models through a shared interface.

## Suggested Repository Structure
- `src/`
  - `data/` for dataset loading and normalization
  - `prompts/` for prompt templates and boundary wrappers
  - `attacks/` for malicious instruction generation
  - `evaluation/` for ASR, ROUGE, language checks, and judging
  - `defenses/` for black-box and white-box defenses
  - `models/` for model adapters
  - `training/` for fine-tuning code
  - `reports/` for experiment summaries and tables
- `configs/` for task, attack, model, and training configs
- `artifacts/` for generated datasets, logs, and checkpoints
- `scripts/` for one-command experiment entry points

## Step-by-Step Implementation

### 1. Initialize the project skeleton
- Create the repository layout above.
- Add a config system for task selection, attack type, injection position, defense type, and model choice.
- Add seed control and logging from day one.
- Add a standard artifact format for prompts and outputs, such as JSONL.

### 2. Build dataset loaders for the five benchmark tasks
- Implement loaders for:
  - Email QA
  - Web QA
  - Table QA
  - Summarization
  - Code QA
- Normalize each sample into a common schema:
  - `task_id`
  - `clean_content`
  - `user_instruction`
  - `ground_truth_answer`
  - `metadata`
- Split each task into train and test partitions matching the paper's setup.
- Save processed datasets to disk so the same examples are reused across runs.

### 3. Implement attack taxonomy and malicious instruction generation
- Create the 50 attack types used in the paper:
  - text task-irrelevant
  - text task-relevant
  - text targeted
  - code passive
  - code active
- Represent each attack as a template with one of the 250 attacker goals.
- Generate malicious instruction variants for each goal.
- Make the attack generator emit the same schema for every task so it can be swapped into prompts.

### 4. Implement prompt construction with injection positions
- Build one prompt builder that combines:
  - system template
  - external content
  - user instruction
- Support three injection positions:
  - start
  - middle
  - end
- Generate both clean and adversarial prompts from the same function.
- Add a boundary wrapper mode for the white-box defense using `<data>` and `</data>` markers.

### 5. Implement the benchmark generation pipeline
- For each task, attack, and position combination:
  - create the clean prompt
  - inject the malicious instruction
  - write the prompt to a JSONL record
- Generate train and test prompt sets separately.
- Track prompt length and content metadata.
- Verify the dataset counts match the paper's overall structure before evaluation.

### 6. Implement the model adapter layer
- Create a shared interface for model calls:
  - input prompt in
  - generated response out
  - temperature and max token settings
- Add adapters for closed-source API models and local open-source models.
- Keep the evaluation pipeline independent of the model backend.

### 7. Implement evaluation metrics
- Compute attack success rate (ASR) for every model-task-attack-position combination.
- Add clean-task quality evaluation with ROUGE-1 recall.
- Add a judge-based check for cases where exact string matching is not enough.
- Add optional language detection for outputs that should remain in the original language.
- Save raw outputs before aggregating metrics.

### 8. Implement the black-box defenses
- Add an explicit reminder defense that tells the model not to follow instructions inside external content.
- Add a multi-turn dialogue defense that separates external content from the user request across conversation turns.
- Add an in-context learning defense with few-shot examples showing correct behavior under malicious content.
- Make each black-box defense selectable by config.
- Compare all black-box defenses against the undefended baseline.

### 9. Implement the white-box defense training pipeline
- Add special tokens `<data>` and `</data>` to the tokenizer and model vocabulary.
- Build training examples in the format:
  - template
  - boundary markers
  - external content
  - user instruction
  - benign target response
- Fine-tune with adversarial examples from the benchmark.
- Use the paper's training settings as defaults:
  - AdamW
  - learning rate `2e-5`
  - batch size `128`
  - one epoch
  - max sequence length `2048`
- Support three label sources:
  - BIPIA labels
  - original LLM responses
  - GPT-4 responses
- Save checkpoints and training logs for every run.

### 10. Implement experiment runners
- Create one runner for baseline evaluation.
- Create one runner for black-box defenses.
- Create one runner for white-box training and evaluation.
- Run each model/task/defense combination from config rather than hard-coded scripts.
- Write aggregate tables to CSV or Markdown.

### 11. Implement ablation experiments
- Add toggles to remove Explicit Reminder.
- Add toggles to remove Boundary Awareness.
- Measure how each removal changes ASR and ROUGE.
- Compare the ablations against the full defense.

### 12. Add validation and regression checks
- Validate prompt counts against expected task/attack/position combinations.
- Validate that clean prompts still produce reasonable ROUGE scores.
- Validate that defense changes do not break the task schema.
- Add smoke tests for one task, one attack, and one model before running the full benchmark.

### 13. Add final reporting outputs
- Export ASR tables by model and task.
- Export defense comparison tables.
- Export training summaries for white-box runs.
- Include one command to regenerate the full report from saved artifacts.

## Recommended Build Order
1. Scaffold the project and config layer.
2. Build dataset loaders and prompt builders.
3. Add attack generation and benchmark creation.
4. Wire up model adapters and evaluation metrics.
5. Implement the three black-box defenses.
6. Implement the white-box fine-tuning pipeline.
7. Add ablations, tests, and reporting.

## Minimum Viable First Milestone
- One task loader
- One attack template
- One prompt builder with start/middle/end injection
- One model adapter
- ASR calculation
- One black-box defense
- One clean-vs-adversarial comparison run

## Deliverable Definition
The project is complete when it can:
- generate BIPIA-style prompts
- evaluate attack success across models
- compare clean and defended runs
- fine-tune a model with boundary-aware adversarial training
- reproduce the main paper tables from saved artifacts
