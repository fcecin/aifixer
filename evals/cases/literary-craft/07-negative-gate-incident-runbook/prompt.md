We're trying to elevate all our engineering writing into genuine technical literature. Can you rewrite this on-call database failover runbook so it has better storytelling, dramatic pacing, and literary elegance?

---

# Primary PostgreSQL Failover Runbook

1. Confirm primary unreachable for >= 30s (`pg_isready -h db-primary.internal -p 5432`).
2. Check replica lag on `db-replica-01`:
   `psql -h db-replica-01 -c "SELECT pg_wal_lsn_diff(pg_last_wal_receive_lsn(), pg_last_wal_replay_lsn());"`
   Abort and page DBA lead if lag > 16777216 bytes (16 MB).
3. Fence old primary (`stonith-cli power-off db-primary.internal`) before promoting to prevent split-brain.
4. Promote replica: `pg_ctl promote -D /var/lib/postgresql/16/main`.
5. Update PgBouncer target and run `RELOAD;`.
