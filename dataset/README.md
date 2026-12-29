---
language:
- es
license: cc-by-4.0
pretty_name: "plan-risk-es: project plans in Latin American Spanish"
size_categories:
- n<1K
tags:
- project-management
- information-extraction
- structured-output
- scheduling
- risk-analysis
- synthetic
configs:
- config_name: default
  data_files:
  - split: validation
    path: data/validation.jsonl
  - split: test
    path: data/test.jsonl
---

# plan-risk-es

Project descriptions in Latin American Spanish, each paired with its correct plan: tasks, dependencies, minimum/likely/maximum durations and a deadline. Some texts leave one duration out on purpose, to check whether a model reports the gap or invents a number.

**En español:** 22 descripciones de proyectos (mudanzas, reformas, eventos, software, trámites) con su plan correcto. Sirve para medir si un modelo extrae bien el plan y si avisa cuando falta un dato. Los textos los escribió un LLM; no son mensajes de personas reales.

> **Read this first.** All 22 texts were written by an LLM (Claude) and no native speaker from each country has reviewed them. They are tidier and more complete than what people usually write. The set is small: use it to compare models, not to train them.

Code, evaluation and a local demo: [github.com/echevemaster/plan-risk-es](https://github.com/echevemaster/plan-risk-es)

Fine-tuned model, experimental: [plan-risk-es-qwen3-1.7b-lora](https://huggingface.co/echevemaster/plan-risk-es-qwen3-1.7b-lora). It was trained on separate synthetic texts, not on this dataset.

## The task

Given `text`, produce `plan`. The schedule and its risk are not part of the answer: once the plan is right, code can compute the critical path and a Monte Carlo simulation.

| Split | Texts | Projects | Texts with a missing duration |
|---|---|---|---|
| `validation` | 12 | 5 | 5 |
| `test` | 10 | 10 | 4 |

The splits share no project. In `validation`, several texts describe the same plan, so they are not independent. Prompts and scoring were adjusted while looking at `validation` and four unpublished texts; `test` was run after both were frozen.

## Fields

| Field | Meaning |
|---|---|
| `id`, `case_id` | The text and the project it describes |
| `text` | The description, the model's input |
| `country` | Country whose wording it imitates: AR, CL, CO, CR, EC, MX, PE, UY |
| `style` | `chat`, `voice`, `notes` or `formal` |
| `domain` | Type of project |
| `author` | `llm` for every text in this version |
| `missing` | Durations the text leaves out, such as `internet.duration` |
| `plan.deadline_days` | Total time available |
| `plan.tasks[]` | `id`, `name`, `min`, `likely`, `max`, `depends_on[]` and `aliases[]` |
| `source` | What the project is based on, and which parts are assumptions |

- All durations are **working days**. One week is 5.
- A missing duration has `min`, `likely` and `max` set to `null`.
- `depends_on[].type` is `FS` (starts after the other ends), `SS` (starts when the other starts) or `FF` (cannot end before the other ends).
- `aliases` are word fragments used only to match the task names a model writes. Do not show them to the model.

## Use

```python
from datasets import load_dataset

test = load_dataset("echevemaster/plan-risk-es", split="test")
print(test[0]["text"])
print(test[0]["plan"])
```

`score.py` is included and has no dependencies:

```python
from score import score, total

counts = [score(row["plan"], predictions[row["id"]]) for row in test]
print(total(counts))
```

A prediction has the same shape as `plan`, without `id` or `aliases`; `depends_on[].task` holds the name of the other task.

## Baselines

Results on `test`, one run per model at temperature 0, with one worked example in the prompt using quantized versions served locally by Ollama (nvfp4 for `qwen3.5:4b` and `gemma4:e2b`, mxfp8 for `qwen3.5:2b`):

| | qwen3.5:2b | gemma4:e2b | qwen3.5:4b |
|---|---|---|---|
| Tasks (F1) | 98 | 94 | 99 |
| Exact durations (%) | 76 | 68 | 96 |
| Dependencies (F1) | 81 | 82 | 65 |
| Dependencies, every relation set to FS by code (F1) | 81 | 78 | 93 |
| Missing durations detected (of 4) | 3 | 1 | 4 |

With 10 texts, a difference of one or two answers can be chance.

## How it was made

1. Fifteen plans were written from public guides and invented situations. `source.from_source` lists what comes from the reference and `source.assumed` what does not. All deadlines and nearly all minimum and maximum durations are assumptions.
2. An LLM wrote the texts from the plans. Regional wording comes from public pages plus the model's own knowledge.
3. Automatic tests check that every number in a plan appears in its text, and that each complete plan can be scheduled.

## Limitations

- **Synthetic text.** Results here do not show how a model handles real messages.
- **Unreviewed regional Spanish.** The country label is an intention, not a verified dialect.
- **Few relation types.** Nearly all dependencies are `FS`, so a system that always answers `FS` scores well.
- **Invented durations.** Do not use them to estimate real projects or paperwork.

## Sources and licence

The texts, plans and annotations are released under **CC BY 4.0**, and `score.py` under the **MIT** licence.

Projects based on a reference link it in `source.url`; it is `null` for invented ones. No text is copied from a source, and no private data about real people is included.
