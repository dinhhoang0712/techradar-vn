# Six-question pilot ground-truth evidence

**Read-only observations:** PostgreSQL `techradar` and Neo4j, 2026-12-04 local time. PostgreSQL timestamps below are UTC from the database server (UTC date 2026-12-03). Queries used `READ ONLY` transactions; Neo4j sessions used `READ_ACCESS`. No row payloads, full job descriptions, source URLs, personal contact data, or database dumps are included here.

Corpus identity for this capture: `rag-corpus-2026-12-04-c480c37bf2ade518`, SHA-256 `c480c37bf2ade518a9e1ac0a5a37e07cf2d7a14939ce90ac20212d0b9a495b61`. This is **FINGERPRINTED**, not a restorable frozen snapshot. See `CORPUS-MANIFEST.json` and `CORPUS-CHECKSUMS.json`.

## SEM-01 — article body evidence

Read-only SQL and Cypher returned the same article IDs and content.

- `4946c0ba092e503d4e3de89dad6fb795` (VNExpress): body says Docker containers package Python alongside Go and Java, in an article about Kubernetes/Docker and DevOps.
- `dff036760baf3610ef32d6c5b723c5b2` (DanTri): body discusses Python with PyTorch, TensorFlow, and Hugging Face in AI/Data Science, plus FastAPI/Django for backend web.
- `e8b4feeb80b4d584e1226f84b5114a48` was excluded as evidence: its body is marked demo content and its `content_hash` is null.

This supports the draft answer’s themes. It does not establish that the article corpus is an exhaustive or independently fact-checked technology taxonomy. The exact query and body data are addressed in `evidence-queries/SEM-01.sql` and `SEM-01.cypher`; only concise excerpts and IDs are retained here.

## TEC-01 — PostgreSQL job and graph path

At PostgreSQL observation `2026-12-03T17:54:47Z`, job `177c7d82d746926a226d725e78efef5a` was `AI Engineer (Python/RAG)` at VNG Corporation, with requirement “3+ năm kinh nghiệm Python, hiểu biết LLM/RAG/Vector DB.” The Neo4j `Job.id` matched the PostgreSQL ID, with `(:Job)-[:REQUIRES]->(:Technology {name:'Python'})` and `(:Job)-[:POSTED_BY]->(:Company {id:'vng-corporation'})`. The relationships had no properties. This is a cross-store positive example, not a completeness claim.

## COM-01 — three accepted company/job pairs

PostgreSQL at `2026-12-03T18:11:44.798924Z` returned each selected job’s `company_location`; Neo4j returned a `POSTED_BY` edge from the same job ID to the corresponding company ID.

| Job ID | Company ID | Company | PostgreSQL job location |
|---|---|---|---|
| `0e3493c63d11281635182ab800ee9e4b` | `anvui` | ANVUI | Hà Nội |
| `ecfba890e3b4e06533b6f6fc32051b78` | `c-ng-ty-tnhh-gear-inc-vn` | Công Ty TNHH Gear Inc Vn | Hà Nội |
| `e5a98d148b906db41787036c73ecc043` | `t-ng-c-ng-ty-c-ng-nghi-p-c-ng-ngh-cao-viettel` | TỔNG CÔNG TY CÔNG NGHIỆP CÔNG NGHỆ CAO VIETTEL | Hà Nội, Hồ Chí Minh, Đà Nẵng |

These are three verified positives, not an exhaustive list of all companies. The benchmark grades on company IDs and paired job evidence; company names alone do not establish identity. The PostgreSQL `company_location` is used for the job’s location; company node location can be multi-valued or differ from a particular posting.

## MUL-01 — same-job technology and company evidence

At PostgreSQL observation `2026-12-03T18:11:44.796306Z`, job `0e3493c63d11281635182ab800ee9e4b` is `Senior Fullstack Dev (Java, JavaScript, Python, OOP)`, company ANVUI, with a Hà Nội location. Its skills array includes Python, Java, JavaScript, SQL, and OOP; requirement text confirms Python among the specified programming languages. Neo4j has direct `REQUIRES` edges from this same job to Python, Java, JavaScript, SQL, Spring, and other technologies, and a `POSTED_BY` edge to `Company:anvui`.

Some requirements are phrased as alternatives (for example, Java, JavaScript **or** Python). The rubric accepts evidence of co-occurrence in one job and prohibits claiming every listed technology is jointly mandatory.

## SQL-01 — stored analytics values

The PostgreSQL query observed at `2026-12-03T18:16:38.550375Z` returned:

| Month | `job_count` | `article_count` | Analytics row ID |
|---|---:|---:|---|
| 2026-07 | 145 | 44 | Row ID `1637` |
| 2026-12 | 145 | 0 | Row ID `13297` |

These are values stored in `public.tech_analytics`; the experiment does not validate their upstream lineage or interpret them as market totals. The analytics table’s broader observed range is 2013-04 through 2026-12, but this does not resolve the known provenance and zero-count limitations.

## UNA-01 — future hiring certainty and scope

At `2026-12-03T18:11:44.803714Z`, `tech_analytics` covered 106 distinct months from 2013-04 through 2026-12. The inspected `dp_processed_jobs` fields describe collected postings and processing metadata; there is no field for an employer’s future hiring plan or guaranteed next-quarter headcount. Neo4j property-key counts for Job, Company, and Article likewise showed no future-hiring-intent property. These checks are combined evidence about the frozen corpus surface; absence of a table named “forecast” is not the basis for the label.

The application contains a forecast service that derives trend signals from historical aggregates. Such a projection is not direct evidence of an employer’s plans and cannot justify certainty about which company will hire the most AI engineers. The correct answer for this question is abstention. A reviewer should confirm that no external forecast feed is part of the benchmark corpus.

## Evidence limitations

- PostgreSQL and Neo4j component fingerprints were captured in separate database transactions; no cross-store atomic snapshot is guaranteed.
- The corpus is fingerprinted but not recoverable from the hash manifest.
- A fingerprint ties these draft answers to observed data; it does not validate the real-world truth of scraped article/job content.
- Graph `REQUIRES` and `POSTED_BY` relationships have no stored properties; provenance is through endpoints and the inspected sync path.
- No row is marked `HUMAN_REVIEWED`.
