import dataclasses
import json

import aiohttp.test_utils as aiohttp_test_utils
import pytest

import lib.utils.aiohttp as aiohttp_utils


@dataclasses.dataclass(frozen=True)
class FakeSubsystem:
    ready: bool

    async def is_ready(self) -> bool:
        return self.ready


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("ready", "expected_status", "expected_body_status"),
    [
        ((True, True), 200, "healthy"),
        ((True, False), 500, "unhealthy"),
    ],
)
async def test_readiness_probe(ready: tuple[bool, ...], expected_status: int, expected_body_status: str):
    handler = aiohttp_utils.ReadinessProbeHandler(
        readiness_service=aiohttp_utils.ReadinessService(
            subsystems=[
                aiohttp_utils.SubsystemReadinessCallback(
                    name=f"subsystem_{index}", is_ready=FakeSubsystem(value).is_ready
                )
                for index, value in enumerate(ready)
            ],
        ),
    )

    response = await handler.process(aiohttp_test_utils.make_mocked_request("GET", "/api/v1/health/readiness"))

    assert response.status == expected_status
    assert response.text is not None
    assert json.loads(response.text)["status"] == expected_body_status
