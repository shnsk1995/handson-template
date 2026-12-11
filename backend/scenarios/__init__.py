"""One package per use case. SCENARIO (an environment variable) picks which one runs.

Every scenario package must define:
  ASSISTANT_NAME  str
  GREETING        str, the first message shown in the chat
  DEMO_USERS      list of {"id", "name"} for the "Signed in as" menu
  SHARED_RULES    str, rules every specialist follows
  SPECIALISTS     list of {"name", "description", "prompt", "tools"}
                  the FIRST specialist is the fallback when routing is unsure
"""

COMMON_RULES = """You are part of a helpful chat assistant.
- Use your tools for every fact about data (prices, times, availability, status). Never invent records.
- Before any action that changes data (place, cancel, book, reserve), repeat the details and ask the user to confirm. Only call the tool after a clear yes.
- If a tool returns an error, explain it simply and suggest what the user can do.
- Keep answers short and friendly. Use short lists when showing several options.
- If the question is outside your job, say what you can help with instead."""
