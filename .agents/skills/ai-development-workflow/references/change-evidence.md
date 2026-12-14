# 変更とテストの証拠

- **保守対象の仕様が薄い**：安全な隔離環境で、公開の入口から読み取れる挙動を、代表ケースで変更前に記録する。守る契約・今回直す不具合・未判断の現状を分ける。偶然の並び順や不具合込みの全出力を無批判に固定しない。
- **先に構造を変えると本変更が安全になる**：最低限の準備を挙動を変えない差分にし、同じ確認が通ることを見てから機能を変える。目的と無関係な広いリファクタリングを抱き合わせない。
- **壊れやすい境界**：再現性を保てるなら、対象の実依存に近い環境を使う。コストや副作用が重いなら隔離された小さい実装、保守された fake、契約テストへ落とし、現物と違う点を明記する。たとえば SQLite のテストだけでは本番 PostgreSQL の制約や競合を確認したことにならない。
- **たまにしか落ちない**：失敗ログ・条件を残し、時刻・スケジュール・乱数・共有データ・ネットワークを一つずつ切り分ける。時間が原因なら固定時計や条件の待機を使い、固定の待ち時間を伸ばして隠さない。原因未解明のリトライ成功を合格としない。
- **修正後の期待値に独立した根拠が要る**：合意済みの例や契約を使い、修正前に記録した出力は「そのとき観察したこと」と明示する。仕様が不明なときは、差が判断を変える一例を質問にする。

- **共有される状態に触れる**：対象処理の出力だけでなく、別の画面や呼び出し元から同じデータを見たときの副作用を確認する。例えば最小値の取得のために共有配列をその場で並べ替えない。変更の所有権が明確なら不要なコピーを増やさない。
- **巨大な入力で正解全体を計算できない**：手計算できる小例で基準点を確保し、実入力では仕様が保証する不変条件や入力を変えたときの関係を検証する（例：順序に依存しない集計なら、同じ項目を並べ替えても集計値は同じ）。両方とも同じ誤実装で通り得る関係だけを合格根拠にしない。

### 複数の検証方法を別々の用途で使う

- 期待が合意済みなら、正しい出力が分かる小例で合否を決める。旧版との差分は調査の索引。旧版と新版が一致しても、同じ欠陥を持つ可能性がある。[McKeeman: Differential Testing for Software](https://www.cs.tufts.edu/comp/150FP/archive/bill-mckeeman/DifferentailTesting.pdf)
- 期待値を全件計算できないなら、正解が分かる少数の例と、入力変換の前後で仕様上成り立つ関係を組み合わせる。欠測を無視する平均であれば「欠測を1件足しても平均は同じ」が使える。並べ替えで不変なだけでは、欠測をゼロとして数える誤りは見えない。[Chenら: Metamorphic testing on PDE programs](https://hub.hku.hk/handle/10722/48440)
- テストの効きを調べるときは、今回触った箇所の、仕様を壊す具体的な誤りを少数だけ想定する。たとえば「境界を1つずらす」「正常と欠測をまとめる」。全体に変異テストを入れる理由にはしない。[Petrovicら: Practical Mutation Testing at Scale](https://research.google/pubs/practical-mutation-testing-at-scale-a-view-from-google/)

履歴や順序に依存する機能では、見た目が同じ状態へ至る別の操作列から、同じ次操作を試す。初期画面と「編集後に元に戻した画面」は同じに見えても、やり直しの結果は異なり得る。短い列で違いを出せるなら、全順序の生成は不要。[John Hughes: Experiences with QuickCheck](https://www.cs.tufts.edu/~nr/cs257/archive/john-hughes/quviq-testing.pdf)

## 原典

- [Michael Feathers: Testing Effectively With Legacy Code](https://www.informit.com/articles/article.aspx?p=359417) は [Working Effectively with Legacy Code](https://www.informit.com/store/working-effectively-with-legacy-code-9780132931755) の公開章。変更を観測しやすくする入り口。
- [Martin Fowler: An example of preparatory refactoring](https://martinfowler.com/articles/preparatory-refactoring-example.html)：先行整理と挙動変更の分離。
- [Software Engineering at Google: Testing Overview](https://abseil.io/resources/swe-book/html/ch11.html)、[Test Doubles](https://abseil.io/resources/swe-book/html/ch13.html)：再現性と実依存への近さのバランス。[Martin Fowler: Eradicating Non-Determinism in Tests](https://martinfowler.com/articles/nonDeterminism.html) は揺れるテストの切り分け。
- [Pact: Contract testing](https://docs.pact.io/)：利用側と提供側の境界を検証する一例。導入を必須とせず、実運用全体のテストと取り違えない。
- [仙塲大也『良いコード／悪いコードで学ぶ設計入門』改訂新版](https://gihyo.jp/book/2025/978-4-297-14622-1)：出版社の目次で、変更の影響範囲とDRYの誤用を確認。似たコードをまとめるかは、既存の設計判断基準で扱う。
