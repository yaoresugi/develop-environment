# コードレビュー：変更が何を壊すかを見る

レビュー対象は差分だけでも、影響範囲は差分の行に収まらない。一次資料から拾った判断材料と独自の例。実行順・権限・修正回数はこの資料ではなく、[検証とレビューへの引き渡し](../../verify-and-handoff/SKILL.md) と専用スキルを参照。

| 症状 | 見る観点 |
|---|---|
| 呼び出し元が差分に載っていない | 契約、公開入口、落ちる条件 |
| テストが緑だが変更の正しさが怪しい | 期待値の根拠、反例、模擬した境界 |
| 旧版・遅延処理・別の書き手がいる | 互換性、時系列、状態の所有権 |
| 指摘が多い、何から直すか決まらない | 影響、再現条件、修正優先、未確認の区別 |

## 契約と呼び出し元：変更箇所の単体テストだけは緑
- **原理**：変更されたインターフェースの意味を、実際の呼び出し側に一つ戻って追う。入力形式が同じでも、空・失敗・並び順・副作用の意味が変わることがある。
- **例**：検索エラーを空配列へ変えると、呼び出し元が「一致なし」と判断して既存の表示を消す。成功0件と失敗を、利用者が目にする画面で区別できるかが指摘の根拠。
- **限界**：公開されていない内部状態や意図された変更まで固定しない。仕様が不明なら、差分で観測した事実と望ましい挙動を分ける。
- **出典**：[Google, What to look for in a code review](https://google.github.io/eng-practices/review/reviewer/looking-for.html)。

## テストの検出力：新旧とも緑になる回帰テスト
- **原理**：テストの有無ではなく、誤った実装なら落ちるかを見る。実装から切り出した計算をそのまま期待値にすると、同じ誤りを共有し得る。
- **例**：10件までは許可する修正で、11件を拒否するだけのテストは全件拒否版を通す。10件が成功するテストを加えると過修正を検出する。他の出力まで固定すると正しい別実装を弾くので、契約だけを見る。
- **限界**：意図的な破壊テストをすべての差分に要求するものではない。本番では試さず、仕様・小さな入力例・隔離実行のいずれで確認したか区別する。
- **出典**：[Google, Test Behaviors, Not Methods](https://testing.googleblog.com/2014/04/testing-on-toilet-test-behaviors-not.html)、[Google, What to look for in a code review](https://google.github.io/eng-practices/review/reviewer/looking-for.html)。

## 並行処理：個別の分岐は正しいが、順序を入れ替えると壊れる
- **原理**：同じデータに触る書き手と、更新の前後をまたいで成り立つべき条件に注目する。「Aが読む→Bが変更→Aが保存」というタイムラインが、単体テストで見落としやすい。
- **例**：残数1をAとBが同時に読み、両方が成功する。同じトランザクションという説明だけで済ませず、更新条件やロック・隔離レベルがその状況を防ぐことを確認する。
- **限界**：単独の書き手しかいない場合に分散ロックを勧めない。採用したDBと設定によって結論は変わる。
- **出典**：[PostgreSQL, Transaction Isolation](https://www.postgresql.org/docs/current/transaction-iso.html)（製品の挙動の例）。一般的な設計は[データ・並行処理・運用](knowledge-reliability.md)。

## 互換性と副作用：一見等価な書き換えが古い利用経路だけ壊す
- **原理**：表面的に同じ結果でも、途中の操作・契約が違えば呼び出し元への効果が違う。新旧の読み手・書き手と、それぞれが守る仕様を見る。
- **例**：SQLiteの `INSERT OR REPLACE` を UPDATE 相当とみなすと、UNIQUE/主キー競合時に旧行を削除してから挿入する挙動を見落とす。従属レコードや削除の副作用がある差分なら、同じIDの置換を試す価値がある。
- **限界**：現在の設定や対象テーブルでその副作用に到達しなければ、仮説のまま欠陥とは言わない。対象DBで確認できていなければ確認不足として扱う。
- **出典**：[SQLite, ON CONFLICT](https://www.sqlite.org/lang_conflict.html)、[Google AIP-134, PATCH and PUT](https://google.aip.dev/134#patch-and-put)（別の互換性事例）。

## 変更を分ける：大量の移動・整形で挙動の変化が埋もれる
- **原理**：一つの差分でレビューするのは一つの目的。同じ失敗を直すため不可分な差分は一緒でよいが、意味を持たない移動や整形は挙動変更と分けると反例を見つけやすい。
- **例**：設定の読み込み関数を移動したコミットと、既定値を変えるコミットを分ける。呼び出し元が変更後の既定値をどう使うか、読む対象が明確になる。
- **限界**：行数の閾値は品質指標ではない。インターフェースと全呼び出し先の同時変更など、分けると途中の各差分が壊れる場合はまとめる方がよい。
- **出典**：[Google, Small CLs](https://google.github.io/eng-practices/review/developer/small-cls.html)、[Sadowski et al., Modern Code Review: A Case Study at Google](https://research.google/pubs/modern-code-review-a-case-study-at-google/)（組織の実例。普遍的な上限ではない）。

## 指摘の書き方：不具合、設計の選択、検証不足が混ざる
- **原理**：具体的な指摘は「条件→実際→意図した結果→利用者やデータへの影響」がつながる。仕様を選ぶ必要がある話、検証できない話、好みの提案は、それぞれ欠陥と別。
- **例**：「保存処理が怪しい」より「旧ファイルにこの項目がないと、開く操作で初期化に失敗し譜面を開けない」。旧形式の対応要否が未合意なら、落ちる事実を示して対応を質問する。実機なしで音声遅延を測れないだけなら、確認すべき操作と合格条件を残す。
- **限界**：レビューで指摘がなかったことは、全環境で品質を保証しない。今回悪化しない既存問題や個人のスタイルは、変更を止める理由とは分ける。
- **出典**：[Google, The Standard of Code Review](https://google.github.io/eng-practices/review/reviewer/standard.html)、[Bacchelli & Bird, Expectations, Outcomes, and Challenges of Modern Code Review](https://www.microsoft.com/en-us/research/publication/expectations-outcomes-and-challenges-of-modern-code-review/)（レビューと変更理解の実証研究）。
