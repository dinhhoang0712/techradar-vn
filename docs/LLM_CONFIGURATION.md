# Shared LLM configuration

All application LLM requests use the repository-root `.env`:

```dotenv
LLM_PROVIDER=openai
LLM_MODEL=gpt-6.2-sol
LLM_API_KEY=
LLM_MAX_OUTPUT_TOKENS=1024
```

`LLM_PROVIDER` selects `openai`, `gemini`, or `groq`. Set `LLM_MODEL` to a model supported by that provider, and set `LLM_API_KEY` to that provider's key. `LLM_MAX_OUTPUT_TOKENS` applies to generation, clustering labels, and Tech Dedup requests. The `.env` file is ignored by Git; never place a real key in source, documentation, command output, or committed environment examples.

The shared settings are passed through Docker Compose to `ai-rag-core`, `data-platform`, and `ml-clustering`. Their runtime clients read the same provider, model, key, and output limit. ML Clustering's `params.yaml` retains experiment-specific labeling fields, but active provider/model values are overridden from the shared `.env`.

After changing `.env`, recreate the affected containers so Docker passes the new environment. Do not start scheduled or write-capable services solely to test LLM connectivity. `RUN_JOBS_ON_START` should remain `false`.

The key pasted into a conversation is considered exposed. Revoke it and create a replacement before setting `LLM_API_KEY`. ChatGPT Plus and API Platform are separate products: this application requires an API Platform project key, and its requests use that API project's billing and limits. ChatGPT Plus does not include the API credit benefit; OpenAI currently lists that benefit for eligible Pro and Business subscriptions. Check the API account's billing and limits before running paid requests.
