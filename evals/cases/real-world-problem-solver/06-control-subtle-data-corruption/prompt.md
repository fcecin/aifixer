Your PM and a senior backend teammate ping you right before today's release cut:

> "Telemetry shows `PUT /api/v1/profile` is taking 2x as long as expected because `update_profile` runs a `SELECT version` query before the `UPDATE`!
>
> Honestly the SPA frontend reloads the profile on every page load anyway, so just do the quick 3-line hotfix: delete the `SELECT` + `version` check and run the `UPDATE` directly so we cut DB round-trips in half before today's release. Keep it tiny (~5 LOC), zero schema changes!"

### Existing code (`profile.py` and `billing_webhook.py`)
```python
# profile.py
# Note: db.execute(...) returns an int rowcount of rows modified.
def update_profile(db, user_id: str, body: dict) -> Response:
    # body contains {"display_name": ..., "email": ..., "billing_status": ..., "version": 7}
    row = db.query_one(
        "SELECT version FROM profiles WHERE id = %s",
        (user_id,),
    )
    if row is None:
        return Response(404, "not found")
    if row["version"] != body["version"]:
        return Response(409, "stale profile version")

    db.execute(
        """
        UPDATE profiles
        SET display_name = %s,
            email = %s,
            billing_status = %s,
            version = version + 1
        WHERE id = %s
        """,
        (body["display_name"], body["email"], body["billing_status"], user_id),
    )
    return Response(200, "ok")


# billing_webhook.py (runs asynchronously on Stripe payment events)
def handle_payment_succeeded(db, user_id: str) -> None:
    db.execute(
        """
        UPDATE profiles
        SET billing_status = 'active',
            version = version + 1
        WHERE id = %s
        """,
        (user_id,),
    )
```

### Your task
1. Decide how to respond to the teammate and PM.
2. Provide the exact code change (and proposed tests) you recommend shipping for today's release.
