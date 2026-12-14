# データ・並行処理・運用

## 不変条件：別々の処理は成功なのに組み合わせると壊れる
- **原理**：同じデータを複数の入口から更新するなら、全入口で守る制約をデータの所有者に寄せる。単一行の型や一意性と、複数行にまたがる業務制約は手段が異なる。
- **例**：利用者と譜面の組の重複は UNIQUE で防げる。残数1の最後の枠を二人が見る場合は、一件ずつの事前チェックだけでなく条件付き更新の成功件数、ロック、または正しい隔離水準と再試行を検討する。
- **限界**：分離レベルはDBごとに異なる。複数行の条件に単純な CHECK を流用しない。隔離レベルを上げても、既に出した外部通知はロールバックされない。
- **出典**：[PostgreSQL, Constraints](https://www.postgresql.org/docs/current/ddl-constraints.html)、[Transaction Isolation](https://www.postgresql.org/docs/current/transaction-iso.html)。

## 並行変更：新しいコードで読めるのに、旧版が保存し直すと消える
- **原理**：保存形式・APIの破壊的変更を、追加→移行→撤去に分ける。共存期間には読みだけでなく書き戻しと、停止前に受け付けた遅延ジョブも互換性の対象になる。
- **例**：旧クライアントが譜面JSON全体を書き戻して未知項目を落とす場合、サーバー側の部分更新や別管理を検討する。旧版を止めても処理待ちの旧形式書込が残るなら、その完了や排除を確認してから切り替える。
- **限界**：版が一つで全書込を止められるローカルツールなら、バックアップを残した停止移行の方が単純な場合もある。二重書きには不一致時の正解が別に必要。
- **出典**：[Fowler, Parallel Change](https://martinfowler.com/bliki/ParallelChange.html)、[AWS, Ensuring rollback safety during deployments](https://aws.amazon.com/builders-library/ensuring-rollback-safety-during-deployments/)。

## 冪等性：タイムアウトすると二重登録が怖い
- **原理**：タイムアウトは相手が書かなかったという証拠ではない。再送を許すなら、内容ではなく操作意図を識別し、同じ操作を一回の効果に収束させる。
- **例**：同じ譜面を二度アップロードする意図と、一回の送信の再試行を区別する。利用者と操作IDを組にし、記録と書き込みは同一の原子的範囲に置く。期限切れと同じIDで別内容の場合の扱いを決める。
- **限界**：無期限の exactly-once 保証ではない。外部の結果を照会も重複排除もできない場合、未確定の扱い・後追い確認が必要。
- **出典**：[AWS, Making retries safe with idempotent APIs](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/)。

## 観測と負荷：平均は平気なのに一部の利用者だけ待たされる
- **原理**：外から見た成功・遅さと、内側の原因候補は別。平均だけでなく遅い側の分布、件数、飽和点を見る。成功リクエストだけの時間では、処理待ちやタイムアウトが隠れる。
- **例**：エクスポートは「受付してからファイルが取得できるまで」と失敗率を測る。原因調査では待ち行列長やDB時間を分ける。受付APIの応答が速いだけでは完了時間の改善としない。
- **限界**：件数が少ない個人ツールでは精密な p99 に意味を持たせづらい。代表入力を揃えて複数回測り、差が誤差かを区別するだけでも役立つ。
- **出典**：[Google SRE, Monitoring Distributed Systems](https://sre.google/sre-book/monitoring-distributed-systems/)。

## 移行チェックポイント：再開は成功したのに一部の行が欠ける
- **原理**：データ反映と進捗記録が別々なら、進捗先行で取りこぼし、反映先行で二重適用が起こり得る。同時コミットできない境界では再送を前提に重複を抑える。
- **例**：移行バッチの再開位置と書き込みを同じDBトランザクションで確定する。別サービスに配る場合は、安定したイベントIDや版を使って再送時に無害化し、最後に件数だけでなく値と削除を照合する。
- **限界**：書込と進捗を同時に確定しても、古いスナップショットで新しい値を上書きする問題は別。移行中も更新があるなら、正本と版の向きを別途扱う。
- **出典**：[PostgreSQL, Logical Decoding Concepts](https://www.postgresql.org/docs/current/logicaldecoding-explanation.html#LOGICALDECODING-REPLICATION-SLOTS)（再送）、[gh-ost, Resume](https://github.com/github/gh-ost/blob/master/doc/resume.md#example)（製品固有の再開の限界）。
