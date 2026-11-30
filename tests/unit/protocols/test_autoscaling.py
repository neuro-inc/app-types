import pytest
from pydantic import ValidationError

from apolo_app_types.protocols.common import AutoscalingHPA


@pytest.mark.parametrize(
    ("min_replicas", "max_replicas"), [(1, 1), (1, 5), (3, 5), (5, 5)]
)
def test_hpa_replica_range_is_accepted(min_replicas: int, max_replicas: int) -> None:
    autoscaling = AutoscalingHPA(min_replicas=min_replicas, max_replicas=max_replicas)
    assert (autoscaling.min_replicas, autoscaling.max_replicas) == (
        min_replicas,
        max_replicas,
    )


def test_hpa_min_replicas_zero_is_refused() -> None:
    with pytest.raises(ValidationError, match="greater than or equal to 1"):
        AutoscalingHPA(min_replicas=0, max_replicas=5)


def test_hpa_min_replicas_above_max_is_refused() -> None:
    with pytest.raises(
        ValidationError,
        match=r"Minimum replicas \(6\) must not be greater than maximum replicas \(5\)",
    ):
        AutoscalingHPA(min_replicas=6, max_replicas=5)


def test_hpa_schema_requires_one_replica() -> None:
    schema = AutoscalingHPA.model_json_schema()
    assert schema["properties"]["min_replicas"]["minimum"] == 1
