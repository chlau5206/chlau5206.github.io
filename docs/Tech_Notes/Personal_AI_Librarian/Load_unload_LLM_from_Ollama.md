---
title: Load Unload Llm From Ollama
category: Tech_Notes
tags:
  - Tech_Notes
  - Personal_AI_Librarian
status: in progress
created: 2026-11-28
updated: 2026-11-28
---
## Step 1: Unload `qwen2.5:7b` from RAM

If `qwen2.5:7b` is currently sitting in memory, run:

bash

```
ollama stop qwen2.5:7b
```

Use code with caution.

_(Optional: If you also want to delete it from your hard drive to free up ~4.7 GB of disk space, run `ollama rm qwen2.5:7b`.)_

## Step 2: Download & Load `qwen3:4b`

Download `qwen3:4b` to your laptop:

bash

```
ollama pull qwen3:4b
```

Use code with caution.

Once the download finishes, pre-load it into memory (or just start using it in AnythingLLM):

bash

```
ollama run qwen3:4b ""
```

Use code with caution.

_(Running it with empty quotes `""` loads the model into RAM without opening an interactive terminal chat.)_

## Step 3: Verify Only `qwen3:4b` Is in RAM

Check what is currently consuming your 8 GB of free RAM:

bash

```
ollama ps
```

Use code with caution.

You should see **only `qwen3:4b`** listed (using around ~3.2–3.5 GB). If `nomic-embed-text` is also listed and you don't need it pinned right now, run `ollama stop nomic-embed-text` to reclaim another ~300 MB.

Step 4: Switch the Model in AnythingLLM

1. Open **AnythingLLM** and click the **Settings** (gear icon) in the bottom-left corner.
2. Go to **LLM Preference**.
3. Change the **Chat Model Selection** dropdown from `qwen2.5:7b` to **`qwen3:4b`**.