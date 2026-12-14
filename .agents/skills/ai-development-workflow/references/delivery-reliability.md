# 実運用への引き渡し

開発・検証の合意は公開・外部操作の許可とは別。配布や本番変更を頼まれていない場合は、該当する手順案を渡すだけ。単純なローカル変更は、この資料自体が不要。

## 外部書込を再試行するとき

応答を失ったときは、相手側で既に実行された可能性を考える。同じ利用者の同じ操作を識別でき、相手に重複排除か状態照会がある場合だけ、再試行できる失敗・期限・回数・担当する層を決める。重複排除に頼るなら、キーが誰の操作に効くか、有効期限、同じキーで内容が変わったときの扱いを実サービスの契約で確認する。SDKの内蔵再試行を確認して重ねない。「実行済みだが返答なし」の試験では、再送しても書込が一回分であることか、未確認として停止することを確かめる。

## データや利用者がいる版を切り替えるとき

- 旧版と新版が共存するなら、旧版が読めることだけでなく、旧版で書き直した結果も確かめる。表・ファイル単位のバックアップ、復旧手順や別途必要なデータ回復を区別する。コードだけ戻してよいとみなさない。旧形式の削除は、旧版の読込・書込が止まり、データを照合し、旧版に戻せる期間が終わってから。利用者を5%に絞れても共有DBを壊す変更は全員に波及する。
- 利用者への影響が大きく、機能を絞って公開できるなら、少数から始めて段階的に広げる。その版の失敗率や完了率を比較対象と分け、観測時間と中止・続行の基準を配布前に決める。観測データが足りない場合は自動で次の段階へ進めない。データ破損を観測したら観測期間の終わりを待たず止める。
- 一時フラグを使うなら、初期値、誰が切り替えるか、ON/OFFで確認する挙動、削除条件と削除後の既定値を先に書く。常設権限と一時リリースフラグを混同しない。

## 問題が起きた後

再発防止が必要なら、時刻・観測事実と推測を分け、今回なぜ気づけなかったかを記録する。「気をつける」で終えず、次に同じことが起きたら止まる・検知できる小さい対策と確認方法を残す。小さな修正に障害報告書を要求しない。

## 引き継いだ証拠の対象を確かめる

同じコミット名でも未コミット差分、実行環境、実際に配布するビルドが異なることがある。CIの緑と必要なケースの実行を同一視せず、特に条件付きジョブのスキップを確かめる。差が結果を変えうる確認だけを再実行する。[Google SRE: Release Engineering / Testing](https://sre.google/sre-book/release-engineering/#testing)・[GitHub: Required status checks](https://docs.github.com/en/pull-requests/how-tos/merge-and-close-pull-requests/troubleshooting-required-status-checks)

受付と完了が別の処理では、受付レスポンスや処理件数だけで完了と言わない。対象IDと結果をつなぐ。受付がA/B、完了イベントがA/Aなら、件数が同じでもBが未確認。故意に複数出力・無出力を許す場合は、合意した対応関係で照合する。[HTTP Semantics: 202 Accepted](https://www.rfc-editor.org/rfc/rfc9110.html#section-15.3.3)・[Google SRE: Data Processing / Completeness](https://sre.google/workbook/data-processing/#completeness)

新旧ファイル形式の共存を検証するときは、新版で作成し、旧版で無関係な項目だけを編集・保存し、新版で再読込する。未知の値を保ったことと、意味を理解できることは別。旧版が値を解釈して計算する必要があるなら、安全な既定値だと確認できない限り処理を止める。Protobufの [Retaining Unknown Fields](https://protobuf.dev/programming-guides/editions/#retaining-unknown-fields) は、バイナリで保持されてもJSON変換や項目のコピーで落ちる具体例で、他形式への保証ではない。

## 原典

- [AWS Builders' Library: Making retries safe with idempotent APIs](https://d1.awsstatic.com/builderslibrary/pdfs/making-retries-safe-with-idempotent-apis-malcolm-featonby.pdf#page=7) と [AWS Well-Architected: Control and limit retry calls](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel05-bp03.html)：応答喪失、重複、リトライ増幅。
- [DORA: Database change management](https://dora.dev/capabilities/database-change-management/)：マイグレーションをアプリと同様に管理する。[Martin Fowler: Parallel Change](https://martinfowler.com/bliki/ParallelChange.html) は移行順序の選択肢。
- [Google SRE Workbook: Canarying Releases](https://sre.google/workbook/canarying-releases/) と [Pete Hodgson: Feature Toggles](https://martinfowler.com/articles/feature-toggles.html)：小範囲での比較とフラグの寿命。
- [Google SRE Workbook: Postmortem Culture](https://sre.google/workbook/postmortem-culture/)：観測・原因・実行できる再発防止。
