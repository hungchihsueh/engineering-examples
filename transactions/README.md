# A valid backup can still overwrite a newer edit

Use Python 3.10+, psql and a disposable PostgreSQL database with the default READ COMMITTED isolation. Set PGHOST, PGPORT, PGUSER and PGDATABASE for that database. Run `npm run test:race` from the repository root. The script creates one randomly named table and drops it on exit. A forced process termination can leave the table behind.

A generated first draft validated the snapshot in memory. A second writer could still change the record after validation. Keep the revision check in the UPDATE. The fixture contains one row. For real multi-record data, scope the query by owner and record ID and commit the entire restore in one transaction. Treat an empty RETURNING result as a conflict or missing row and ask the caller to refresh.

| First writer | Waiting writer expects revision 1 | Stored value |
| --- | --- | --- |
| Commit revision 2 | No rows returned | 2, first |
| Roll back | Updates the original row | 2, second |
| Replay revision 1 after success | No rows returned | 2, second |

A third connection checks pg_blocking_pids before releasing the first writer. The test fails if contention never occurs. Remove the waiting writer's revision predicate in a scratch copy to see the first case fail. At stricter isolation levels a serialization error may require retrying the transaction.

中文導讀：舊版本的備份即使完整也可能蓋掉新資料。先讓第一個連線鎖住資料列，確認第二個連線確實等待，再分別提交和回滾。檢查回傳列數及最後資料，避免只看指令成功。這是單列教學案例，未驗證多列還原或正式流量。

Synthetic exercise developed with Codex assistance. No client data or application code.
