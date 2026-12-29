---
language:
- es
license: apache-2.0
base_model: mlx-community/Qwen3-1.7B-4bit
base_model_relation: adapter
library_name: mlx
pipeline_tag: text-generation
datasets:
- echevemaster/plan-risk-es
tags:
- mlx
- lora
- information-extraction
- structured-output
- project-management
---

# plan-risk-es-qwen3-1.7b-lora (v0.1, experimental)

Turns a project described in everyday Latin American Spanish into a structured plan: tasks, dependencies, minimum/likely/maximum durations and a deadline. It is a small LoRA adapter for Qwen3-1.7B (4-bit), trained on a MacBook Air.

**En español:** le contás un proyecto como en un chat y devuelve el plan ordenado en JSON. Es un experimento: mejora mucho al modelo original, pero todavía se equivoca seguido, sobre todo con las dependencias. Revisa siempre el plan antes de usarlo.

> **Do not use its output unchecked.** None of the 10 test plans came out fully correct. It misses about 4 in 10 dependencies, merges or loses tasks in some texts, and noticed only 2 of 4 missing durations.

## Results

Test split of [plan-risk-es](https://huggingface.co/datasets/echevemaster/plan-risk-es): 10 texts, with the model and all code fixed before the run. No worked example in the prompt.

| | Original Qwen3-1.7B 4-bit | This adapter |
|---|---|---|
| Tasks found (F1) | 69 % | **88 %** |
| Exact durations | 16 % | **85 %** |
| Dependencies (F1) | 2 % | **62 %** |
| Correct deadline | 6 of 10 | **10 of 10** |
| Missing duration noticed | 0 of 4 | **2 of 4** |
| Missing duration made up | 0 of 4 | 0 of 4 |
| Unreadable answers | 4 | **0** |
| Plans with no mistakes | 0 | 0 |

**This was the second use of the test split.** A first version scored 84 %, 77 % and 54 % on tasks, durations and dependencies. Trying it on a two-task project showed that it invented tasks, because its training texts had at least four. The training was repeated with projects of two to nine tasks, and one rule about circles was added. No test text guided those changes, but the numbers above are slightly less independent than a first run.

An unreadable answer counts as an empty plan. Both columns include three small code rules, which `example.py` also applies: read a plan that was closed too early, match a dependency to its task when the model varied the name, and remove impossible circles. Without the last two, dependencies are 38 % for this adapter.

On the 12 validation texts it scored 89 % (tasks), 79 % (durations) and 57 % (dependencies), and noticed 4 of 5 missing durations.

For comparison, `qwen3.5:4b` with a worked example and code rules reaches 99 %, 96 % and 93 % on the same test texts. **If you need quality, use that instead.**

## Use

Needs a Mac with Apple silicon and `pip install mlx-lm`. Download this repository and run its example:

```bash
hf download echevemaster/plan-risk-es-qwen3-1.7b-lora --local-dir plan-model
python plan-model/example.py "Mira, la cosa es así. Pintar nos puede tomar 5 días, 3 si todo sale bien y 7 si se complica. Apenas termine de pintar, me mudo. Tenemos 10 días hábiles."
```

`prompt.txt` holds the exact prompt used in training. A different prompt will give worse answers.

## Training

- **Data:** 100 synthetic texts. Code generated random plans and told them with 54 short templates. The author wrote the phrases by hand, using wording from several countries, and an AI assistant (Claude) adapted them into templates. A local model, `qwen3.5:4b`, proposed the task names. 23 topics, 19 of them used for training, none shared with the evaluation projects.
- **Method:** LoRA with mlx-lm 0.32.2, rank 8, last 16 layers, learning rate 1e-4, batch size 1. The published weights are from step 150 of 200, where the loss on the four held-back topics was lowest.
- **Projects:** two to nine tasks each.
- **What did not help:** 400 more varied texts and 600 steps gave about the same validation score as 100 texts.

## Limits

- The evaluation texts were written by an LLM, not by real people. Expect worse results on real messages.
- The test set is small: one text changes a score by several points.
- The training texts repeat a few sentence patterns. Order that is only implied is often missed.
- Durations are working days.

## Licence

Apache 2.0, like [Qwen3-1.7B](https://huggingface.co/Qwen/Qwen3-1.7B) by the Qwen team and its [4-bit conversion](https://huggingface.co/mlx-community/Qwen3-1.7B-4bit) by mlx-community. This repository contains only the adapter weights, which change the behaviour of the base model as described above.
