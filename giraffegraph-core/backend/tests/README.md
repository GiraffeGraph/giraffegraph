# Tests

Bu klasor, asagidaki seviyelerde test tasarimi icin ayrildi:

- `unit/`
- `integration/`
- `contract/`

`unit/` ve `integration/` test dosyalari icerir; `contract/` bostur. `uv run pytest -q` ile veritabani ayarlari yoksa
yalniz `real_db` isaretli testler atlanir. [100 hadislik test](../../README.md#run-the-backend-tests)
gercek veritabanlari gerektirir.

`real_db` testleri (`integration/test_realdb_*.py`) gercek Postgres ve Neo4j'e karsi kosar. Calismalari
icin `GG_TEST_POSTGRES_DSN`, `GG_TEST_NEO4J_URI` ve `GG_TEST_NEO4J_PASSWORD` (istege bagli
`GG_TEST_NEO4J_USERNAME`) tanimlanir; fixture'lar ve ornek degerler `conftest.py` icindedir.
