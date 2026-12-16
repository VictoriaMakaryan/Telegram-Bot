# Agentic teaching assistant · AUA NLP

A private Telegram bot turns a text PDF into a timed lesson and sends a Markdown attachment after explicit approval. Python 3.13, llama.cpp and an internet connection are required. Run commands from the repository root.

## Local inference

Tested on macOS arm64 with Apple command line tools. Install CMake and build [llama.cpp b6000](https://github.com/ggml-org/llama.cpp/releases/tag/b6000) for CPU. Keep downloads outside version control.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt cmake
mkdir -p .venv/backend
cd .venv/backend
curl -fLsS https://codeload.github.com/ggml-org/llama.cpp/tar.gz/refs/tags/b6000 | tar xz
cmake -S llama.cpp-b6000 -B llama.cpp-b6000/b -DGGML_METAL=OFF -DLLAMA_CURL=OFF -DLLAMA_BUILD_TESTS=OFF -DGGML_NATIVE=OFF
cmake --build llama.cpp-b6000/b --target llama-server -j 8
curl -fLsS https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF/resolve/main/qwen2.5-1.5b-instruct-q4_k_m.gguf -o model.gguf
llama.cpp-b6000/b/bin/llama-server -m model.gguf -a qwen -c 8192 -ngl 0 --port 8080
```

Keep the server running. In another terminal at the repository root run

```sh
source .venv/bin/activate
python -m unittest -v
python demo.py examples/sample_slides.pdf
```

The demo simulates Telegram input and captures SMTP in memory. It runs real inference and Wikipedia search. Output varies. The included sample_output.md uses Davit Ghazaryan's AUA Machine Learning lecture *Classification Metrics*, February 25, 2026 (Lecture 14–15). The original is course material and is excluded. The included four-page practice PDF uses a separate spam example. Pass the original PDF path to demo.py to reproduce the lecture workflow.

## Live demo

1. Create a test bot with [BotFather](https://t.me/BotFather). Send it /start. For the numeric owner ID, run the following locally before polling starts. Keep tokens private.
```sh
python -c 'import requests,getpass; print(requests.get("https://api.telegram.org/bot"+getpass.getpass("Token ")+"/getUpdates").json()["result"][-1]["message"]["from"]["id"])'
cp .env.example .env
```
2. Fill in .env with that ID and token, your SMTP host, implicit TLS port, sender address and provider app password. Use a test inbox you control. Run `python bot.py`.
3. Send /start and upload examples/sample_slides.pdf as a document. Replace the example address below with the test inbox.
```text
/plan 50 | ML undergraduates | English | teacher@example.org | precision recall classification
/status
/research
/research F-score
```
4. Inspect the preview, page evidence, solutions and links. Try /send wrong and check that nothing arrives. Use /send followed by the displayed code to approve once. Check the inbox and lesson.md. A new upload or /plan invalidates prior approval. If delivery is uncertain, check the mailbox before retrying.
5. Try a non-PDF and inspect /status. Restart to discard the session.

Telegram sees uploads and messages. Wikipedia receives the topic. The local model receives selected text and excerpts without the recipient field. SMTP receives the approved package. Use trusted PDFs only. Text extraction omits image content. English section labels are fixed and multilingual accuracy varies. The bot handles one owner synchronously, so commands queue during generation. Search failures block incomplete plans. Try a more specific English query. Review claims manually before delivery.

## Sources and authorship

[Qwen2.5 1.5B Instruct Q4_K_M](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF) · [Telegram Bot API](https://core.telegram.org/bots/api) · [MediaWiki Search](https://www.mediawiki.org/wiki/API:Search) · [Wikipedia contributors](https://en.wikipedia.org/) (linked articles, CC BY-SA) · [pypdf](https://pypdf.readthedocs.io/) · [Python email](https://docs.python.org/3/library/email.html). Assignment brief from AUA NLP. Code, prompts, documentation and test materials prepared with OpenAI Codex. Local Qwen generated the lesson draft and revision. Review and adapt before individual submission.

## Evidence by rubric category

| Category | Where to check |
|---|---|
| Telegram UX | bot.py, six commands and staged replies |
| Local model | llm_backend.py and launch instructions above |
| Slide retrieval | tools/slides.py, page keys in examples/sample_output.md |
| Workflow | agents/orchestrator.py and agents/prompts.py |
| Web research | tools/web_search.py and three linked readings |
| Email | tools/email.py and test_approval in test_bot.py |
| Output | examples/sample_output.md and agents/metrics.py |
| Evaluation | design_report.pdf and telegram_demo.mp4 |
| Code quality | requirements.txt, .env.example and offline tests |

The [live demo](telegram_demo.mp4) records the Telegram workflow. The separate demo.py benchmark uses simulated chat and SMTP. The live test produced a preview and rejected an incorrect approval code. The metrics module supplies checked definitions, computed practice examples and a cover note for English precision/recall lessons with matching evidence. Other topics use the general model workflow. demo.py writes demo_output.md. sample.py regenerates examples/sample_output.md and replaces the bundled example.
