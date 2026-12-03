# Model Registry audit

- Observation time: `2026-12-03T13:14:13+00:00`.
- Source: `services/ml-clustering/mlruns.db` read-only SQLite; file mtime and SHA-256 are in `18-REPRODUCIBILITY-MANIFEST.md`.
- This is a local historical registry, not a live registry endpoint.
- Registered model versions: **21**; registered model names: **1**.
- Alias records: `[{"name": "tech_clusterer", "alias": "champion", "version": 21}]`.
- Model artifact URIs recorded by MLflow resolve to a different host and are not present in this workspace; no model binaries were found in the local registry artifact tree.
- Version rows are reproduced below without absolute user paths or credentials.

```json
[
  {
    "name": "tech_clusterer",
    "version": 1,
    "current_stage": "None",
    "status": "READY",
    "run_id": "c77e90f3ec7c42dcbcdf0da31205a686",
    "created_at_utc": "2026-05-09T13:22:19.040+00:00",
    "last_updated_at_utc": "2026-05-09T13:22:19.040+00:00",
    "artifact_status": "NOT_FOUND_EXTERNAL"
  },
  {
    "name": "tech_clusterer",
    "version": 2,
    "current_stage": "None",
    "status": "READY",
    "run_id": "e2702f37be1f487f9a0836561a6f802f",
    "created_at_utc": "2026-05-09T13:27:14.002+00:00",
    "last_updated_at_utc": "2026-05-09T13:27:14.002+00:00",
    "artifact_status": "NOT_FOUND_EXTERNAL"
  },
  {
    "name": "tech_clusterer",
    "version": 3,
    "current_stage": "None",
    "status": "READY",
    "run_id": "6bebaf08d8ed4b939c70409c7c38817c",
    "created_at_utc": "2026-05-10T03:51:00.961+00:00",
    "last_updated_at_utc": "2026-05-10T03:51:00.961+00:00",
    "artifact_status": "NOT_FOUND_EXTERNAL"
  },
  {
    "name": "tech_clusterer",
    "version": 4,
    "current_stage": "None",
    "status": "READY",
    "run_id": "3ff4ed58fdd84965a1fbcd516be2e84c",
    "created_at_utc": "2026-05-10T04:21:59.686+00:00",
    "last_updated_at_utc": "2026-05-10T04:21:59.686+00:00",
    "artifact_status": "NOT_FOUND_EXTERNAL"
  },
  {
    "name": "tech_clusterer",
    "version": 5,
    "current_stage": "None",
    "status": "READY",
    "run_id": "a6ddaa47cb414ee09cb94959fcf5839b",
    "created_at_utc": "2026-05-10T04:28:05.106+00:00",
    "last_updated_at_utc": "2026-05-10T04:28:05.106+00:00",
    "artifact_status": "NOT_FOUND_EXTERNAL"
  },
  {
    "name": "tech_clusterer",
    "version": 6,
    "current_stage": "None",
    "status": "READY",
    "run_id": "f6cc9ca9dc3648b593030b507ba332d6",
    "created_at_utc": "2026-05-10T04:36:10.302+00:00",
    "last_updated_at_utc": "2026-05-10T04:36:10.302+00:00",
    "artifact_status": "NOT_FOUND_EXTERNAL"
  },
  {
    "name": "tech_clusterer",
    "version": 7,
    "current_stage": "None",
    "status": "READY",
    "run_id": "e3b477142c344a3f8e95b8788e3d7746",
    "created_at_utc": "2026-05-10T09:07:02.652+00:00",
    "last_updated_at_utc": "2026-05-10T09:07:02.652+00:00",
    "artifact_status": "NOT_FOUND_EXTERNAL"
  },
  {
    "name": "tech_clusterer",
    "version": 8,
    "current_stage": "None",
    "status": "READY",
    "run_id": "404c5a4c34024b3abe7cf3799d1f4460",
    "created_at_utc": "2026-05-10T09:20:00.435+00:00",
    "last_updated_at_utc": "2026-05-10T09:20:00.435+00:00",
    "artifact_status": "NOT_FOUND_EXTERNAL"
  },
  {
    "name": "tech_clusterer",
    "version": 9,
    "current_stage": "None",
    "status": "READY",
    "run_id": "a6e5646ba138472f9dfd1b15f215df71",
    "created_at_utc": "2026-05-10T11:12:14.267+00:00",
    "last_updated_at_utc": "2026-05-10T11:12:14.267+00:00",
    "artifact_status": "NOT_FOUND_EXTERNAL"
  },
  {
    "name": "tech_clusterer",
    "version": 10,
    "current_stage": "None",
    "status": "READY",
    "run_id": "d1cbe746c77f4383bf7f31ed6463a3e2",
    "created_at_utc": "2026-05-10T11:33:26.260+00:00",
    "last_updated_at_utc": "2026-05-10T11:33:26.260+00:00",
    "artifact_status": "NOT_FOUND_EXTERNAL"
  },
  {
    "name": "tech_clusterer",
    "version": 11,
    "current_stage": "None",
    "status": "READY",
    "run_id": "4b4b4b726d9549b89a7450a251bd6852",
    "created_at_utc": "2026-05-10T15:54:26.037+00:00",
    "last_updated_at_utc": "2026-05-10T15:54:26.037+00:00",
    "artifact_status": "NOT_FOUND_EXTERNAL"
  },
  {
    "name": "tech_clusterer",
    "version": 12,
    "current_stage": "None",
    "status": "READY",
    "run_id": "b6fd1564078d4abb9ec07e47ce8860e7",
    "created_at_utc": "2026-05-11T12:15:20.892+00:00",
    "last_updated_at_utc": "2026-05-11T12:15:20.892+00:00",
    "artifact_status": "NOT_FOUND_EXTERNAL"
  },
  {
    "name": "tech_clusterer",
    "version": 13,
    "current_stage": "None",
    "status": "READY",
    "run_id": "a33190541efb468984d5a351c6b4aa14",
    "created_at_utc": "2026-05-11T12:27:21.395+00:00",
    "last_updated_at_utc": "2026-05-11T12:27:21.395+00:00",
    "artifact_status": "NOT_FOUND_EXTERNAL"
  },
  {
    "name": "tech_clusterer",
    "version": 14,
    "current_stage": "None",
    "status": "READY",
    "run_id": "5c5df06fa6a6459db58c4bfa32752fd5",
    "created_at_utc": "2026-05-11T12:28:55.121+00:00",
    "last_updated_at_utc": "2026-05-11T12:28:55.121+00:00",
    "artifact_status": "NOT_FOUND_EXTERNAL"
  },
  {
    "name": "tech_clusterer",
    "version": 15,
    "current_stage": "None",
    "status": "READY",
    "run_id": "c3a18b12ec0a4847935273ba425b37c4",
    "created_at_utc": "2026-05-11T12:51:14.556+00:00",
    "last_updated_at_utc": "2026-05-11T12:51:14.556+00:00",
    "artifact_status": "NOT_FOUND_EXTERNAL"
  },
  {
    "name": "tech_clusterer",
    "version": 16,
    "current_stage": "None",
    "status": "READY",
    "run_id": "f5d1ebc510f64c8687cad91034cd85d4",
    "created_at_utc": "2026-05-11T12:55:14.610+00:00",
    "last_updated_at_utc": "2026-05-11T12:55:14.610+00:00",
    "artifact_status": "NOT_FOUND_EXTERNAL"
  },
  {
    "name": "tech_clusterer",
    "version": 17,
    "current_stage": "None",
    "status": "READY",
    "run_id": "39a7f4015b794c068c78b224f96223d2",
    "created_at_utc": "2026-05-12T14:37:43.862+00:00",
    "last_updated_at_utc": "2026-05-12T14:37:43.862+00:00",
    "artifact_status": "NOT_FOUND_EXTERNAL"
  },
  {
    "name": "tech_clusterer",
    "version": 18,
    "current_stage": "None",
    "status": "READY",
    "run_id": "421901030a40488d985ad605c60fa10b",
    "created_at_utc": "2026-05-13T15:24:33.185+00:00",
    "last_updated_at_utc": "2026-05-13T15:24:33.185+00:00",
    "artifact_status": "NOT_FOUND_EXTERNAL"
  },
  {
    "name": "tech_clusterer",
    "version": 19,
    "current_stage": "None",
    "status": "READY",
    "run_id": "c46665f103e248ee91d27049ee099da1",
    "created_at_utc": "2026-05-13T15:51:07.514+00:00",
    "last_updated_at_utc": "2026-05-13T15:51:07.514+00:00",
    "artifact_status": "NOT_FOUND_EXTERNAL"
  },
  {
    "name": "tech_clusterer",
    "version": 20,
    "current_stage": "None",
    "status": "READY",
    "run_id": "a3ed3f845bdc40a880df6a25375e7216",
    "created_at_utc": "2026-05-13T16:13:24.287+00:00",
    "last_updated_at_utc": "2026-05-13T16:13:24.287+00:00",
    "artifact_status": "NOT_FOUND_EXTERNAL"
  },
  {
    "name": "tech_clusterer",
    "version": 21,
    "current_stage": "None",
    "status": "READY",
    "run_id": "17f5ba0007b24ee484154643f35b2aef",
    "created_at_utc": "2026-07-18T04:49:25.809+00:00",
    "last_updated_at_utc": "2026-07-18T04:49:25.809+00:00",
    "artifact_status": "NOT_FOUND_EXTERNAL"
  }
]
```
