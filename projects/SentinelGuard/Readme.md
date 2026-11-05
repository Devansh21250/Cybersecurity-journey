# SentinelGuard — Healthcare SOC Detection Lab

A simulated healthcare security-monitoring lab built with **Azure Log Analytics (Microsoft Sentinel-enabled workspace), Kusto Query Language (KQL) and Azure Workbooks**. It shows how an analyst can investigate suspicious sign-in activity, application consent and bulk access to electronic health records (EHRs) using five KQL detection queries and a workbook dashboard.

> **All data in this repository is synthetic.** The organisation ("Contoso Health"), the users, the IP addresses and the patient IDs are fictional. Nothing here is real telemetry, a real incident or real patient data.

## The simulated scenario

A fictional nurse account, `priya.sharma@contoso.com`, is signed in from Delhi. A foreign IP address (`185.220.101.45`, Bucharest, Romania) then makes six failed sign-in attempts against the account, followed by successful sign-ins to an EHR portal. The same account then accesses a burst of patient records (including export actions) and grants consent to two applications within a minute.

Each of the five detection queries is written to surface one stage of this scenario. Normal-looking activity from other users is included in the EHR and OAuth datasets.

## Repository structure

```text
SentinelGuard/
├── README.md
├── data/
│   ├── signin_logs_2nd_draft.csv     # 13 synthetic sign-in events
│   ├── ehr_access_logs.csv           # 27 synthetic EHR audit events
│   └── oauth_consents.csv            # 4 synthetic OAuth consent events
├── kql/
│   ├── brute-force-detection.kql
│   ├── impossible-travel.kql
│   ├── successful-foreign-ehr-signins.kql
│   ├── oauth-consent-detection.kql
│   └── bulk-ehr-access.kql
├── Evidence/                          # query results (times shown in UTC)
│   ├── brute-force.png
│   ├── impossible-travel.png
│   ├── successful-foreign-ehr-signins.png
│   ├── oauth-consent.png
│   └── bulk-ehr-access.png
└── SOC-dashboard-workbook/
    ├── SOC_dashboard_workbook.json    # exported Azure Workbook definition
    └── Dashboard_Screenshots/         # dashboard panels (times shown in local time)
```

## Detection queries

| # | Query file | What it looks for | Result on the sample data |
|---|---|---|---|
| 1 | `kql/brute-force-detection.kql` | Five or more failed sign-ins (`ResultType != 0`) from the same IP against the same user within a 10-minute window | 1 hit: 6 failures from `185.220.101.45` |
| 2 | `kql/impossible-travel.kql` | Successful sign-ins by the same user from different locations 1–120 minutes apart | Delhi → Bucharest, 107 minutes (see *Known limitations*) |
| 3 | `kql/successful-foreign-ehr-signins.kql` | Successful sign-ins to apps whose name contains "EHR", "Patient" or "Healthcare" from a location that does not contain "India" | 6 sign-ins, 1 user, 1 IP |
| 4 | `kql/oauth-consent-detection.kql` | Successful "Consent to application" events: two or more by the same user and IP within 10 minutes | 1 hit: 2 consents (`PatientSync Backup`, `MedVault Exporter`) |
| 5 | `kql/bulk-ehr-access.kql` | Five or more distinct patient IDs accessed by the same user and IP within a 5-minute window | 2 windows: 12 and 6 distinct patients |

These queries flag activity **for investigation**. None of them proves account compromise, malicious intent or data theft on its own.

### Evidence

| Query | Screenshot |
|---|---|
| Brute force | [`Evidence/brute-force.png`](Evidence/brute-force.png) |
| Impossible travel | [`Evidence/impossible-travel.png`](Evidence/impossible-travel.png) |
| Successful foreign EHR sign-ins | [`Evidence/successful-foreign-ehr-signins.png`](Evidence/successful-foreign-ehr-signins.png) |
| OAuth consent | [`Evidence/oauth-consent.png`](Evidence/oauth-consent.png) |
| Bulk EHR access | [`Evidence/bulk-ehr-access.png`](Evidence/bulk-ehr-access.png) |

## SOC dashboard workbook

`SOC-dashboard-workbook/SOC_dashboard_workbook.json` is an Azure Workbook that combines the results into one view. It contains a title and disclaimer block plus five query panels:

| Panel | Screenshot |
|---|---|
| Dashboard header and data disclaimer | [`Executive_Summary.png`](SOC-dashboard-workbook/Dashboard_Screenshots/Executive_Summary.png) |
| Sign-in activity timeline | [`sign_in_timeline.png`](SOC-dashboard-workbook/Dashboard_Screenshots/sign_in_timeline.png) |
| Failed sign-ins by source IP and location | [`failed_sign_ins.png`](SOC-dashboard-workbook/Dashboard_Screenshots/failed_sign_ins.png) |
| Successful foreign EHR sign-ins | [`Successful_Foreign_EHR_Sign-ins.png`](SOC-dashboard-workbook/Dashboard_Screenshots/Successful_Foreign_EHR_Sign-ins.png) |
| EHR access summary (distinct patients, total and export events) | [`ehr_access_summary.png`](SOC-dashboard-workbook/Dashboard_Screenshots/ehr_access_summary.png) |
| OAuth application consent activity | [`oauth_consent_activity.png`](SOC-dashboard-workbook/Dashboard_Screenshots/oauth_consent_activity.png) |

### A note on time zones

All timestamps in the CSV files are **UTC** (they end in `Z`). The `Evidence/` screenshots label their time columns `[UTC]`, so the EHR sign-ins appear at 03:17–03:22. The dashboard screenshots were taken in a browser set to Indian Standard Time (UTC+5:30), and workbook tables display times in the browser's local time zone. The same events therefore appear 5 hours 30 minutes later there (for example 8:47 AM). The data is identical; only the display differs.

## Data and tables

The queries expect three custom tables in a Log Analytics workspace. The column names below are the ones the queries use.

| Dataset (`data/`) | Table | Columns used by the queries |
|---|---|---|
| `signin_logs_2nd_draft.csv` | `SigninLogsV4_CL` | `EventTime_t`, `UserPrincipalName_s`, `IPAddress`, `Location_s`, `ResultType`, `ResultDescription`, `AppDisplayName_s` |
| `ehr_access_logs.csv` | `EHRAuditV1_CL` | `EventTime_t`, `UserPrincipalName_s`, `PatientID_s`, `Action_s`, `IPAddress` |
| `oauth_consents.csv` | `OAuthConsentsV1_CL` | `EventTime_t`, `UserPrincipalName_s`, `OperationName`, `AppDisplayName_s`, `IPAddress`, `ResultDescription` |

The CSV headers do not carry the `_s` / `_t` suffixes; those come from how the columns were created in the lab workspace. If you load the data differently, update the table and column names in the `.kql` files to match.

## Running it yourself

1. Create or select a Log Analytics workspace (Microsoft Sentinel is optional for these queries).
2. Create the three tables above and load the CSV files from `data/` into them.
3. Open **Logs** and run the queries from `kql/`. Compare your results with the *Result on the sample data* column above.
4. To use the dashboard, open **Workbooks → New → Advanced Editor**, paste in `SOC_dashboard_workbook.json`, and select your workspace if prompted.
5. The workbook filters on the workbook time range, which defaults to the last 7 days. If the panels are empty, widen the time range so it covers the date you loaded the data.

## Known limitations

- The data is simulated and small (13 sign-in, 27 EHR and 4 OAuth events). Results show that the queries work on this data, not how they would perform on real telemetry.
- Thresholds (5 failures in 10 minutes, 5 patients in 5 minutes, a 120-minute travel window) are demonstration choices, not production standards.
- Location-based detections depend on the locations recorded in the sample data. Location alone is not proof of malicious activity, and a real deployment would need approved-location baselines.
- The queries are run ad hoc in Logs. No scheduled Sentinel analytics rules, alerts or incidents are configured.
- **Impossible travel** returns one row for each later successful sign-in, so the single Delhi → Bucharest event appears as six rows (107–112 minutes). It needs deduplication.
- **Brute force** groups failures by `TimeGenerated` (ingestion time), not by the event time stored in `EventTime_t`. It works here because all rows were loaded together, but the other queries use `EventTime_t`.
- The sample sign-in data uses `ResultType` 501 / "Unknown" for failures rather than a real Microsoft Entra error code.
- The three datasets are not fully consistent: some users have EHR or OAuth events but no sign-in events.
- The ingestion steps used to load the CSVs are not yet documented in detail.

## Planned improvements

- Deduplicate the impossible-travel query and switch brute force to event time.
- Document the table creation and data-loading steps.
- Add MITRE ATT&CK mappings for each detection.
- Add an incident-style write-up of the simulated scenario.
- Convert selected queries to scheduled analytics rules with alerting.

## Disclaimer

This is an independent educational project. It is not connected to any production or healthcare environment and must not be used to make clinical, compliance or production security decisions.