---
name: diagnose-connection
description: Diagnose anthropic.APIConnectionError, "Connection error", SSL CERTIFICATE_VERIFY_FAILED, or uv download/TLS failures when running this repo's examples, including on the corporate network with TLS inspection.
---

# Diagnose API connection errors

`APIConnectionError: Connection error.` hides the real cause. On the corporate network the cause is usually TLS inspection: `CERTIFICATE_VERIFY_FAILED: self signed certificate in certificate chain`.

## Steps

1. **Check that the script runs in the uv environment** and that the SDK is the locked 2.x version:
   ```powershell
   uv run python -c "import anthropic; print(anthropic.__version__)"
   ```
   Old versions (e.g. 0.51 with httpx 0.28) failed on the corporate proxy, and the locked 2.x SDK works. If the version is old or the script was run with a bare `python`, run `uv sync` and run it again with `uv run`.
2. **Get the real cause.** Run a minimal call and print the exception chain (`err.__cause__`). Look for `CERTIFICATE_VERIFY_FAILED`, DNS failures or proxy errors.
3. **Check the network basics** without revealing secrets:
   - `Test-NetConnection api.anthropic.com -Port 443`
   - whether `HTTPS_PROXY`/`HTTP_PROXY` are set
   - whether a key is present, checked with a bool and never by printing `.env`
4. **Fallbacks for TLS inspection:**
   - If uv itself fails to download packages or Python, use `UV_NATIVE_TLS=1` or `uv sync --native-tls`.
   - If a script fails, run `uv add truststore` and call this before creating the client:
     ```python
     import truststore; truststore.inject_into_ssl()
     ```
     Only add this if step 1 didn't fix it, and tell the user it changes the dependencies.
5. **Report** the root cause and the fix, and update the Troubleshooting section of README.md if a new cause turns up.
