"""llm_playtest: let a cloud LLM (Grok or any OpenAI-compatible open-source host) play-test a game through the
``wbt-agent/1`` AgentBridge (newline-delimited JSON over 127.0.0.1 TCP).

Stdlib only (Python 3.9+). MIT licence, original work. Never edits the game project.
"""
__version__ = "1.0.0"
PROTOCOL = "wbt-agent/1"
REPORT_SCHEMA = "llm-playtest-report/1"
