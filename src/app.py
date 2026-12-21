# Copyright (c) 2017-2026 Splunk Inc.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software distributed under
# the License is distributed on an "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND,
# either express or implied. See the License for the specific language governing permissions
# and limitations under the License.
#
#
from collections.abc import Iterator
from datetime import UTC, datetime, timedelta
from typing import Annotated
from urllib.parse import unquote, urlsplit

import httpx2
from soar_sdk.abstract import SOARClient
from soar_sdk.action_results import ActionOutput, ActionResult, MakeRequestOutput
from soar_sdk.app import App
from soar_sdk.asset import AssetField, BaseAsset
from soar_sdk.exceptions import ActionFailure
from soar_sdk.models.artifact import Artifact
from soar_sdk.models.container import Container
from soar_sdk.params import MakeRequestParams, OnPollParams, Param, Params

from .outputs import (
    CreateTicketOutput,
    CreateTicketSummary,
    GetUserOutput,
    GetUserSummary,
    ListUsersOutput,
    ListUsersSummary,
    RunQueryOutput,
    RunQuerySummary,
    UpdateTicketOutput,
)
from .soap import TIME_FORMAT, IvantiSoap, SearchRule, parse_object, record_groups


class Asset(BaseAsset):
    url: str = AssetField(description="Server URL")
    username: str = AssetField(description="Username")
    password: str = AssetField(description="Password", sensitive=True)
    poll_now_ingestion_span: Annotated[int, AssetField(description="Poll last n days for 'Poll Now'")] = 15
    first_scheduled_ingestion_span: Annotated[int, AssetField(description="Poll last n days for first scheduled polling")] = 10
    rest_api_key: str | None = AssetField(description="REST API key for make request", sensitive=True, required=False)

    def soap(self) -> IvantiSoap:
        return IvantiSoap(self.url, self.username, self.password)


app = App(
    name="Ivanti ITSM",
    appid="9e367f7a-98ca-43e8-8095-396f15f7fe1f",
    app_type="ticketing",
    logo="logo_ivanti.svg",
    logo_dark="logo_ivanti_dark.svg",
    product_vendor="Ivanti",
    product_name="ITSM",
    publisher="Splunk",
    asset_cls=Asset,
    fips_compliant=True,
    python_version="3.13",
)


@app.test_connectivity()
def test_connectivity(asset: Asset) -> None:
    asset.soap()


def result_for(param: Params, output: ActionOutput | None, message: str, summary: ActionOutput | None = None) -> ActionResult:
    result = ActionResult(True, message, param.model_dump(exclude_unset=True))
    if output is not None:
        result.add_data(output.model_dump(by_alias=True, exclude_unset=True, warnings=False))
    if summary is not None:
        result.set_summary(summary.model_dump(by_alias=True))
    return result


def failed_result(param: Params, error: ActionFailure) -> ActionResult:
    return ActionResult(False, error.message, param.model_dump(exclude_unset=True))


class CreateTicketParams(Params):
    summary: str = Param(description="Summary")
    description: str = Param(description="Description")
    service: str = Param(description="Service")
    category: str = Param(description="Category")
    customer: str = Param(description="Customer Record ID", primary=True, cef_types=["ivanti user id"])
    fields: str | None = Param(description="JSON containing field values", required=False)
    attachment: str | None = Param(description="Vault ID of file to attach", primary=True, cef_types=["vault id"], required=False)


@app.action(
    description="Create a new ticket",
    verbose="Use list users or get user to find the customer record ID. "
    "Supply additional ticket fields as a JSON object and an optional attachment as a vault ID.",
    output_class=CreateTicketOutput,
    summary_type=CreateTicketSummary,
)
def create_ticket(param: CreateTicketParams, soar: SOARClient, asset: Asset):
    fields = [
        ("Subject", param.summary),
        ("Symptom", param.description),
        ("Service", param.service),
        ("Category", param.category),
        ("ProfileLink", param.customer),
    ]
    try:
        if param.fields:
            fields.extend(parse_object(param.fields, "fields").items())
        soap = asset.soap()
        response = soap.write_ticket("Create", fields)
        if not (ticket_id := response.get("recId")):
            raise ActionFailure("ITSM did not return the created ticket ID")
    except ActionFailure as exc:
        return failed_result(param, exc)
    result = result_for(
        param, CreateTicketOutput.model_validate(response), f"Created ticket id: {ticket_id}", CreateTicketSummary(created_ticket_id=ticket_id)
    )
    if param.attachment:
        try:
            soap.add_attachment(soar, ticket_id, param.attachment)
        except ActionFailure as exc:
            result.set_status(False, str(exc))
    return result


class UpdateTicketParams(Params):
    id: str = Param(description="Incident Record ID", primary=True, cef_types=["ivanti ticket id"])
    fields: str | None = Param(description="JSON containing field values", required=False)
    attachment: str | None = Param(description="Vault ID of file to attach", primary=True, cef_types=["vault id"], required=False)


@app.action(
    description="Update a ticket",
    verbose="Supply fields as a JSON object, an attachment as a vault ID, or both.",
    output_class=UpdateTicketOutput,
)
def update_ticket(param: UpdateTicketParams, soar: SOARClient, asset: Asset):
    try:
        if not (param.fields or param.attachment):
            raise ActionFailure("This action requires either the fields or attachment parameter")
        fields = parse_object(param.fields, "fields") if param.fields else None
        soap = asset.soap()
        response = soap.write_ticket("Update", list(fields.items()), param.id) if fields is not None else None
    except ActionFailure as exc:
        return failed_result(param, exc)
    output = UpdateTicketOutput.model_validate(response) if response else None
    result = result_for(param, output, "Ticket successfully updated")
    if param.attachment:
        try:
            soap.add_attachment(soar, param.id, param.attachment)
        except ActionFailure as exc:
            result.set_status(False, str(exc))
    return result


class RunQueryParams(Params):
    from_date: str | None = Param(description="Start Date (YYYY-MM-DD hh:mm:ss)", required=False)
    to_date: str | None = Param(description="End Date (YYYY-MM-DD hh:mm:ss)", required=False)
    query_dict: str | None = Param(description="Query Dictionary", required=False)


@app.action(
    description="Search for incidents",
    verbose="Supply date bounds, a JSON object of incident field names and values to match, or both.",
    action_type="investigate",
    read_only=True,
    output_class=RunQueryOutput,
    summary_type=RunQuerySummary,
)
def run_query(param: RunQueryParams, asset: Asset):
    try:
        if not (param.from_date or param.to_date or param.query_dict):
            raise ActionFailure("Must include one of query_dict, from_date, or to_date parameters")
        rules = []
        if param.from_date:
            rules.append(SearchRule("CreatedDateTime", param.from_date, ">"))
        if param.to_date:
            rules.append(SearchRule("CreatedDateTime", param.to_date, "<"))
        if param.query_dict:
            rules.extend(SearchRule(field, value) for field, value in parse_object(param.query_dict, "query_dict").items())
        response = asset.soap().search("Incident", rules)
    except ActionFailure as exc:
        return failed_result(param, exc)
    count = len(record_groups(response))
    return result_for(param, RunQueryOutput.model_validate(response), f"Num tickets: {count}", RunQuerySummary(num_tickets=count))


TICKET_CEF_TYPES = {
    "Email": ["email"],
    "OwnershipAssignmentEmail": ["email"],
    "OwnerTeamEmail": ["email"],
    "ServiceOwnerEmail": ["email"],
    "TeamManagerEmail": ["email"],
    "RecId": ["heat ticket id"],
}


@app.on_poll()
def on_poll(param: OnPollParams, asset: Asset) -> Iterator[Container]:
    """Ingest latest tickets."""
    poll_end = datetime.now(UTC)
    manual = param.is_manual_poll()
    state = asset.ingest_state
    if manual:
        start_time = poll_end - timedelta(days=asset.poll_now_ingestion_span)
    else:
        # Before the SDK migration, the timestamp was stored at the root of the asset state.
        checkpoint = state.get("last_time")
        if not checkpoint:
            legacy = state.backend.load_state() or {}
            if not legacy.get("first_run", True):
                checkpoint = legacy.get("last_time")
        start_time = (
            datetime.strptime(checkpoint, TIME_FORMAT).replace(tzinfo=UTC) - timedelta(seconds=1)
            if checkpoint
            else poll_end - timedelta(days=asset.first_scheduled_ingestion_span)
        )

    response = asset.soap().search("Incident", [SearchRule("CreatedDateTime", start_time.strftime(TIME_FORMAT), ">")])
    failed_tickets = 0
    for group in record_groups(response):
        records = group.get("WebServiceBusinessObject") or []
        record = records[0] if records else {}
        ticket_id = record.get("RecID")
        ticket = record.get("FieldValues") or {}
        if not ticket_id or not ticket.get("Subject") or not ticket.get("Symptom"):
            failed_tickets += 1
            continue

        container = Container(name=ticket["Subject"], description=ticket["Symptom"], source_data_identifier=ticket_id)
        yield container
        # The SDK assigns the container ID before resuming the generator. Persist each
        # artifact now so a failed poll still retains the artifacts from valid tickets.
        artifact = Artifact(
            label="ticket",
            name="Ticket Fields",
            source_data_identifier=ticket_id,
            container_id=container.container_id,
            run_automation=True,
            cef={key: value for key, value in ticket.items() if value is not None},
            cef_types=TICKET_CEF_TYPES,
        )
        save_result = app.actions_manager.save_artifacts([artifact.to_dict()])
        if save_result is not None and not save_result[0]:
            raise ActionFailure(f"Failed to save artifacts: {save_result[1]}")

    if failed_tickets:
        raise ActionFailure(f"Failed to ingest {failed_tickets} Ivanti ticket(s); the polling checkpoint was not advanced")
    if not manual:
        state["last_time"] = poll_end.strftime(TIME_FORMAT)


class GetUserParams(Params):
    user: str = Param(description="User login, email, or full name")


@app.action(
    description="Get information about a user",
    action_type="investigate",
    read_only=True,
    output_class=GetUserOutput,
    summary_type=GetUserSummary,
)
def get_user(param: GetUserParams, asset: Asset):
    rules = [SearchRule(field, param.user, join="OR") for field in ("DisplayName", "LoginID", "PrimaryEmail")]
    try:
        response = asset.soap().search("Employee", rules)
    except ActionFailure as exc:
        return failed_result(param, exc)
    groups = record_groups(response)
    records = groups[0].get("WebServiceBusinessObject") or [] if groups else []
    user_id = records[0].get("RecID", "N/A") if records else "N/A"
    return result_for(param, GetUserOutput.model_validate(response), f"User rec id: {user_id}", GetUserSummary(user_rec_id=user_id))


@app.action(
    description="List all users on system",
    action_type="investigate",
    read_only=True,
    output_class=ListUsersOutput,
    summary_type=ListUsersSummary,
)
def list_users(param: Params, asset: Asset):
    try:
        response = asset.soap().search("Employee")
    except ActionFailure as exc:
        return failed_result(param, exc)
    count = len(record_groups(response))
    return result_for(param, ListUsersOutput.model_validate(response), f"Num users: {count}", ListUsersSummary(num_users=count))


def rest_url(base_url: str, endpoint: str) -> str:
    try:
        base = httpx2.URL(base_url)
        target = urlsplit(endpoint)
        path = unquote(target.path)
        if (
            base.scheme not in {"http", "https"}
            or not base.host
            or base.userinfo
            or base.query
            or base.fragment
            or target.scheme
            or target.netloc
            or target.fragment
            or not target.path.casefold().startswith("/api/")
            or "\\" in path
            or "%" in path
            or any(ord(char) < 32 for char in endpoint)
            or any(part in {".", ".."} for part in path.split("/"))
        ):
            raise ValueError
    except (ValueError, httpx2.InvalidURL):
        raise ActionFailure("Use an Ivanti API path beginning with /api/ on the configured server") from None
    return f"{str(base).rstrip('/')}{endpoint}"


@app.make_request()
def make_request(param: MakeRequestParams, asset: Asset) -> MakeRequestOutput:
    if not asset.rest_api_key:
        raise ActionFailure("Configure the asset's REST API key to use make request")
    method = param.http_method.upper()
    if method not in {"GET", "POST", "PUT", "DELETE", "PATCH", "HEAD", "OPTIONS"}:
        raise ActionFailure("Choose GET, POST, PUT, DELETE, PATCH, HEAD, or OPTIONS")
    url = rest_url(asset.url, param.endpoint)
    try:
        headers = httpx2.Headers(parse_object(param.headers, "headers") if param.headers else {})
        if sensitive := {"authorization", "host", "proxy-authorization"} & set(headers):
            raise ActionFailure(f"Cannot override credential or routing header(s): {', '.join(sorted(sensitive))}")
        headers["Authorization"] = f"rest_api_key={asset.rest_api_key}"
        query = param.query_parameters
        if query and query.lstrip().startswith("{"):
            query = parse_object(query, "query_parameters")
        body = parse_object(param.body, "body") if param.body else None
        with httpx2.Client(
            verify=param.verify_ssl,
            timeout=param.timeout if param.timeout is not None else 30,
            follow_redirects=False,
        ) as client:
            request = client.build_request(method, url, headers=headers, json=body)
            if query:
                request.url = request.url.copy_merge_params(query)
            response = client.send(request)
    except (httpx2.HTTPError, httpx2.InvalidURL, ValueError, TypeError) as exc:
        raise ActionFailure(f"Ivanti REST request failed ({type(exc).__name__})") from None
    return MakeRequestOutput(status_code=response.status_code, response_body=response.text)


if __name__ == "__main__":
    app.cli()
