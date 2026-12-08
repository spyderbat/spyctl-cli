"""get agents hides archived agents unless --archived, reading the flag per agent from /source/."""

import pytest
from pytest_mock import MockerFixture

from spyctl.commands.get.agents import handle_get_agents

# Two agents on one machine (a reinstall): /source/ returns a row per agent.
SEARCH_ROWS = [
    {
        "id": "agent:old",
        "muid": "mach:shared",
        "hostname": "h1",
        "status": "Offline",
        "agent_version": "v1",
    },
    {
        "id": "agent:new",
        "muid": "mach:shared",
        "hostname": "h1",
        "status": "Normal",
        "agent_version": "v2",
    },
    {
        "id": "agent:solo",
        "muid": "mach:solo",
        "hostname": "h2",
        "status": "Normal",
        "agent_version": "v2",
    },
]
SOURCE_ROWS = [
    {
        "uid": "mach:shared",
        "agent_uid": "old",
        "archived": True,
        "runtime_description": "h1",
        "last_data": "x",
    },
    {
        "uid": "mach:shared",
        "agent_uid": "new",
        "archived": False,
        "runtime_description": "h1",
        "last_data": "x",
    },
    {
        "uid": "mach:solo",
        "agent_uid": "solo",
        "archived": False,
        "runtime_description": "h2",
        "last_data": "x",
    },
    # A cluster monitor source has no agent and is never archived.
    {
        "uid": "muid:cluster",
        "archived": False,
        "runtime_description": "c",
        "last_data": "x",
    },
]


@pytest.fixture
def api(mocker: MockerFixture) -> None:
    ctx = mocker.Mock()
    ctx.get_api_data.return_value = ("url", "key", "org")
    mocker.patch("spyctl.config.configs.get_current_context", return_value=ctx)
    mocker.patch(
        "spyctl.commands.get.agents.search_full_json",
        side_effect=lambda *a, **k: [dict(r) for r in SEARCH_ROWS],
    )
    mocker.patch("spyctl.api.agents.get").return_value.json.return_value = SOURCE_ROWS


def ids_shown(out: str) -> list[str]:
    return sorted(line.split()[1] for line in out.strip().splitlines()[1:])


def test_default_hides_the_archived_agent_and_says_how_many(
    api: None, capsys: pytest.CaptureFixture[str]
) -> None:
    handle_get_agents(None, "default", None, None, False)
    out, err = capsys.readouterr()
    assert ids_shown(out) == ["agent:new", "agent:solo"]
    assert err.strip().endswith(
        "1 archived agent(s) hidden. Use --archived to list them."
    )


def test_archived_flag_lists_only_archived_agents(
    api: None, capsys: pytest.CaptureFixture[str]
) -> None:
    handle_get_agents(None, "default", None, None, True)
    out, err = capsys.readouterr()
    assert ids_shown(out) == ["agent:old"]
    assert "hidden" not in err
