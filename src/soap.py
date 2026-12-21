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
import base64
import json
from datetime import datetime
from typing import Any, NamedTuple
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import getproxies

from soar_sdk.abstract import SOARClient
from soar_sdk.exceptions import ActionFailure
from suds.client import Client
from suds.plugin import DocumentPlugin, MessagePlugin
from suds.sudsobject import asdict
from suds.transport import TransportError
from suds.transport.http import HttpAuthenticated

from .xml_validation import LimitedXmlResponse, reject_unsafe_xml_declarations


TIME_FORMAT = "%Y-%m-%d %H:%M:%S"
SOAP_USER_AGENT = "Splunk-SOAR-Ivanti-ITSM/SDK"
MAX_XML_RESPONSE_BYTES = 16 * 1024 * 1024
SENSITIVE_RESPONSE_FIELDS = frozenset({"internalauthpasswd", "tempinternalauthpassword"})


class LimitedHttpTransport(HttpAuthenticated):
    def u2open(self, request, timeout=None):
        try:
            response = super().u2open(request, timeout=timeout)
            if request.get_method() == "GET" and response.headers.get_content_type() == "text/html":
                response.close()
                raise ActionFailure("Ivanti ITSM returned an HTML page instead of the SOAP service description")
            return LimitedXmlResponse(response, MAX_XML_RESPONSE_BYTES)
        except HTTPError as error:
            error.fp = LimitedXmlResponse(error.fp, MAX_XML_RESPONSE_BYTES)
            raise


class RejectUnsafeXmlPlugin(DocumentPlugin, MessagePlugin):
    @staticmethod
    def _validate(payload):
        content = payload.encode("utf-8") if isinstance(payload, str) else bytes(payload)
        if len(content) > MAX_XML_RESPONSE_BYTES:
            raise ValueError("Ivanti ITSM XML response exceeds the 16 MiB safety limit")
        reject_unsafe_xml_declarations(payload)

    def loaded(self, context):
        self._validate(context.document)

    def received(self, context):
        self._validate(context.reply)


class SearchRule(NamedTuple):
    field: str
    value: Any
    condition: str = "="
    join: str = "AND"


def clean_response(value: Any, *, business_field: bool = False) -> Any:
    if hasattr(value, "__keylist__"):
        value = asdict(value)
        if fields := value.get("WebServiceFieldValue"):
            return {
                field.Name: clean_response(field.Value, business_field=True)
                for field in fields
                if field.Name.casefold() not in SENSITIVE_RESPONSE_FIELDS
            }
    if isinstance(value, dict):
        return {
            key: clean_response(child, business_field=business_field)
            for key, child in value.items()
            if key.casefold() not in SENSITIVE_RESPONSE_FIELDS
        }
    if isinstance(value, list):
        return [clean_response(child, business_field=business_field) for child in value]
    if isinstance(value, datetime):
        return value.strftime(TIME_FORMAT)
    if (isinstance(value, float) or (isinstance(value, str) and not business_field)) and str(value).strip().casefold() in {
        "nan",
        "+nan",
        "-nan",
    }:
        return None
    return value


def parse_object(raw: str, parameter: str) -> dict:
    try:
        value = json.loads(raw)
    except ValueError as exc:
        raise ActionFailure(f"Could not parse JSON from {parameter} parameter: {exc}") from None
    if not isinstance(value, dict):
        raise ActionFailure(f"The {parameter} parameter must be a JSON object")
    return value


def record_groups(response: dict) -> list:
    return (response.get("objList") or {}).get("ArrayOfWebServiceBusinessObject") or []


class IvantiSoap:
    def __init__(self, url: str, username: str, password: str):
        self.tenant = urlsplit(url).netloc
        try:
            self.client = Client(
                url=f"{url.rstrip('/')}/ServiceAPI/FRSHEATIntegration.asmx?wsdl",
                plugins=[RejectUnsafeXmlPlugin()],
                transport=LimitedHttpTransport(),
                proxy=getproxies(),
                headers={"User-Agent": SOAP_USER_AGENT},
            )
        except ActionFailure:
            raise
        except TransportError as exc:
            raise ActionFailure(f"Could not download the ITSM SOAP service description (HTTP {exc.httpcode})") from None
        except Exception as exc:
            raise ActionFailure(f"Could not connect to the ITSM API endpoint ({type(exc).__name__})") from None
        response = self.call("Connect", username, password, self.tenant, "Admin")
        if not (session_key := response.get("sessionKey")):
            raise ActionFailure("Ivanti ITSM did not return a SOAP session key")
        self.session_key = session_key

    def call(self, method: str, *args: Any) -> dict:
        try:
            response = clean_response(getattr(self.client.service, method)(*args))
        except Exception:
            # SOAP faults can contain echoes of session keys or submitted credentials.
            raise ActionFailure(f"SOAP call to ITSM failed ({method})") from None
        if not isinstance(response, dict):
            raise ActionFailure(f"ITSM returned an invalid SOAP response ({method})")
        return response

    def search(self, object_name: str, rules: list[SearchRule] | None = None) -> dict:
        factory = self.client.factory
        query = factory.create("ObjectQueryDefinition")
        query.From = factory.create("FromClass")
        query.From._Object = object_name
        query.Select = factory.create("SelectClass")
        query.Select._All = True

        if rules is not None:
            query.Where = factory.create("ArrayOfRuleClass")
            query.Where.Rule = []
            for field, value, condition, join in rules:
                rule = factory.create("RuleClass")
                rule._Field = field
                rule._Value = value
                rule._Condition = condition
                rule._Join = join
                query.Where.Rule.append(rule)

        response = self.call("Search", self.session_key, self.tenant, query)
        self.check_status(response, "Could not search ITSM")
        return response

    @staticmethod
    def check_status(response: dict, message: str) -> None:
        if str(response.get("status", "")).casefold() == "error":
            raise ActionFailure(f"{message}: {response.get('exceptionReason') or 'Unknown error'}")

    def write_ticket(self, operation: str, fields: list[tuple[str, Any]], ticket_id: str | None = None) -> dict:
        factory = self.client.factory
        command = factory.create("ObjectCommandData")
        command.ObjectType = "Incident#"
        if ticket_id is not None:
            command.ObjectId = ticket_id
        command.Fields = factory.create("ArrayOfObjectCommandDataFieldValue")
        command.Fields.ObjectCommandDataFieldValue = []
        for name, value in fields:
            field = factory.create("ObjectCommandDataFieldValue")
            field.Name = name
            field.Value = value
            command.Fields.ObjectCommandDataFieldValue.append(field)
        response = self.call(f"{operation}Object", self.session_key, self.tenant, command)
        self.check_status(response, f"Could not {operation.lower()} the ticket")
        return response

    def add_attachment(self, soar: SOARClient, ticket_id: str, vault_id: str) -> None:
        try:
            attachment = next(iter(soar.vault.get_attachment(vault_id=vault_id)))
        except Exception:
            raise ActionFailure("Attach failed: Could not find file in vault") from None
        try:
            with attachment.open("rb") as stream:
                content = base64.b64encode(stream.read()).decode("ascii")
        except OSError:
            raise ActionFailure("Attach failed: Could not read vault file") from None

        command = self.client.factory.create("ObjectAttachmentCommandData")
        command.ObjectType = "Incident#"
        command.ObjectId = ticket_id
        command.fileName = attachment.name
        command.fileData = content
        response = self.call("AddAttachment", self.session_key, self.tenant, command)
        self.check_status(response, "Attach failed")
