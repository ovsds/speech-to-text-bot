import json

import aiohttp.test_utils as aiohttp_test_utils
import pytest

import lib.utils.aiohttp as aiohttp_utils


def create_handler(*ready: bool) -> aiohttp_utils.ReadinessProbeHandler:
    async def is_ready(value: bool) -> bool:
        return value

    subsystems = [
        aiohttp_utils.SubsystemReadinessCallback(
            name=f"subsystem_{index}",
            is_ready=lambda value=value: is_ready(value),
        )
        for index, value in enumerate(ready)
    ]
    return aiohttp_utils.ReadinessProbeHandler(
        readiness_service=aiohttp_utils.ReadinessService(subsystems=subsystems),
    )


@pytest.mark.asyncio
async def test_readiness_probe_ready():
    handler = create_handler(True, True)

    response = await handler.process(aiohttp_test_utils.make_mocked_request("GET", "/api/v1/health/readiness"))

    assert response.status == 200
    assert response.text is not None
    assert json.loads(response.text)["status"] == "healthy"


@pytest.mark.asyncio
async def test_readiness_probe_failing():
    handler = create_handler(True, False)

    response = await handler.process(aiohttp_test_utils.make_mocked_request("GET", "/api/v1/health/readiness"))

    assert response.status == 500
    assert response.text is not None
    assert json.loads(response.text)["status"] == "unhealthy"
