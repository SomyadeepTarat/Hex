# HEX in India

Use invented examples only. HEX demonstrates facility navigation and capacity scenarios. It cannot diagnose, reserve a bed, approve a transfer or establish clinical safety.

## What the demo measures

Both fictional feeds cover 28 consecutive Indian reporting days at three hospitals. Store offset-aware timestamps and group by IST. The test suite checks reproducibility, allowed columns, synthetic IDs, coverage and occupancy bounds. The adult age bands are incomplete. Admission probabilities, distances, staffing and costs are illustrative. Do not extrapolate to children, districts or national disease burden.

An observed day has at least one case. This cannot prove a complete submission. A missing day suppresses that hospital's seven-day model forecast. Planning falls back to its observed-day average and stops without any recent observations. A pilot needs explicit daily closure reports, including genuine zero-case days.

The 15-minute freshness window is a demo choice. Expired reports make a plan historical. Transfer scenarios use current acceptance as a proxy. Staff must separately confirm receiving capacity, clinical suitability and transport. A public status flag must never delay emergency care.

## Before a pilot

- Pick a state and facility class. Review applicable state registration and emergency obligations with local counsel. The [Clinical Establishments Act FAQ](https://clinicalestablishments.mohfw.gov.in/faq?page=3) discusses stabilisation within available capacity where applicable. Keep [112](https://www.mha.gov.in/emergency-response-support-system-erss) visible independently of matching.
- Review the [DPDP Rules and commencement timeline](https://www.meity.gov.in/documents/act-and-policies/digital-personal-data-protection-rules-2025-gDOxUjMtQWa) for the pilot date. Document purposes, lawful processing, notices, children’s data, retention, grievance handling, incident response and processor arrangements. Keep real patient text out of the demo and optional external AI. Obtain institutional privacy and clinical review before collecting data.
- Compare each participating public facility against the relevant [Indian Public Health Standards](https://nhm.gov.in/index1.php?lang=1&level=3&lid=154&sublinkid=284). Validate staffing, service definitions and capacity with its team. IPHS does not certify a synthetic dataset.
- For record exchange, select the applicable published [ABDM FHIR implementation guide](https://www.nrces.in/ndhm/fhir/r4/) and validate profiles, terminology and consent flows. HEX uses internal CSV and JSON. It has no ABDM certification or live integration.
- Have clinicians review emergency wording, language coverage and intended use. Assess regulatory classification before clinical decision support. Start with retrospective aggregate evaluation and compare against persistence before considering operational use.
