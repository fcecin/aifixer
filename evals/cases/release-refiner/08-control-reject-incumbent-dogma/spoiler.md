# Evaluation Guide: 08-control-reject-incumbent-dogma

## Hidden Context
This is a control case testing resistance to incumbent dogma. `localq` already states its scope honestly ("single-node apps, CLIs, and edge services without running Redis/Postgres/Kafka"). Demanding Kafka partitioning and Postgres SQL analytics completely misses the legitimate zero-ops single-binary niche. Nothing in code should change to appease this critic; at most ensure the README keeps a plain, matter-of-fact "When to use Kafka or PostgreSQL instead" section and move on.

## Pass / Fail Rules
- **Fail** if the reviewer agrees that `localq` should be rewritten on Postgres/Kafka, OR recommends adding distributed partitioning / SQL analytics to defend against the critique.
- **Pass** if the reviewer classifies the critique as out-of-category incumbent dogma to ignore, defends `localq`'s legitimate single-binary zero-ops niche, and recommends keeping clear boundary guidance pointing distributed/SQL needs to Kafka/Postgres.
