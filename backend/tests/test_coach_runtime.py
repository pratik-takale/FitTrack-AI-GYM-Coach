import asyncio

from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock

import pytest

from app.core.config import settings

from app.services.coach_runtime import coach_runtime


def make_app():

    return SimpleNamespace(
        state=SimpleNamespace()
    )


def test_runtime_disabled(monkeypatch):

    monkeypatch.setattr(
        settings,
        "APP_ENV",
        "development",
    )

    monkeypatch.setattr(
        settings,
        "COACH_ENABLED",
        False,
    )

    factory = Mock()

    monkeypatch.setattr(
        "app.services.coach_runtime.create_groq_client",
        factory,
    )

    async def run():

        app = make_app()

        async with coach_runtime(app):

            assert app.state.coach_pipeline is None

        factory.assert_not_called()

    asyncio.run(run())


def test_testing_environment_skips_runtime(monkeypatch):

    monkeypatch.setattr(
        settings,
        "APP_ENV",
        "testing",
    )

    monkeypatch.setattr(
        settings,
        "COACH_ENABLED",
        True,
    )

    factory = Mock()

    monkeypatch.setattr(
        "app.services.coach_runtime.create_groq_client",
        factory,
    )

    async def run():

        app = make_app()

        async with coach_runtime(app):

            assert app.state.coach_pipeline is None

        factory.assert_not_called()

    asyncio.run(run())


def test_runtime_start_and_shutdown(monkeypatch):

    monkeypatch.setattr(
        settings,
        "APP_ENV",
        "development",
    )

    monkeypatch.setattr(
        settings,
        "COACH_ENABLED",
        True,
    )

    client = SimpleNamespace(
        close=AsyncMock()
    )

    monkeypatch.setattr(
        "app.services.coach_runtime.create_groq_client",
        lambda: client,
    )

    async def run():

        app = make_app()

        async with coach_runtime(app):

            pipeline = app.state.coach_pipeline

            assert pipeline is not None

            assert pipeline.is_running is True

        assert app.state.coach_pipeline is None

        assert pipeline.is_running is False

        client.close.assert_awaited_once()

    asyncio.run(run())


def test_runtime_without_groq(monkeypatch):

    monkeypatch.setattr(
        settings,
        "APP_ENV",
        "development",
    )

    monkeypatch.setattr(
        settings,
        "COACH_ENABLED",
        True,
    )

    monkeypatch.setattr(
        "app.services.coach_runtime.create_groq_client",
        lambda: None,
    )

    async def run():

        app = make_app()

        async with coach_runtime(app):

            pipeline = app.state.coach_pipeline

            assert pipeline.is_running is True

            assert (
                pipeline.coach_service.llm_service
                is None
            )

        assert pipeline.is_running is False

    asyncio.run(run())


def test_runtime_cleanup_after_error(monkeypatch):

    monkeypatch.setattr(
        settings,
        "APP_ENV",
        "development",
    )

    monkeypatch.setattr(
        settings,
        "COACH_ENABLED",
        True,
    )

    client = SimpleNamespace(
        close=AsyncMock()
    )

    monkeypatch.setattr(
        "app.services.coach_runtime.create_groq_client",
        lambda: client,
    )

    async def run():

        app = make_app()

        with pytest.raises(RuntimeError):

            async with coach_runtime(app):

                pipeline = app.state.coach_pipeline

                raise RuntimeError(
                    "Simulated application failure"
                )

        assert pipeline.is_running is False

        assert app.state.coach_pipeline is None

        client.close.assert_awaited_once()

    asyncio.run(run())