"""Tests for Discord auto-thread title summarization."""

import pytest

from plugins.platforms.discord.adapter import _summarize_auto_thread_name


def test_summarizes_auto_thread_title_instead_of_using_raw_message():
    raw = (
        "<@123> can you please help me debug the Discord auto-thread title "
        "generation? It currently uses the raw message as the name."
    )

    title = _summarize_auto_thread_name(raw)

    assert title == "Debug Discord auto-thread title generation"
    assert title not in raw
    assert len(title) <= 80


def test_summarizes_korean_thread_implementation_question():
    raw = "<@123> 지금 @로 너 안 부르고 보내도 바로 스레드로 대답하는 거 어떻게 구현한 거야?"

    title = _summarize_auto_thread_name(raw)

    assert title == "스레드 자동 응답 구현 방식"
    assert len(title) <= 80


@pytest.mark.asyncio
async def test_auto_create_thread_uses_summarized_title():
    class FakeThread:
        pass

    class FakeMessage:
        content = (
            "<@123> can you please help me debug the Discord auto-thread title "
            "generation? It currently uses the raw message as the name."
        )

        async def create_thread(self, name, auto_archive_duration):
            self.created_name = name
            self.created_auto_archive_duration = auto_archive_duration
            return FakeThread()

    from gateway.config import PlatformConfig
    from plugins.platforms.discord.adapter import DiscordAdapter

    adapter = DiscordAdapter(config=PlatformConfig(enabled=True, token="test-token"))
    message = FakeMessage()

    thread = await adapter._auto_create_thread(message)

    assert isinstance(thread, FakeThread)
    assert message.created_name == "Debug Discord auto-thread title generation"
    assert message.created_auto_archive_duration == 1440
