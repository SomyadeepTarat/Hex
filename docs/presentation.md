# HEX | Three-minute live demo

**Opening line**  
“A hospital can be nearby and still be the wrong place to call. HEX lets someone check reported services today and lets hospital teams explore what could happen if demand rises tomorrow. Everything you’ll see uses fictional data.”

## Before the judges arrive

1. From the project root run `.venv/bin/python scripts/start.py`. Restart an older HEX server first. Keep it on localhost. Open [care](http://localhost:8000/find-care/) and [operations](http://localhost:8000/hospital/) in separate windows. Skip the introduction. Keep the terminal and .env off screen.
2. Sign in as **City network · Administrator**. Click **Publish fresh synthetic network reports** shortly before presenting. Reports expire after 15 minutes. This replays saved values, including any closed hospital, so confirm Riverside and North District are accepting.
3. Select **Riverside Medical Centre**. Save constraints of **12** additional staffed beds and **3** outbound transfers/day. Leave other hospitals at zero for the example below. The starting limits are all zero, which can make every intervention look ineffective.
4. Verify budget **100**, **100** futures and **14** days. Use the synthetic **Normal** feed for the opening comparison. Feed buttons replace the demo case set. Use only in the fictional demo database. Wait for **Plan is current** after each change and check that the input version advances.
5. Keep a screenshot of the surge table as backup. Return to Normal. Restore accepting status and 12 extra beds between rehearsals. Never enter real symptoms, identifiers or records.

## What to say and click

**0:15–0:50 | Find care.** Click **Stomach ache**, optionally tick **Use Groq** after choosing the example, continue, select **Riverside**, then show options.

“HEX suggests Riverside Medical Centre as a place to contact. We check recent reports, acceptance and required services, then compare suitable options using fictional distances. The explanation tells us why. No bed is reserved.”

**0:50–1:20 | Make the result change.** In operations select Riverside, uncheck **Currently accepting patients**, publish and leave both windows visible. Watch North District replace Riverside on the next poll. Restore acceptance and publish.

“One operational update changes what the visitor sees. Both screens read the same FastAPI and SQLite backend. The browser checks every five seconds. No additional model call is needed.”

**1:20–2:15 | Show planning.** Show Normal, switch to **Respiratory surge**, wait for the updated version and current plan. Point to baseline and flex capacity.

“We forecast next-day admissions using ridge regression. Then we simulate demand under different strategies using the same seeded futures for a fair comparison. A person waiting two days contributes two unmet bed-days. With this setup, average simulated unmet demand falls from about 209 to 179 bed-days, roughly 14%. The worst simulated case still has substantial unmet demand.”

Reference run with default fictional occupancy and the settings above

| Surge strategy | Mean unmet bed-days | Worst simulated | Cost units |
| --- | ---: | ---: | ---: |
| Baseline | 208.9 | 1127.3 | 0 |
| Flex capacity | 179.4 | 1024.7 | 100 |
| Redistribution | 195.3 | 1086.3 | 42 |

Normal produced zero unmet demand for all three. The surge plan proposed 10 extra Riverside beds within the 12-bed ceiling. Use the numbers on your screen if inputs differ. Ranking prioritizes the worst simulated outcome. These are scenario estimates, never observed patient benefits.

**2:15–2:45 | Show human control.** Enter `Set HOSP-02 maximum additional staffed beds to 8`. Preview, point out 12 → 8, apply and expand the audit history.

“The planning assistant parses supported commands. The server checks permissions and whether the preview is still current. Changing a planning limit leaves reported public capacity unchanged.”

**2:45–3:00 | Close.** Start over, choose **Emergency**, continue. The warning appears before area selection.

“Recognized urgent phrases stop ordinary matching. This prototype cannot reliably triage emergencies. Our next step would be a supervised pilot to measure report freshness, missed matches and forecast error against real operational baselines.”

**If time is short**, keep the live rerouting and surge comparison. If asked why distance alone fails, choose **Lung specialist** and **Central**. Riverside reports pulmonology at 10 fictional km. Central is closer at 5 km but lacks that reported specialty.

## Questions worth rehearsing

- **Where is the AI?** Optional Groq extracts structured navigation cues and orders approved explanation facts. Application code chooses the facility. Ridge regression forecasts admissions. The planning assistant uses rules. These are separate jobs.
- **How accurate is it?** The saved synthetic temporal test has 3,300 rows. Next-day admissions MAE is 1.61 versus 2.54 for persistence. On held-out synthetic cities it is 1.76 versus 2.50. MAE is the average absolute prediction error in admissions. These figures say nothing about diagnostic accuracy or real hospital performance.
- **Why recommend a hospital with zero free beds?** An assessment may be outpatient. Free general beds are context. Explicit resources must be reported available. Call to confirm. No appointment, transport or admission integration exists.
- **What if the model is wrong or offline?** Input interpretation can miss intent. Show the interpreted tags and edit them. Local matching works for supported inputs. With poor Wi-Fi leave Groq unchecked. A configured key alone does not prove a successful call. Check the explanation source on the initial result.
- **Could someone manipulate the model?** Structured fields and checked fact IDs constrain what it can display. Incorrect tags or missed urgent phrases remain possible. Test adversarial inputs, languages, negation and ambiguous cases with clinical reviewers before any real use.
- **Is it private?** Public searches do not become planning cases. Opting in sends description and tags to Groq and can send comparison facts. Free text may contain identifiers. The separate case ingestion allowlist does not anonymize public prompts. Use synthetic data only. No compliance claim.
- **Is it secure enough to deploy?** No. Demo credentials are in browser code, anyone can select administrator, and public AI calls could consume quota. Keep it on loopback. A pilot needs real identity, scoped access, abuse and spending controls, secure transport, retention rules and monitored audit logs.
- **How reliable are reports?** Hospitals self-report. Five-second polling cannot verify truth. Reports expire after 15 minutes. The demo replay refreshes timestamps on fictional values. Real use needs authenticated feeds, source timestamps and reconciliation.
- **Is this optimal or scalable?** It compares three strategies under assumptions and constraints. No global optimum is proven. SQLite and a single in-process worker suit this local demo. A larger pilot would need durable jobs, concurrency testing and monitoring.

## Recovery

- No match → refresh synthetic reports, check acceptance, then start over to clear old preferences.
- All plans tie → verify surge, nonzero limits, budget, horizon and the newly computed input version.
- Preview rejected → another report or setting changed. Preview again.
- Provider timeout or quota error → start over, choose the example and leave Groq off. The app has no per-minute cap. Three simultaneous calls are allowed per process and provider quotas remain.
- Server unavailable → use the reference table and explain the flow. Clearly identify earlier results as a rehearsal.

Practice once without Wi-Fi. Explain why reducing the planning ceiling changes the simulation while the public bed count stays fixed.
