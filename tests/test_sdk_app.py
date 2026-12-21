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
from email.message import Message
from io import BytesIO
from types import SimpleNamespace
from unittest.mock import Mock
from urllib.request import Request

import httpx2
import pytest
from soar_sdk.asset_state import AssetState
from soar_sdk.exceptions import ActionFailure
from soar_sdk.params import MakeRequestParams, OnPollParams
from suds.sudsobject import Factory

from src import app as connector
from src.soap import HttpAuthenticated, LimitedHttpTransport, SearchRule, clean_response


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


def test_soap_transport_accepts_timeout_from_suds_post(monkeypatch):
    read_response = Mock(return_value=BytesIO(b"<ok/>"))
    monkeypatch.setattr(HttpAuthenticated, "u2open", read_response)
    request = Request("https://ivanti.test/ServiceAPI/FRSHEATIntegration.asmx", data=b"<request/>")
    response = LimitedHttpTransport().u2open(request, timeout=12)
    assert response.read() == b"<ok/>"
    read_response.assert_called_once_with(request, timeout=12)


def test_soap_transport_reports_html_instead_of_parsing_it(monkeypatch):
    response = BytesIO(b"<!doctype html><html><title>Maintenance Page</title></html>")
    response.headers = Message()
    response.headers["Content-Type"] = "text/html; charset=utf-8"
    monkeypatch.setattr(HttpAuthenticated, "u2open", lambda *args, **kwargs: response)

    with pytest.raises(ActionFailure, match="HTML page instead of the SOAP service description"):
        LimitedHttpTransport().u2open(Request("https://ivanti.test/ServiceAPI/FRSHEATIntegration.asmx?wsdl"))
    assert response.closed


def test_registered_query_failure_keeps_resolved_parameters(monkeypatch):
    record_result = Mock()
    monkeypatch.setattr(connector.app.actions_manager, "add_result", record_result)
    params = connector.RunQueryParams(query_dict="[]", from_date="2026-01-01 00:00:00")

    assert not connector.run_query(params, asset=Mock())
    result = record_result.call_args.args[0]
    assert result.get_param()["query_dict"] == "[]"
    assert result.get_param()["from_date"] == "2026-01-01 00:00:00"
    assert "must be a JSON object" in result.get_message()


def test_registered_get_user_keeps_explicit_null_id(monkeypatch):
    record_result = Mock()
    monkeypatch.setattr(connector.app.actions_manager, "add_result", record_result)
    asset = Mock()
    response = {
        "status": "Success",
        "objList": {"ArrayOfWebServiceBusinessObject": [{"WebServiceBusinessObject": [{"RecID": None, "FieldValues": {"LoginID": "user"}}]}]},
    }
    asset.soap.return_value.search.return_value = response

    assert connector.get_user(connector.GetUserParams(user="user"), asset=asset)
    result = record_result.call_args.args[0]
    assert result.get_data() == [response]
    assert result.get_summary() == {"user_rec_id": None}


def test_business_object_fields_keep_literal_nan_but_remove_numeric_nan():
    fields = Factory.object("WebServiceFieldValues")
    fields.WebServiceFieldValue = []
    for name, value in (("Subject", "NaN"), ("Cost", float("nan"))):
        field = Factory.object("WebServiceFieldValue")
        field.Name = name
        field.Value = value
        fields.WebServiceFieldValue.append(field)
    assert clean_response(fields) == {"Subject": "NaN", "Cost": None}


@pytest.mark.parametrize("malformed,save_ok", [(True, True), (False, False), (False, True)])
def test_poll_only_advances_checkpoint_after_saving_all_artifacts(monkeypatch, malformed, save_ok):
    asset = Mock()
    backend = Mock()
    backend.load_state.return_value = {"ingest": {"last_time": "2026-01-01 01:02:03"}}
    asset.ingest_state = AssetState(backend, "ingest", "1", encrypted=False)
    groups = [{"WebServiceBusinessObject": [{"RecID": "ticket-id", "FieldValues": {"Subject": "Valid", "Symptom": "Details"}}]}]
    if malformed:
        groups.append({"WebServiceBusinessObject": []})
    asset.soap.return_value.search.return_value = {"objList": {"ArrayOfWebServiceBusinessObject": groups}}
    monkeypatch.setattr(connector.app, "_asset", asset, raising=False)
    manager = connector.app.actions_manager
    monkeypatch.setattr(manager, "add_result", Mock())
    monkeypatch.setattr(manager, "save_container", Mock(return_value=(True, "Saved", 42)))
    save_artifacts = Mock(return_value=(save_ok, "Saved" if save_ok else "No artifact saved", [43] if save_ok else []))
    monkeypatch.setattr(manager, "save_artifacts", save_artifacts)

    success = not malformed and save_ok
    assert connector.on_poll(OnPollParams()) == success
    artifact = save_artifacts.call_args.args[0][0]
    assert artifact["container_id"] == 42
    assert artifact["source_data_identifier"] == "ticket-id"
    assert artifact["run_automation"]
    if success:
        backend.save_state.assert_called_once()
    else:
        backend.save_state.assert_not_called()


def test_make_request_rejects_unadvertised_method_before_creating_client(monkeypatch):
    asset = Mock()
    create_client = Mock()
    monkeypatch.setattr(connector.httpx2, "Client", create_client)
    param = MakeRequestParams(http_method="TRACE", endpoint="/api/rest/attachment")

    with pytest.raises(ActionFailure, match="Choose GET"):
        connector.make_request.__wrapped__(param, asset)
    create_client.assert_not_called()
