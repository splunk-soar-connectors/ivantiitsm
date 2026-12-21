# Copyright (c) 2026 Splunk Inc.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
from types import SimpleNamespace
from unittest.mock import Mock

import httpx2
import pytest
from soar_sdk.exceptions import ActionFailure
from soar_sdk.params import MakeRequestParams, OnPollParams

from src import app as connector
from src.soap import SearchRule, clean_response


def test_user_result_preserves_legacy_datapath_and_custom_fields():
    response = {
        "objList": {
            "ArrayOfWebServiceBusinessObject": [
                {
                    "WebServiceBusinessObject": [
                        {"RecID": "employee-id", "FieldValues": {"LoginID": "user", "CustomNumber": 123, "ReadOnly": False}}
                    ]
                }
            ]
        },
        "status": "Success",
    }
    soap = Mock()
    soap.search.return_value = response
    asset = Mock()
    asset.soap.return_value = soap

    result = connector.get_user.__wrapped__(connector.GetUserParams(user="user"), asset)
    assert result.get_summary() == {"user_rec_id": "employee-id"}
    assert result.get_data() == [response]
    soap.search.assert_called_once_with("Employee", [SearchRule(key, "user", join="OR") for key in ("DisplayName", "LoginID", "PrimaryEmail")])


def test_create_preserves_ticket_id_when_attachment_fails():
    asset = Mock()
    soap = asset.soap.return_value
    soap.write_ticket.return_value = {"recId": "incident-id", "status": "Success"}
    soap.add_attachment.side_effect = ActionFailure("Attach failed")
    params = connector.CreateTicketParams(
        summary="test", description="sample", service="IT", category="Hardware", customer="customer-id", attachment="vault-id"
    )

    result = connector.create_ticket.__wrapped__(params, Mock(), asset)
    assert not result.get_status()
    assert result.get_data() == [{"recId": "incident-id", "status": "Success"}]
    assert result.get_summary() == {"created_ticket_id": "incident-id"}


def test_scheduled_poll_uses_legacy_checkpoint_and_manual_poll_keeps_it():
    class State(dict):
        backend = SimpleNamespace(load_state=lambda: {"first_run": False, "last_time": "2026-01-01 01:02:03"})

    state = State()
    soap = Mock()
    soap.search.return_value = {"status": "Success"}
    asset = SimpleNamespace(ingest_state=state, soap=lambda: soap, first_scheduled_ingestion_span=10, poll_now_ingestion_span=15)

    assert list(connector.on_poll.__wrapped__(OnPollParams(), asset)) == []
    soap.search.assert_called_once_with("Incident", [SearchRule("CreatedDateTime", "2026-01-01 01:02:02", ">")])
    checkpoint = state["last_time"]
    assert list(connector.on_poll.__wrapped__(OnPollParams(container_count=1), asset)) == []
    assert state["last_time"] == checkpoint


def test_soap_response_removes_internal_passwords_recursively():
    value = "sensitive placeholder"
    assert clean_response({"Users": [{"InternalAuthPasswd": value, "TEMPInternalAuthPassword": value, "RecID": "id"}]}) == {
        "Users": [{"RecID": "id"}]
    }


@pytest.mark.parametrize(
    "endpoint", ["https://other.test/api/rest/object", "//other.test/api/rest/object", "/api/%2e%2e/login", "/api/%252e%252e/login"]
)
def test_make_request_rejects_paths_outside_api(endpoint):
    with pytest.raises(ActionFailure, match="Ivanti API path"):
        connector.rest_url("https://ivanti.test", endpoint)


def test_make_request_uses_configured_key_preserves_query_and_does_not_follow_redirect(monkeypatch):
    def respond(request):
        assert request.url.host == "ivanti.test"
        assert dict(request.url.params) == {"$top": "1", "$skip": "2"}
        assert request.headers["Authorization"] == "rest_api_key=test-key"
        return httpx2.Response(302, headers={"Location": "https://other.test/"}, text="redirect")

    client = httpx2.Client(transport=httpx2.MockTransport(respond))
    monkeypatch.setattr(connector.httpx2, "Client", lambda **kwargs: client)
    asset = connector.Asset(
        url="https://ivanti.test",
        username="user",
        password="test-password",  # pragma: allowlist secret
        rest_api_key="test-key",  # pragma: allowlist secret
    )
    param = MakeRequestParams(http_method="GET", endpoint="/api/odata/businessobject/incidents?$top=1", query_parameters='{"$skip": 2}')

    result = connector.make_request.__wrapped__(param, asset)
    assert result.status_code == 302
    assert result.response_body == "redirect"
