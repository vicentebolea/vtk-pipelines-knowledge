"""Fill in the runner of entries written before entries recorded it: one GitLab job lookup each, no LLM.

    PW_GITLAB_TOKEN=... .venv/bin/python scripts/backfill_runners.py
"""
import gitlab

from pipelines_watch import entries
from pipelines_watch.config import Settings

cfg = Settings()
gl = gitlab.Gitlab(cfg.gitlab_url, private_token=cfg.gitlab_token, retry_transient_errors=True)
done = 0
for e, _ in entries.load_all(cfg.knowledge_dir):
    if e.runner is not None:
        continue
    try:
        job = gl.projects.get(e.project, lazy=True).jobs.get(e.job_id)
    except gitlab.GitlabGetError as err:  # the job or its project may be gone
        print(f"{e.id}: {err}")
        continue
    entries.save(cfg.knowledge_dir, e.model_copy(update={"runner": (job.runner or {}).get("description", "")}))
    done += 1
    if done % 50 == 0:
        print(f"{done} entries filled")
print(f"{done} entries filled")
