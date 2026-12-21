The existing ticket, user, and ingestion actions use Ivanti's SOAP API and the asset's username and password.

**make request** uses the REST API key on the asset and sends requests to an Ivanti API path on the configured server. Enter a path beginning with `/api/`, for example `/api/odata/businessobject/incidents?$top=1`. Supply optional headers and request bodies as JSON objects. Query parameters can be a JSON object or a query string. The action returns the HTTP status code and response body, including for HTTP error responses. Test connectivity checks the SOAP credentials.

Ivanti documents REST APIs for service requests, business-object relationships, quick actions, templates, and metadata. Use the methods and paths documented for your Ivanti version. [Ivanti ITSM REST APIs](https://help.ivanti.com/ht/help/en_US/ISM/2024/Admin-User/Content/Configure/API/Supported_APIs.htm)
