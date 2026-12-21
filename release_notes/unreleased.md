**Unreleased**

* Migrated Ivanti ITSM to Splunk SOAR SDK 10. The app now requires SOAR 7.0 or later and uses Python 3.13. Existing SOAP assets, action identifiers, parameters, documented record paths, summaries, widget columns, and scheduled polling checkpoints are preserved.
* Added **make request** for Ivanti ITSM REST endpoints. Set the optional REST API key on the asset to use this action.
* The generated manifest uses the SDK's standard action-result metadata. Test connectivity exposes status, message, and run counts and uses the SDK success message. Update ticket's empty summary placeholder is omitted. Polling uses the SDK's parameter order and declares its unused `container_id` parameter as a string. The generator standardizes example metadata, removes historical record IDs from the examples, and omits the legacy App Wizard and last-tested metadata.
