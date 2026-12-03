# TechRadar VN — current blockers and requested decisions

## Current state

- EXP-03's old Groq pilot is interrupted at 20/36 rows and remains a separate historical run. No OpenAI call has been made.
- The root `.env` selects OpenAI, but the credential previously pasted into chat is treated as exposed. Its rotation is unconfirmed, so the OpenAI pilot must not start yet.
- EXP-02 contains 60 draft questions (12 development, 48 held-out). Human review of answers and supporting evidence is incomplete.
- EXP-04 has no RAGAS or held-out scores. EXP-05 has no clustering fit/grid search. EXP-06 is read-only and still has provenance and coverage gaps.
- RAG tests: 93/97 passed; 3 month-end date defects and 1 test call-capture defect remain.
- Java unit tests excluding `*IntegrationTest`: 1,249 total, 1,235 passed, 7 errors, 7 skipped. Five company duplicate tests have Mockito unfinished stubbing; two graph merge tests have unnecessary stubbing. The integration suite did not complete because the Spring test context starts Kafka listeners against unavailable `localhost:9092`.
- Ruff 0.9.9: `ruff check .` reports 39 errors; `ruff format --check .` reports 20 files to reformat.
- EXP-06: relationship provenance is pending human review; monthly analytics rows from August–December 2026 lack row-level Bronze/Silver lineage; embedding/vector-index coverage is incomplete. December raw clustering rows (381) do not map to the 167 membership rows, and matching snapshot metrics/artifacts are missing.

## Decisions and inputs needed

1. Rotate/revoke the exposed API key, replace it locally in `.env`, then confirm only that rotation is complete. Do not paste the replacement key into chat.
2. Review and approve the EXP-02 answer/evidence ground truth. Until approved, any small OpenAI pilot is engineering-only and cannot support quality claims.
3. Review the six-question development pilot plan and cost estimate. Set an explicit dollar ceiling for the pilot and decide whether a measured-cost report is sufficient before any larger paid work.
4. Explicitly approve or decline each gated run after reviewing the pilot: the 48-row held-out benchmark, large RAGAS evaluation, and broad clustering grid search. These have not been started.
5. Authorize a separate remediation pass for the recorded RAG, Java, and Ruff baseline defects, preserving the original baseline reports and recording post-fix results separately.
6. Provide or approve the Kafka test profile/service needed to complete Java integration tests.
7. Identify the authoritative source/owner for relationship provenance and August–December analytics lineage, and resolve the 381-to-167 clustering snapshot mapping before making quality claims.

No production writes, migrations, crawler/ingestion runs, training, publishing, held-out scoring, RAGAS run, or clustering grid search were performed.
