# Data-quality findings

## 1. TEC-01/B salary magnitude inconsistency

The JobsGO posting `39c3068a790238a1e97ff4397d49f1b7` stores
`18000000000000 - 28000000000000 VND`, while its benefit text says
`18,000,000–28,000,000 VND/month`. Silver processing copies the incoming salary
string and the Gold Neo4j sync copies the stored value. This proves an
inconsistency in the stored row and a non-normalizing lineage path; it does not
identify whether the error originated in the source page, crawler/parser, or
upstream normalization. The raw bronze object was not inspected. No production
data was changed.

## 2. Job versus company location

The Reeracoen Senior BrSE title/job record says Nam Từ Liêm, Hà Nội, while the
Company node location is Hồ Chí Minh. TEC-01/F describes Hồ Chí Minh as the
posting location, apparently taking the company-level location instead of the
job location. The answer's company/job identity and Python mention are
traceable, but this location is not supported for that posting.

FPT Software's company record lists both Hà Nội and Hồ Chí Minh; the specific
Backend Engineer job row used by COM-01 says Hà Nội. COM-01/C states that this
job is in both cities, conflating company-wide locations with the posting.

## 3. Alternative technology requirements overstated

The Techcom Securities Senior Cloud Engineer requirement groups Python with
Go/Bash as alternatives; it does not establish Python as individually
mandatory. MUL-01/B–E repeatedly state Python as a hard requirement. The Liam
Fresher Fullstack posting requires at least two of four listed technologies
(Python, JavaScript, React Native, Flutter); MUL-01/F incorrectly says Python
is required and introduces FastAPI, which is not one of the four listed
technologies. These are generation/interpretation errors against source text,
not a production correction request.

## 4. Salary unit and provenance

The Techcom Securities salary field is `1500 - 2500 USD`; answer variants
adding “/month” assert a unit not stated in the stored field. Treat this as
unsupported unit expansion, not as proof the numeric field itself is incorrect.

## Classification limits

Findings separate stored-data inconsistency, field lineage, job/company
location mismatch, and answer-generation overstatement. Root cause for the
JobsGO scale mismatch remains unresolved without the upstream raw object. No
crawler, ETL, source code, or production database was modified.
