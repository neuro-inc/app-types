import pytest

from apolo_app_types.outputs.custom_deployment import get_custom_deployment_outputs


@pytest.mark.asyncio
async def test_custom_deployment_outputs_generation_with_ingress(
    setup_clients, mock_kubernetes_client, monkeypatch, app_instance_id: str
):
    async def mock_get_service_host_port(*args, **kwargs):
        return ("custom-deployment.default.svc.cluster.local", 80)

    monkeypatch.setattr(
        "apolo_app_types.outputs.common.get_service_host_port",
        mock_get_service_host_port,
    )

    async def mock_get_ingress_host_port(*args, **kwargs):
        return ("custom-deployment.example.com", 443)

    monkeypatch.setattr(
        "apolo_app_types.outputs.common.get_ingress_host_port",
        mock_get_ingress_host_port,
    )

    helm_values = {
        "image": {
            "repository": "myrepo/custom-deployment",
            "tag": "v1.0.0",
        },
    }
    res = await get_custom_deployment_outputs(
        helm_values=helm_values, app_instance_id=app_instance_id
    )
    assert res["app_url"]["external_url"]["host"] == "custom-deployment.example.com"
    assert res["app_url"]["external_url"]["port"] == 443

    assert (
        res["app_url"]["internal_url"]["host"]
        == "custom-deployment.default.svc.cluster.local"
    )
    assert res["app_url"]["internal_url"]["port"] == 80


@pytest.mark.asyncio
async def test_custom_deployment_outputs_without_service(
    setup_clients, mock_kubernetes_client, monkeypatch, app_instance_id: str
):
    async def mock_get_services(*args, **kwargs):
        return []

    async def fail_get_service_host_port(*args, **kwargs):
        msg = "the service lookup must not run"
        raise AssertionError(msg)

    monkeypatch.setattr(
        "apolo_app_types.outputs.custom_deployment.get_services", mock_get_services
    )
    monkeypatch.setattr(
        "apolo_app_types.outputs.common.get_service_host_port",
        fail_get_service_host_port,
    )

    res = await get_custom_deployment_outputs(
        helm_values={"service": {"enabled": False}}, app_instance_id=app_instance_id
    )

    assert res["app_url"] is None
