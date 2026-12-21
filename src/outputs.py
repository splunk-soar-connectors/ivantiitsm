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
from typing import Any

from pydantic import ConfigDict, SkipValidation, model_validator
from soar_sdk.action_results import ActionOutput, OutputField


class SoapOutput(ActionOutput):
    model_config = ConfigDict(extra="allow")

    @model_validator(mode="before")
    @classmethod
    def _apply_optional_defaults(cls, values: Any) -> Any:
        # SOAP omits fields that are unavailable on this tenant or record.
        return values


# Custom Ivanti business-object fields retain the scalar types returned by SOAP.
SoapString = SkipValidation[str | None]
SoapBoolean = SkipValidation[bool | None]
SoapNumber = SkipValidation[float | None]


class IncidentFields(SoapOutput):
    ActualCategory: SoapString = OutputField(example_values=["Performance"])
    ActualCategory_Valid: SoapString = None
    ActualService: SoapString = OutputField(example_values=["QA"])
    ActualService_Valid: SoapString = OutputField(cef_types=["md5"])
    AddChatconversationtoActivityHistory: SoapString = None
    AlternateContactEmail: SoapString = None
    AlternateContactLink: SoapString = None
    AlternateContactLink_Category: SoapString = None
    AlternateContactLink_RecID: SoapString = None
    AlternateContactPhone: SoapString = None
    ApprovalStatus: SoapString = None
    Approver: SoapString = OutputField(cef_types=["email"], example_values=["test@phantom.us"])
    Approver_Valid: SoapString = OutputField(cef_types=["md5"])
    Category_Valid: SoapString = OutputField(cef_types=["md5"])
    CauseCode: SoapString = None
    CauseCode_Valid: SoapString = None
    ClosedBy: SoapString = None
    ClosedDateTime: SoapString = None
    ClosedDuration: SoapString = None
    ClosingEscLink: SoapString = None
    ClosingEscLink_Category: SoapString = None
    ClosingEscLink_RecID: SoapString = None
    Cost: SoapNumber = OutputField(example_values=[0])
    CostPerMinute: SoapNumber = OutputField(example_values=[0.4])
    CostPerMinute_Currency: SoapString = OutputField(example_values=["USD"])
    CostPerMinute_CurrencyValid: SoapString = None
    Cost_Currency: SoapString = OutputField(example_values=["USD"])
    Cost_CurrencyValid: SoapString = None
    CreatedBy: SoapString = OutputField(example_values=["phantom.admin"])
    CreatedByType: SoapString = OutputField(example_values=["Web Client"])
    CreatedDateTime: SoapString = OutputField(example_values=["2017-08-24 13:12:51", "2017-09-13 17:15:39"])
    CustomerDepartment: SoapString = OutputField(example_values=["Sales", "IT"])
    CustomerLocation: SoapString = OutputField(example_values=["Eastern Europe", "Central"])
    CustomerLocation_Valid: SoapString = OutputField(cef_types=["md5"])
    Email: SoapString = OutputField(cef_types=["email"], example_values=["test@phantom.us"])
    EntityLink: SoapString = OutputField(cef_types=["md5"])
    EntityLink_Category: SoapString = OutputField(example_values=["OrganizationalUnit"])
    EntityLink_RecID: SoapString = OutputField(cef_types=["md5"])
    EventCIRecId: SoapString = None
    FirstCallResolution: SoapBoolean = None
    HRCaseLink: SoapString = None
    HRCaseLink_Category: SoapString = None
    HRCaseLink_RecID: SoapString = None
    HoursOfOperation: SoapString = OutputField(example_values=["Weekly HOP"])
    HoursOfOperation_Valid: SoapString = OutputField(cef_types=["md5"])
    Impact_Valid: SoapString = OutputField(cef_types=["md5"])
    IncidentDetailSummary: SoapString = None
    IncidentDetailWorkflowTag: SoapString = None
    IncidentNetworkUserName: SoapString = OutputField(cef_types=["user name"], example_values=["KCho", "Jkollman"])
    IsApprovalNeeded: SoapString = None
    IsDSMTaskExisted: SoapBoolean = None
    IsInFinalState: SoapString = None
    IsMasterIncident: SoapString = None
    IsNewRecord: SoapString = None
    IsNotification: SoapBoolean = None
    IsReclassifiedForResolution: SoapBoolean = None
    IsRelatedIncidentResolutionUpdate: SoapString = None
    IsRelatedIncidentUpdate: SoapString = None
    IsReportedByAlternateContact: SoapBoolean = None
    IsResolvedByMaster: SoapString = None
    IsUnRead: SoapString = None
    IsVIP: SoapBoolean = None
    IsWorkAround: SoapBoolean = None
    KnowledgeLink: SoapString = None
    KnowledgeLink_Category: SoapString = None
    KnowledgeLink_RecID: SoapString = None
    LastModBy: SoapString = OutputField(example_values=["phantom.admin"])
    LastModDateTime: SoapString = OutputField(example_values=["2017-08-24 13:12:51", "2017-09-13 17:15:40"])
    LoginId: SoapString = OutputField(example_values=["KSplunk", "UAdmin"])
    MasterIncidentLink: SoapString = None
    MasterIncidentLink_Category: SoapString = None
    MasterIncidentLink_RecID: SoapString = None
    NewNotes: SoapString = None
    OrgUnitLink: SoapString = OutputField(cef_types=["md5"])
    OrgUnitLink_Category: SoapString = OutputField(example_values=["OrganizationalUnit"])
    OrgUnitLink_RecID: SoapString = OutputField(cef_types=["md5"])
    OrganizationUnitID: SoapString = OutputField(example_values=["Sales and Marketing", "GMI"])
    Owner: SoapString = OutputField(example_values=["phantom.admin"])
    OwnerEmail: SoapString = OutputField(cef_types=["email"], example_values=["test@phantom.us"])
    OwnerTeam: SoapString = OutputField(example_values=["Service Desk"])
    OwnerTeamEmail: SoapString = OutputField(cef_types=["email"], example_values=["test@phantom.us"])
    OwnerTeam_Valid: SoapString = OutputField(cef_types=["md5"])
    OwnerType: SoapString = OutputField(example_values=["Employee"])
    Owner_Valid: SoapString = OutputField(cef_types=["md5"])
    OwnershipAssignmentEmail: SoapString = OutputField(cef_types=["email"], example_values=["test@phantom.us"])
    OwningOrgUnitId: SoapString = OutputField(example_values=["Default"])
    OwningOrgUnitId_Valid: SoapString = OutputField(cef_types=["md5"])
    Phone: SoapString = OutputField(example_values=["+33(0) 155 681 060"])
    PreviousState: SoapString = None
    Priority: SoapString = OutputField(example_values=["3", "5"])
    Priority_Valid: SoapString = OutputField(cef_types=["md5"])
    ProblemLink: SoapString = None
    ProblemLink_Category: SoapString = None
    ProblemLink_RecID: SoapString = None
    ProfileFullName: SoapString = OutputField(example_values=["Test User", "Splunk User"])
    ProfileLink: SoapString = OutputField(cef_types=["md5"])
    ProfileLink_Category: SoapString = OutputField(example_values=["Employee"])
    ProfileLink_RecID: SoapString = OutputField(cef_types=["md5"])
    ProgressBarPosition: SoapString = OutputField(example_values=["3"])
    ReadOnly: SoapBoolean = None
    ReportedBy: SoapString = None
    ReportingOrgUnitID: SoapString = OutputField(example_values=["Sales and Marketing", "GMI"])
    ReportingOrgUnitID_Valid: SoapString = OutputField(cef_types=["md5"])
    Resolution: SoapString = None
    ResolutionEscLink: SoapString = None
    ResolutionEscLink_Category: SoapString = None
    ResolutionEscLink_RecID: SoapString = None
    ResolvedBy: SoapString = None
    ResolvedByIncidentNumber: SoapString = None
    ResolvedByType: SoapString = None
    ResolvedDateTime: SoapString = None
    RespondedBy: SoapString = None
    RespondedDateTime: SoapString = None
    ResponseEscLink: SoapString = None
    ResponseEscLink_Category: SoapString = None
    ResponseEscLink_RecID: SoapString = None
    SLA: SoapString = None
    SLADisplayText: SoapString = None
    SLALink: SoapString = None
    SLALink_Category: SoapString = None
    SLALink_RecID: SoapString = None
    SendSurveyNotification: SoapBoolean = None
    ServiceOwnerEmail: SoapString = OutputField(cef_types=["email"], example_values=["test@phantom.us"])
    ServiceReqLink: SoapString = None
    ServiceReqLink_Category: SoapString = None
    ServiceReqLink_RecID: SoapString = None
    Service_Valid: SoapString = OutputField(cef_types=["md5"])
    SocialTextHeader: SoapString = OutputField(
        example_values=["Incident 11093: The system is down", "Incident 11114: Automated playbook ticket"]
    )
    Source: SoapString = OutputField(example_values=["Phone"])
    Source_Valid: SoapString = OutputField(cef_types=["md5"])
    Status_Valid: SoapString = OutputField(cef_types=["md5"])
    Subcategory: SoapString = None
    Subcategory_Valid: SoapString = None
    TeamManagerEmail: SoapString = OutputField(cef_types=["email"], example_values=["test@phantom.us"])
    TotalTimeSpent: SoapString = None
    TypeOfIncident: SoapString = OutputField(example_values=["Failure"])
    Urgency_Valid: SoapString = OutputField(cef_types=["md5"])
    ViewType: SoapString = None
    WaitingEscLink: SoapString = None
    WaitingEscLink_Category: SoapString = None
    WaitingEscLink_RecID: SoapString = None
    helpdesk_Priority: SoapString = None
    helpdesk_Priority_Valid: SoapString = None
    ivnt_RequestforInformationorData: SoapBoolean = None
    ivnt_TeamsUserDetailsLink: SoapString = None
    ivnt_TeamsUserDetailsLink_Category: SoapString = None
    ivnt_TeamsUserDetailsLink_RecID: SoapString = None
    ivnt_UpdateRFI: SoapString = None


class CreateTicketFields(IncidentFields):
    IncidentNumber: SoapNumber = OutputField(column_name="Incident Number", example_values=[11093, 11114])
    RecId: SoapString = OutputField(
        column_name="Incident ID",
        cef_types=["ivanti ticket id"],
        example_values=["TESTB4544F6B4D6580F3DE802CCDTEST", "TEST496809F64204942D64E734F2TEST"],
    )
    Category: SoapString = OutputField(example_values=["Performance"])
    Impact: SoapString = OutputField(example_values=["Low"])
    Service: SoapString = OutputField(example_values=["QA"])
    Status: SoapString = OutputField(example_values=["Active"])
    Subject: SoapString = OutputField(example_values=["The system is down", "Automated playbook ticket"])
    Symptom: SoapString = OutputField(example_values=["BSOD", "Created during an automated test"])
    Urgency: SoapString = OutputField(example_values=["Low"])


class UpdateTicketFields(IncidentFields):
    ActualCategory: SoapString = OutputField(example_values=["Connectivity", "Performance"])
    ActualService: SoapString = OutputField(example_values=["Employee Development", "QA"])
    ActualService_Valid: SoapString = OutputField(cef_types=["md5"])
    Approver: SoapString = None
    Approver_Valid: SoapString = None
    Category: SoapString = OutputField(example_values=["Connectivity", "Performance"])
    Category_Valid: SoapString = OutputField(cef_types=["md5"])
    ClosingEscLink: SoapString = OutputField(cef_types=["md5"])
    ClosingEscLink_Category: SoapString = OutputField(example_values=["Frs_data_escalation_watch"])
    ClosingEscLink_RecID: SoapString = OutputField(cef_types=["md5"])
    CreatedDateTime: SoapString = OutputField(example_values=["2017-08-24 13:10:16", "2017-09-13 17:15:39"])
    CustomerDepartment: SoapString = OutputField(example_values=["Administration", "IT"])
    CustomerLocation: SoapString = OutputField(example_values=["West Coast", "Central"])
    CustomerLocation_Valid: SoapString = OutputField(cef_types=["md5"])
    EntityLink: SoapString = OutputField(cef_types=["md5"])
    EntityLink_RecID: SoapString = OutputField(cef_types=["md5"])
    Impact: SoapString = OutputField(example_values=["Low", "High"])
    Impact_Valid: SoapString = OutputField(cef_types=["md5"])
    IncidentNetworkUserName: SoapString = OutputField(cef_types=["user name"], example_values=["TSplunk", "JTest"])
    IncidentNumber: SoapNumber = OutputField(example_values=[11092, 11114])
    LastModDateTime: SoapString = OutputField(example_values=["2017-08-29 11:34:03", "2017-09-13 17:16:07"])
    LoginId: SoapString = OutputField(example_values=["TSplunk", "JTest"])
    OrgUnitLink: SoapString = OutputField(cef_types=["md5"])
    OrgUnitLink_RecID: SoapString = OutputField(cef_types=["md5"])
    OrganizationUnitID: SoapString = OutputField(example_values=["GMI"])
    Phone: SoapString = None
    Priority: SoapString = OutputField(example_values=["5", "1"])
    Priority_Valid: SoapString = OutputField(cef_types=["md5"])
    ProfileFullName: SoapString = OutputField(example_values=["Splunk Test", "Test User"])
    ProfileLink: SoapString = OutputField(cef_types=["md5"])
    ProfileLink_RecID: SoapString = OutputField(cef_types=["md5"])
    RecId: SoapString = OutputField(cef_types=["ivanti ticket id"], example_values=["TEST496809F64204942D64E734F2TEST"])
    ReportingOrgUnitID: SoapString = OutputField(example_values=["GMI"])
    ReportingOrgUnitID_Valid: SoapString = OutputField(cef_types=["md5"])
    ResolutionEscLink: SoapString = OutputField(cef_types=["md5"])
    ResolutionEscLink_Category: SoapString = OutputField(example_values=["Frs_data_escalation_watch"])
    ResolutionEscLink_RecID: SoapString = OutputField(cef_types=["md5"])
    ResponseEscLink: SoapString = OutputField(cef_types=["md5"])
    ResponseEscLink_Category: SoapString = OutputField(example_values=["Frs_data_escalation_watch"])
    ResponseEscLink_RecID: SoapString = OutputField(cef_types=["md5"])
    Service: SoapString = OutputField(example_values=["Employee Development", "QA"])
    Service_Valid: SoapString = OutputField(cef_types=["md5"])
    SocialTextHeader: SoapString = OutputField(
        example_values=["Incident 11092: Received generic error while running test", "Incident 11114: Automated playbook ticket"]
    )
    Status: SoapString = OutputField(example_values=["Active"])
    Subject: SoapString = OutputField(example_values=["Received generic error while running test", "Automated playbook ticket"])
    Symptom: SoapString = OutputField(example_values=["Had to restart server multiple times", "Created during an automated test"])
    Urgency: SoapString = OutputField(example_values=["Low", "High"])
    Urgency_Valid: SoapString = OutputField(cef_types=["md5"])
    WaitingEscLink: SoapString = OutputField(cef_types=["md5"])
    WaitingEscLink_Category: SoapString = OutputField(example_values=["Frs_data_escalation_watch"])
    WaitingEscLink_RecID: SoapString = OutputField(cef_types=["md5"])


class QueryTicketFields(IncidentFields):
    IncidentNumber: SoapNumber = OutputField(column_name="Incident Number", example_values=[11095, 11114])
    Subject: SoapString = OutputField(column_name="Name", example_values=["The system is down", "Automated playbook ticket"])
    Symptom: SoapString = OutputField(
        column_name="Description", example_values=["Browser windows are hanging", "Created during an automated test"]
    )
    Service: SoapString = OutputField(column_name="Service", example_values=["Data Service", "QA"])
    Category: SoapString = OutputField(column_name="Category", example_values=["Accident Report", "Performance"])
    Impact: SoapString = OutputField(column_name="Impact", example_values=["High", "Low"])
    Urgency: SoapString = OutputField(column_name="Urgency", example_values=["Low"])
    Status: SoapString = OutputField(column_name="Status", example_values=["Active"])
    ActualCategory: SoapString = OutputField(example_values=["Accident Report", "Performance"])
    ActualService: SoapString = OutputField(example_values=["Data Service", "QA"])
    ActualService_Valid: SoapString = OutputField(cef_types=["md5"])
    Approver_Valid: SoapString = OutputField(cef_types=["md5"])
    Category_Valid: SoapString = OutputField(cef_types=["md5"])
    ClosingEscLink: SoapString = OutputField(cef_types=["md5"])
    ClosingEscLink_Category: SoapString = OutputField(example_values=["Frs_data_escalation_watch"])
    ClosingEscLink_RecID: SoapString = OutputField(cef_types=["md5"])
    CreatedDateTime: SoapString = OutputField(example_values=["2017-08-24 14:07:29", "2017-09-13 17:15:39"])
    CustomerDepartment: SoapString = OutputField(example_values=["Manufacturing", "IT"])
    CustomerLocation: SoapString = OutputField(example_values=["Southern Europe", "Central"])
    CustomerLocation_Valid: SoapString = OutputField(cef_types=["md5"])
    Impact_Valid: SoapString = OutputField(cef_types=["md5"])
    IncidentNetworkUserName: SoapString = OutputField(cef_types=["user name"], example_values=["JTest", "JSplunk"])
    LastModBy: SoapString = OutputField(example_values=["InternalServices"])
    LastModDateTime: SoapString = OutputField(example_values=["2017-08-24 14:07:33", "2017-09-13 17:15:43"])
    LoginId: SoapString = OutputField(example_values=["JTest", "JSplunk"])
    Phone: SoapString = OutputField(example_values=["+86 10 0000 0000"])
    Priority: SoapString = OutputField(example_values=["5"])
    Priority_Valid: SoapString = OutputField(cef_types=["md5"])
    ProfileLink: SoapString = OutputField(cef_types=["md5"])
    ProfileLink_RecID: SoapString = OutputField(cef_types=["md5"])
    RecId: SoapString = OutputField(cef_types=["md5"], example_values=["TEST496809F64204942D64E734F2TEST"])
    ResolutionEscLink: SoapString = OutputField(cef_types=["md5"])
    ResolutionEscLink_Category: SoapString = OutputField(example_values=["Frs_data_escalation_watch"])
    ResolutionEscLink_RecID: SoapString = OutputField(cef_types=["md5"])
    ResponseEscLink: SoapString = OutputField(cef_types=["md5"])
    ResponseEscLink_Category: SoapString = OutputField(example_values=["Frs_data_escalation_watch"])
    ResponseEscLink_RecID: SoapString = OutputField(cef_types=["md5"])
    SLA: SoapString = OutputField(example_values=["Data Service (Default) for GMI"])
    SLADisplayText: SoapString = OutputField(example_values=["Data Service (Default) for GMI"])
    SLALink: SoapString = OutputField(cef_types=["md5"])
    SLALink_Category: SoapString = OutputField(example_values=["ServiceAgreement.SLA"])
    SLALink_RecID: SoapString = OutputField(cef_types=["md5"])
    Service_Valid: SoapString = OutputField(cef_types=["md5"])
    SocialTextHeader: SoapString = OutputField(
        example_values=["Incident 11095: The system is down", "Incident 11114: Automated playbook ticket"]
    )
    WaitingEscLink: SoapString = OutputField(cef_types=["md5"])
    WaitingEscLink_Category: SoapString = OutputField(example_values=["Frs_data_escalation_watch"])
    WaitingEscLink_RecID: SoapString = OutputField(cef_types=["md5"])


class EmployeeFields(SoapOutput):
    AccessListOrgUnit: SoapString = None
    Address1: SoapString = OutputField(example_values=["1150 Kelly Johnson Blvd, Suite 100\n\n"])
    Address1City: SoapString = OutputField(example_values=["Colorado Springs"])
    Address1Country: SoapString = OutputField(example_values=["USA"])
    Address1Line2: SoapString = None
    Address1State: SoapString = OutputField(example_values=["CO"])
    Address1Zip: SoapString = OutputField(example_values=["80920"])
    Birthdate: SoapString = OutputField(example_values=["1972-02-29 00:00:00"])
    BuildingName: SoapString = None
    BusinessUnit: SoapString = OutputField(example_values=["Product Management"])
    BusinessUnitID: SoapString = OutputField(cef_types=["md5"])
    ContactId: SoapString = OutputField(example_values=["9e269009-2119-e411-84ee-005056a60016", "040f8ac7-3450-e711-948c-061b2fd21d7a"])
    CostCentre: SoapString = OutputField(example_values=["501-1001"])
    CreatedBy: SoapString = OutputField(example_values=["wyu", "frs.admin"])
    CreatedDateTime: SoapString = OutputField(example_values=["2014-07-31 18:09:12", "2017-06-13 04:33:34"])
    CreationMethod: SoapString = None
    CreationMethod_Valid: SoapString = None
    CreationSource: SoapString = None
    CustID: SoapString = OutputField(example_values=["RJessee"])
    DN: SoapString = None
    DefaultChargingAccount: SoapString = OutputField(example_values=["Sales and Marketing General"])
    DefaultChargingAccount_Valid: SoapString = OutputField(cef_types=["md5"])
    Department: SoapString = OutputField(example_values=["Administration"])
    DepartmentCode: SoapString = OutputField(example_values=["1020-13"])
    Department_Sync: SoapString = None
    Department_Valid: SoapString = OutputField(cef_types=["md5"])
    Disabled: SoapBoolean = None
    Emp_LoginId: SoapString = None
    EmployeeInformation: SoapString = None
    EmployeeLocation: SoapString = OutputField(example_values=["Northern Europe"])
    EmployeeLocation_Valid: SoapString = OutputField(cef_types=["md5"])
    EmployeePhoto: SoapString = None
    EmployeePhotoName: SoapString = OutputField(cef_types=["file path"], example_values=["C:\\fakepath\\BMorris.jpg"])
    EmployeePhotoRevision: SoapNumber = OutputField(example_values=[1])
    EnableIPCMIntegration: SoapBoolean = None
    EntityLink: SoapString = OutputField(cef_types=["md5"])
    EntityLink_Category: SoapString = OutputField(example_values=["OrganizationalUnit"])
    EntityLink_RecID: SoapString = OutputField(cef_types=["md5"])
    FirstName: SoapString = OutputField(example_values=["Randy", "Dev-Phantom"])
    Floor: SoapString = None
    GlobalId: SoapString = None
    HiredDate: SoapString = OutputField(example_values=["2004-04-07 00:00:00"])
    IPCM_AgentGroup: SoapString = OutputField(example_values=["Demo agent group"])
    IPCM_AgentGroup_Valid: SoapString = OutputField(cef_types=["md5"])
    IPCM_Audited: SoapString = OutputField(example_values=["Group Defined"])
    IPCM_Audited_Valid: SoapString = OutputField(cef_types=["md5"])
    IPCM_Description: SoapString = None
    IPCM_EnableIPCMUser: SoapBoolean = None
    IPCM_InitialAgentStatus: SoapString = OutputField(example_values=["Group Defined"])
    IPCM_InitialAgentStatus_Valid: SoapString = OutputField(cef_types=["md5"])
    IPCM_InitialNotReadyReason: SoapString = OutputField(example_values=["Group Defined"])
    IPCM_InitialNotReadyReason_Valid: SoapString = OutputField(cef_types=["md5"])
    IPCM_NotReadyRequired: SoapString = OutputField(example_values=["Group Defined"])
    IPCM_NotReadyRequired_Valid: SoapString = OutputField(cef_types=["md5"])
    IPCM_OverrideDN: SoapString = None
    IPCM_RecordingPct: SoapNumber = OutputField(example_values=[0])
    IPCM_SearchableByName: SoapString = None
    IPCM_UILanguage: SoapString = OutputField(example_values=["English (United States)"])
    IPCM_UILanguage_Valid: SoapString = OutputField(cef_types=["md5"])
    IPCM_VOIPLink: SoapString = OutputField(cef_types=["md5"])
    IPCM_VOIPLink_Category: SoapString = OutputField(example_values=["CI.VOIP"])
    IPCM_VOIPLink_RecID: SoapString = OutputField(cef_types=["md5"])
    IPCM_VoiceAgent: SoapBoolean = None
    IPCM_VoiceSupervisor: SoapBoolean = None
    IPCM_WrapupSeconds: SoapNumber = OutputField(example_values=[0])
    IPCM_WrapupTimeout: SoapString = OutputField(example_values=["Group Defined"])
    IPCM_WrapupTimeout_Valid: SoapString = OutputField(cef_types=["md5"])
    IVRPinCode: SoapString = OutputField(example_values=["0"])
    IdentityId: SoapString = OutputField(example_values=["9f269009-2119-e411-84ee-005056a60016", "050f8ac7-3450-e711-948c-061b2fd21d7a"])
    InitialNotReadyReasonValue: SoapString = None
    InitialNotReadyReasonValue_Valid: SoapString = None
    InternalPwdDateTime: SoapString = OutputField(example_values=["2017-06-13 04:25:34", "2017-06-21 16:00:00"])
    IsAutoProvisioned: SoapString = None
    IsExternalAuth: SoapBoolean = None
    IsInternalAuth: SoapBoolean = None
    IsNamedUser: SoapBoolean = None
    Language: SoapString = None
    Language_Valid: SoapString = None
    LastExternalLoginId: SoapString = None
    LastModBy: SoapString = OutputField(example_values=["wyu", "frs.admin"])
    LastModDateTime: SoapString = OutputField(example_values=["2014-07-31 18:11:02", "2017-06-13 04:35:28"])
    LastName: SoapString = OutputField(example_values=["Jessee", "Admin"])
    LocationLink: SoapString = OutputField(cef_types=["md5"])
    LocationLink_Category: SoapString = OutputField(example_values=["Location"])
    LocationLink_RecID: SoapString = OutputField(cef_types=["md5"])
    LockDate: SoapString = None
    LockType: SoapString = OutputField(example_values=["0"])
    LoginAttemptCount: SoapNumber = OutputField(example_values=[0])
    LoginId_Name: SoapString = None
    ManagerEmail: SoapString = OutputField(cef_types=["email"], example_values=["test@phantom.us"])
    ManagerLink: SoapString = OutputField(cef_types=["md5"])
    ManagerLink_Category: SoapString = OutputField(example_values=["Employee"])
    ManagerLink_RecID: SoapString = OutputField(cef_types=["md5"])
    MiddleName: SoapString = None
    NamedLicenseBundle: SoapString = None
    NamedLicenseBundle_Valid: SoapString = None
    NetworkUserName: SoapString = OutputField(cef_types=["user name"], example_values=["splunk.admin", "phantom.admin"])
    NotificationLink: SoapString = None
    NotificationLink_Category: SoapString = None
    NotificationLink_RecID: SoapString = None
    OrgUnitLink: SoapString = OutputField(cef_types=["md5"])
    OrgUnitLink_Category: SoapString = OutputField(example_values=["OrganizationalUnit"])
    OrgUnitLink_RecID: SoapString = OutputField(cef_types=["md5"])
    OrganizationalUnit: SoapString = OutputField(example_values=["GMI", "Default"])
    Owner: SoapString = OutputField(example_values=["wyu", "frs.admin"])
    Owner_Valid: SoapString = OutputField(cef_types=["md5"])
    ParentLink: SoapString = None
    ParentLink_Category: SoapString = None
    ParentLink_RecID: SoapString = OutputField(cef_types=["md5"])
    PasswordExpiration: SoapBoolean = None
    Phone1: SoapString = OutputField(example_values=["+1 719.531.5007"])
    Phone1Ext: SoapString = None
    Phone2: SoapString = None
    Phone2Ext: SoapString = None
    Prefix: SoapString = OutputField(example_values=["Mr."])
    Prefix_Valid: SoapString = OutputField(cef_types=["md5"])
    PrimaryPhone: SoapString = OutputField(example_values=["+1 719.531.5007"])
    ProfileID: SoapString = OutputField(example_values=["LPlumber"])
    ReadOnly: SoapString = None
    RecId: SoapString = OutputField(cef_types=["md5"])
    RegionLink: SoapString = None
    RegionLink_Category: SoapString = None
    RegionLink_RecID: SoapString = None
    RemoteControlPwd: SoapString = None
    RemoteControlUID: SoapString = None
    ReportedByLink: SoapString = None
    ReportedByLink_Category: SoapString = None
    ReportedByLink_RecID: SoapString = None
    Room: SoapString = None
    SLAClass: SoapString = OutputField(example_values=["GOLD"])
    SLAClass_Valid: SoapString = OutputField(cef_types=["md5"])
    Status: SoapString = OutputField(example_values=["Active"])
    Status_Valid: SoapString = OutputField(cef_types=["md5"])
    Suffix: SoapString = None
    Suffix_Valid: SoapString = OutputField(cef_types=["md5"])
    Supervisor: SoapString = OutputField(example_values=["Splunk T User"])
    Team: SoapString = OutputField(example_values=["IT", "Service Desk"])
    TeamEmail: SoapString = OutputField(cef_types=["email"], example_values=["test@phantom.us"])
    TeamManagerEmail: SoapString = OutputField(cef_types=["email"], example_values=["test@phantom.us"])
    Team_Valid: SoapString = OutputField(cef_types=["md5"])
    TempPwdDatetime: SoapString = OutputField(example_values=["2016-09-02 09:46:35"])
    TerminatedDate: SoapString = OutputField(example_values=["2008-09-17 00:00:00"])
    Title: SoapString = OutputField(example_values=["IT Manager"])
    Title_Sync: SoapString = None
    Title_Valid: SoapString = OutputField(cef_types=["md5"])
    VIP: SoapBoolean = None
    WeeklyAvailability: SoapString = None
    ivnt_BuildingLink: SoapString = None
    ivnt_BuildingLink_Category: SoapString = None
    ivnt_BuildingLink_RecID: SoapString = None
    ivnt_BuildingName: SoapString = None
    ivnt_Country: SoapString = None
    ivnt_CubicleLink: SoapString = None
    ivnt_CubicleLink_Category: SoapString = None
    ivnt_CubicleLink_RecID: SoapString = None
    ivnt_CubicleNumber: SoapString = None
    ivnt_CurrencyText: SoapString = None
    ivnt_Director: SoapString = None
    ivnt_FloorLink: SoapString = None
    ivnt_FloorLink_Category: SoapString = None
    ivnt_FloorLink_RecID: SoapString = None
    ivnt_FloorName: SoapString = None
    ivnt_HRCaseLink: SoapString = None
    ivnt_HRCaseLink_Category: SoapString = None
    ivnt_HRCaseLink_RecID: SoapString = None
    ivnt_UpdateBuilding: SoapString = None
    ivnt_UpdateBuilding_Valid: SoapString = None
    ivnt_UpdateFloor: SoapString = None
    ivnt_UpdateFloor_Valid: SoapString = None
    ivnt_UpdateLocation: SoapString = None
    ivnt_UpdateLocation_Valid: SoapString = None
    ivnt_WorkOrderlink: SoapString = None
    ivnt_WorkOrderlink_Category: SoapString = None
    ivnt_WorkOrderlink_RecID: SoapString = None


class GetUserFields(EmployeeFields):
    LoginID: SoapString = OutputField(column_name="Username", example_values=["splunk.user", "phantom.admin"])
    DisplayName: SoapString = OutputField(column_name="Full Name", example_values=["Splunk Test", "Dev-Phantom Admin"])
    PrimaryEmail: SoapString = OutputField(column_name="Email", cef_types=["email"], example_values=["test@phantom.us"])


class ListUsersFields(EmployeeFields):
    LoginID: SoapString = OutputField(column_name="Username", example_values=["admin.splunk"])
    DisplayName: SoapString = OutputField(column_name="Full Name", example_values=["Splunk Test"])
    PrimaryEmail: SoapString = OutputField(column_name="Email", cef_types=["email"], example_values=["test@phantom.us"])
    ContactId: SoapString = OutputField(example_values=["9e269009-2119-e411-84ee-005056a60016"])
    CreatedBy: SoapString = OutputField(example_values=["wyu"])
    CreatedDateTime: SoapString = OutputField(example_values=["2014-07-31 18:09:12"])
    EntityLink: SoapString = OutputField(cef_types=["md5"])
    EntityLink_RecID: SoapString = OutputField(cef_types=["md5"])
    FirstName: SoapString = OutputField(example_values=["Randy"])
    IdentityId: SoapString = OutputField(example_values=["9f269009-2119-e411-84ee-005056a60016"])
    InternalPwdDateTime: SoapString = OutputField(example_values=["2017-06-13 04:25:34"])
    LastModBy: SoapString = OutputField(example_values=["wyu"])
    LastModDateTime: SoapString = OutputField(example_values=["2014-07-31 18:11:02"])
    LastName: SoapString = OutputField(example_values=["Jessee"])
    NetworkUserName: SoapString = OutputField(cef_types=["user name"], example_values=["admin.user"])
    OrgUnitLink: SoapString = OutputField(cef_types=["md5"])
    OrgUnitLink_RecID: SoapString = OutputField(cef_types=["md5"])
    OrganizationalUnit: SoapString = OutputField(example_values=["GMI"])
    Owner: SoapString = OutputField(example_values=["wyu"])
    Owner_Valid: SoapString = OutputField(cef_types=["md5"])
    RecId: SoapString = OutputField(cef_types=["md5"])
    Supervisor: SoapString = OutputField(example_values=["Admin T User"])
    Team: SoapString = OutputField(example_values=["IT"])
    Team_Valid: SoapString = OutputField(cef_types=["md5"])


class CreatedIncident(SoapOutput):
    Alias: str | None = None
    BusinessObjectName: str | None = OutputField(example_values=["Incident"])
    FieldValues: CreateTicketFields | None = None
    RecID: str | None = OutputField(cef_types=["md5", "ivanti ticket id"], example_values=["TEST496809F64204942D64E734F2TEST"])
    TableRef: str | None = OutputField(example_values=["Incident#"])


class CreateTicketOutput(SoapOutput):
    obj: CreatedIncident | None = None
    recId: str | None = OutputField(cef_types=["md5"], example_values=["TEST496809F64204942D64E734F2TEST"])
    status: str | None = OutputField(example_values=["Success"])


class CreateTicketSummary(ActionOutput):
    created_ticket_id: str = OutputField(cef_types=["md5"], example_values=["TEST496809F64204942D64E734F2TEST"])


class UpdatedIncident(SoapOutput):
    Alias: str | None = None
    BusinessObjectName: str | None = OutputField(example_values=["Incident"])
    FieldValues: UpdateTicketFields | None = None
    RecID: str | None = OutputField(cef_types=["md5", "ivanti ticket id"], example_values=["TEST496809F64204942D64E734F2TEST"])
    TableRef: str | None = OutputField(example_values=["Incident#"])


class UpdateTicketOutput(SoapOutput):
    obj: UpdatedIncident | None = None
    exceptionReason: str | None = None
    recId: str | None = OutputField(cef_types=["ivanti ticket id"], example_values=["TEST496809F64204942D64E734F2TEST"])
    status: str | None = OutputField(example_values=["Success"])


class QueriedIncident(SoapOutput):
    Alias: str | None = None
    BusinessObjectName: str | None = OutputField(example_values=["Incident"])
    FieldValues: QueryTicketFields | None = None
    RecID: str | None = OutputField(cef_types=["md5"], example_values=["TEST496809F64204942D64E734F2TEST"])
    TableRef: str | None = OutputField(example_values=["Incident#"])


class QueryTicketObjectGroup(SoapOutput):
    WebServiceBusinessObject: list[QueriedIncident] | None = None


class QueryTicketObjectList(SoapOutput):
    ArrayOfWebServiceBusinessObject: list[QueryTicketObjectGroup] | None = None


class RunQueryOutput(SoapOutput):
    objList: QueryTicketObjectList | None = None
    status: str | None = OutputField(example_values=["Success"])


class RunQuerySummary(ActionOutput):
    num_tickets: int = OutputField(example_values=[8, 1])


class UserRecord(SoapOutput):
    Alias: str | None = None
    BusinessObjectName: str | None = OutputField(example_values=["Employee"])
    FieldValues: GetUserFields | None = None
    RecID: str | None = OutputField(column_name="ID", cef_types=["ivanti user id"])
    TableRef: str | None = OutputField(example_values=["Employee#"])


class GetUserObjectGroup(SoapOutput):
    WebServiceBusinessObject: list[UserRecord] | None = None


class GetUserObjectList(SoapOutput):
    ArrayOfWebServiceBusinessObject: list[GetUserObjectGroup] | None = None


class GetUserOutput(SoapOutput):
    objList: GetUserObjectList | None = None
    status: str | None = OutputField(example_values=["Success"])


class GetUserSummary(ActionOutput):
    user_rec_id: str | None = OutputField(cef_types=["md5"])


class ListedUserRecord(SoapOutput):
    Alias: str | None = None
    BusinessObjectName: str | None = OutputField(example_values=["Employee"])
    FieldValues: ListUsersFields | None = None
    RecID: str | None = OutputField(column_name="ID", cef_types=["ivanti user id"])
    TableRef: str | None = OutputField(example_values=["Employee#"])


class ListUsersObjectGroup(SoapOutput):
    WebServiceBusinessObject: list[ListedUserRecord] | None = None


class ListUsersObjectList(SoapOutput):
    ArrayOfWebServiceBusinessObject: list[ListUsersObjectGroup] | None = None


class ListUsersOutput(SoapOutput):
    objList: ListUsersObjectList | None = None
    status: str | None = OutputField(example_values=["Success"])


class ListUsersSummary(ActionOutput):
    num_users: int = OutputField(example_values=[167])
