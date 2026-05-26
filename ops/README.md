# Operations Runbook

This runbook covers basic operation for universityAI RAG.

## Start Services

```bash
docker compose up -d
```

## Check Chroma and RAG Health

```bash
python3 scripts/health_check.py
```

## Backup Local Vector Data

```bash
bash scripts/backup_chroma.sh
```

## Restore Local Vector Data

```bash
bash scripts/restore_chroma.sh /path/to/backup-folder
```

## Key Signals

- `avg_retrieve_ms`
- `no_context_rate`
- `retrieve_calls`
- `ingest_calls`

If `no_context_rate` is high, review chunking, source quality, and retrieval threshold.
