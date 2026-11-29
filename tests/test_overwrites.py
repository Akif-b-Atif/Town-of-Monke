"""The Discord overwrites built from a planned level must forbid threads, so that read-only really is
read-only and every word players write lands in a channel the archive records."""
from monke.adapter import planner
from monke.adapter.renderer import DiscordPresenter

THREAD_NAMES = ("create_public_threads", "create_private_threads", "send_messages_in_threads")


def test_one_constant_names_all_three_thread_permissions():
    assert set(planner.THREAD_PERMISSIONS_OFF) == set(THREAD_NAMES)
    assert not any(planner.THREAD_PERMISSIONS_OFF.values())


def test_no_level_allows_threads():
    for level in (planner.VIEW, planner.SEND):
        allow, deny = DiscordPresenter._perm(level).pair()
        for name in THREAD_NAMES:
            assert getattr(deny, name) and not getattr(allow, name), f"level {level} does not deny {name}"


def test_view_level_is_really_read_only():
    allow, deny = DiscordPresenter._perm(planner.VIEW).pair()
    assert allow.view_channel and allow.read_message_history
    assert deny.send_messages and deny.add_reactions and not allow.send_messages


def test_send_level_can_read_and_write():
    allow, deny = DiscordPresenter._perm(planner.SEND).pair()
    assert allow.view_channel and allow.read_message_history and allow.send_messages
    assert not deny.send_messages
