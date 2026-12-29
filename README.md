# plan-risk-es

Tell it about your project in Spanish, the way you would tell a friend. It asks for what is missing and answers the question that matters: **will you finish on time?**

- **A small local model** (`qwen3.5:4b`) reads the text and extracts tasks, durations and dependencies.
- **Code** checks that data against what the person wrote, then computes the critical path and a Monte Carlo simulation with [moncapro](https://github.com/mistamichael/moncapro).

Dataset: [echevemaster/plan-risk-es](https://huggingface.co/datasets/echevemaster/plan-risk-es) on Hugging Face.

Fine-tuned model (experimental): [echevemaster/plan-risk-es-qwen3-1.7b-lora](https://huggingface.co/echevemaster/plan-risk-es-qwen3-1.7b-lora).

## Example

> **Person:** Hasme un cronograma para cambiar las computadoras de la oficina en 2 meses
>
> **Assistant:** suggests tasks, then asks for durations and order
>
> **Result:** 20 working days if everything goes as usual, 26 days for 80 % confidence, and a 100 % chance of meeting the 42-day deadline

## Try it

You need Python 3.12, [uv](https://docs.astral.sh/uv/) and [Ollama](https://ollama.com) running.

```bash
ollama pull qwen3.5:4b
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -r requirements.txt
.venv/bin/python app.py   # http://127.0.0.1:7860
```

Tests do not need Ollama: `.venv/bin/python -m pytest`

## What I learned

1. **Small models find the tasks but confuse the relations.** `qwen3.5:4b` often wrote "at the same time as" where the text said "after". Setting every relation to finish-to-start in code worked better than asking the model to do it: 93 against 74 (dependency F1 on new texts).
2. **A fix must be confirmed on new texts.** That rule was chosen by looking at errors, so it was run again on ten new projects with the prompt, scorer and texts frozen beforehand.
3. **People rarely write a complete plan.** Among 20,446 real Spanish chats from WildChat-1M, a keyword filter and manual review found 2 messages with tasks and durations, and 12 conversations asking for a schedule without them. That is why the assistant asks questions.
4. **The model takes the assistant's own questions for facts.** It now reads only the person's words, and code drops tasks, durations and orderings that do not appear there.
5. **More of the same data did not help.** Fine-tuning a 1.7B model with 400 synthetic texts scored about the same on validation as with 100. The next version needs messages from real people.
6. **Run your own quick start before publishing.** The scores looked good, but the example in the model card, a project of two tasks, made the model invent four more. No training text had fewer than four tasks.

## Results

Percentages, one run per model at temperature 0. Regenerate with `python -m src.report`.

**Test: 10 new projects**, with one worked example in the prompt.

| | qwen3.5:2b | gemma4:e2b | qwen3.5:4b |
|---|---|---|---|
| Tasks (F1) | 98 | 94 | 99 |
| Exact durations (%) | 76 | 68 | 96 |
| Dependencies (F1) | 81 | 82 | 65 |
| Dependencies, every relation set to FS by code (F1) | 81 | 78 | 93 |
| Missing durations detected (of 4) | 3 | 1 | 4 |
| Plans without errors, FS by code (of 10) | 1 | 1 | 4 |

**Validation: 12 texts of 5 projects**, without / with the worked example.

| | qwen3.5:2b | gemma4:e2b | qwen3.5:4b |
|---|---|---|---|
| Tasks (F1) | 96 / 97 | 96 / 99 | 99 / 99 |
| Exact durations (%) | 46 / 76 | 69 / 56 | 77 / 91 |
| Dependencies (F1) | 51 / 67 | 76 / 81 | 77 / 63 |
| Dependencies, `--default-fs` instruction (F1) | 64 / 69 | 63 / 77 | 83 / 68 |
| Dependencies, every relation set to FS by code (F1) | 63 / 69 | 75 / 80 | 89 / 88 |
| Missing durations detected (of 5) | 3 / 3 | 2 / 3 | 5 / 5 |

## Fine-tuned model

A LoRA adapter for Qwen3-1.7B (4-bit), trained on a MacBook Air in about 20 minutes with 100 texts. Code builds each text from a random plan and phrases written by the author, so the correct answer is known. Same 10 test projects, no worked example, free-form JSON repaired by `src/answers.py` and `src/links.py`. Regenerate with `python -m src.report_tuned`.

| | Original | First version | Published |
|---|---|---|---|
| Tasks (F1) | 69 | 84 | 88 |
| Exact durations (%) | 16 | 77 | 85 |
| Dependencies (F1) | 2 | 54 | 62 |
| Missing durations detected (of 4) | 0 | 1 | 2 |
| Plans without errors (of 10) | 0 | 0 | 0 |

The published version was the second to use the test set, after the fix described in point 6. The demo still uses `qwen3.5:4b`, which is clearly better.

To train it again on a Mac with Apple silicon:

```bash
uv venv --python 3.12 .venv-train
uv pip install --python .venv-train/bin/python mlx-lm==0.32.2
.venv/bin/python -m src.phrases 100   # writes training/train.jsonl and valid.jsonl
.venv-train/bin/mlx_lm.lora --model mlx-community/Qwen3-1.7B-4bit --train --data training \
  --iters 200 --batch-size 1 --num-layers 16 --learning-rate 1e-4 --max-seq-length 2048 \
  --mask-prompt --grad-checkpoint --steps-per-eval 50 --val-batches -1 --save-every 50 --adapter-path training/adapter
```

The published weights are those of step 150, which had the lowest validation loss.

## Limitations

- **All 22 texts were written by an LLM (Claude)** and no native speaker of each country has reviewed them. They are tidier than real messages.
- **The sets are small.** A difference of one or two answers can be chance.
- **The rule has a cost.** Four of the 82 correct links in the test set are not finish-to-start, so those four texts can never be fully right.
- **The assistant has only been tried on a few written conversations**, not with real users. Its word matching is a heuristic.
- **Four more texts were used while choosing the fix.** They are not published because their source sets no licence, and the tables above leave them out.

## Layout

| Path | Contents |
|---|---|
| `app.py`, `src/assistant.py` | The demo and its conversation logic |
| `src/simulate.py` | Plan validation, critical path and simulation |
| `src/evaluate.py`, `src/score.py`, `src/report.py` | Run a model, score it, print the tables |
| `data/` | Validation texts and plans; `data/heldout/` holds the test set |
| `results/` | Saved model answers; `heldout/FROZEN.txt` has the checksums taken before the test run (the code has changed since, the texts have not) |
| `data/training/`, `src/phrases.py` | The author's phrases as templates, and the training text generator |
| `src/training_data.py` | Random plans, and an earlier generator that used a local model (slow, few usable texts) |
| `src/answers.py`, `src/links.py`, `src/names.py` | Read an answer, repair its links, compare task names |
| `src/evaluate_tuned.py`, `src/report_tuned.py` | Run a model with mlx-lm and print the fine-tuning table |
| `src/publish.py`, `dataset/README.md` | Build the dataset folder in `dist/`. It uploads nothing |
| `src/publish_model.py`, `model/` | Build the model folder in `dist/`. It uploads nothing |
| `docs/` | Sources, search for real data, and a writing guide for contributors |

Evaluate a model:

```bash
.venv/bin/python -m src.evaluate qwen3.5:4b --example            # validation
.venv/bin/python -m src.evaluate qwen3.5:4b --example --heldout  # test
```

## Licence

Code under [MIT](LICENSE). Texts, plans and annotations in `data/` under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The fine-tuned model is under Apache 2.0, like Qwen3.

The code, texts and documentation were written with the help of Claude, an AI assistant. The author wrote the phrases used for training; Claude adapted them into templates.
