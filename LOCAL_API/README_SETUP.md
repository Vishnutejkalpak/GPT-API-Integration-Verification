# Local setup
Python 3.9+ only; no pip packages. Open two terminals in INPUT_FILES/LOCAL_API.
Choose a fresh arbitrary local token (not an actual API key). In both terminals set the same value using `export LOCAL_API_TOKEN='your-local-token'` (macOS/Linux) or `$env:LOCAL_API_TOKEN='your-local-token'` (PowerShell). Optional LOCAL_API_PORT defaults to 8765; use the same port in both terminals.
Terminal 1: `python gateway.py`. Terminal 2: `python test_client.py T01` then `python test_client.py all --out evidence.json`. Stop with Ctrl+C. If using Postman, import ../GPT_Local.postman_collection.json, set local_token locally and base_url if port changed; never export token or raw request logs. Python client is preferred for sanitized evidence. Do not change gateway.py. No external API calls.
