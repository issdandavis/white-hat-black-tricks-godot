import pytest

from llmplay import providers as P


EXPECT = {
    "grok": ("https://api.x.ai/v1", "XAI_API_KEY"),
    "hf": ("https://router.huggingface.co/v1", "HF_TOKEN"),
    "openrouter": ("https://openrouter.ai/api/v1", "OPENROUTER_API_KEY"),
    "together": ("https://api.together.xyz/v1", "TOGETHER_API_KEY"),
    "fireworks": ("https://api.fireworks.ai/inference/v1", "FIREWORKS_API_KEY"),
    "groq": ("https://api.groq.com/openai/v1", "GROQ_API_KEY"),
}


@pytest.mark.parametrize("name", sorted(EXPECT))
def test_cloud_presets(name):
    p = P.PRESETS[name]
    assert (p.base_url, p.key_env) == EXPECT[name]
    assert p.default_model and p.needs_key and not p.offline


def test_local_and_mock_presets():
    assert P.PRESETS["local"].base_url == "http://127.0.0.1:8000/v1" and not P.PRESETS["local"].needs_key
    assert P.PRESETS["mock"].offline
    assert set(P.PRESETS) == set(EXPECT) | {"local", "mock"}


def test_grok_default_is_a_fast_model():
    assert "fast" in P.PRESETS["grok"].default_model


def test_resolve_reads_key_from_env_and_never_shows_it():
    r = P.resolve("grok", env={"XAI_API_KEY": "xai-SECRETVALUE123"})
    assert r.api_key == "xai-SECRETVALUE123"
    assert "SECRETVALUE" not in repr(r)
    assert "SECRETVALUE" not in str(r.public())
    assert r.public()["key_source"] == "XAI_API_KEY"


def test_missing_key_message_names_the_variable_only():
    with pytest.raises(P.ProviderError) as e:
        P.resolve("hf", env={})
    assert "HF_TOKEN" in str(e.value)


def test_blank_key_counts_as_missing():
    with pytest.raises(P.ProviderError):
        P.resolve("groq", env={"GROQ_API_KEY": "   "})


def test_key_env_override_and_key_file(tmp_path):
    r = P.resolve("openrouter", key_env="MY_KEY", env={"MY_KEY": "abc12345"})
    assert r.api_key == "abc12345" and r.key_source == "MY_KEY"
    f = tmp_path / "k.txt"
    f.write_text("filekey-9999\n")
    r = P.resolve("together", api_key_file=str(f), env={})
    assert r.api_key == "filekey-9999" and r.key_source == str(f)
    with pytest.raises(P.ProviderError):
        P.resolve("together", api_key_file=str(tmp_path / "nope"), env={})


def test_local_requires_model_no_key():
    with pytest.raises(P.ProviderError):
        P.resolve("local", env={})
    r = P.resolve("local", model="qwen2.5", base_url="http://127.0.0.1:11434/v1/", env={})
    assert r.base_url == "http://127.0.0.1:11434/v1" and r.api_key == ""


def test_plain_http_refused_for_remote_hosts_with_keys():
    with pytest.raises(P.ProviderError):
        P.resolve("grok", base_url="http://example.com/v1", env={"XAI_API_KEY": "abcdefgh"})
    P.resolve("grok", base_url="http://127.0.0.1:9/v1", env={"XAI_API_KEY": "abcdefgh"})      # loopback is fine


def test_bad_provider_and_bad_url():
    with pytest.raises(P.ProviderError):
        P.resolve("nope", env={})
    with pytest.raises(P.ProviderError):
        P.resolve("local", model="m", base_url="ftp://x", env={})


def test_vision_picks_vision_model_unless_overridden():
    r = P.resolve("hf", vision=True, env={"HF_TOKEN": "tok12345"})
    assert r.model == P.PRESETS["hf"].vision_model
    assert P.resolve("hf", vision=True, model="my/model", env={"HF_TOKEN": "tok12345"}).model == "my/model"


def test_key_status_is_boolean_only():
    st = P.key_status({"XAI_API_KEY": "secret", "HF_TOKEN": ""})
    assert st["XAI_API_KEY"] == "set" and st["HF_TOKEN"] == "unset" and st["GROQ_API_KEY"] == "unset"
    assert "secret" not in str(st)
