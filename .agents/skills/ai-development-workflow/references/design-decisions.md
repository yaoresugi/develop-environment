# 設計判断：候補を変える制約だけ調べる

既存の決定を優先する。ここにある項目を全て確認するのではなく、答えによって実装の選択が変わるものだけ使う。

| 使う場面 | 決める・試すこと | やらないこと |
|---|---|---|
| 「速い」「復旧できる」「使いやすい」で候補が分かれる | 利用者・環境・意図した操作・結果を一例で示し、尺度と判定方法を利用者と決める。性能ならデータ量・実測環境も合わせる | 現状の計測なしに目標を決める。全機能に数値目標を要求する |
| 新しく複数の層や製品をつなぐ | 代表的な操作一つを実際の入口から通し、最大の不確実性を検証する。デモ用の仮配線と結果を区別する | モックだけのUIを見て保存や通信の実現性を確定する |
| 新しい薄いラッパーを考えている | 呼び出し側から消える判断や変わりやすい情報を一つ述べる。説明できなければ既存の境界で始める | 関数を移すだけで利用側が依然すべての分岐を知る構造 |
| API・保存形式・CLI出力が変わる | 実際に誰が何に依存するか確認する。バージョン番号だけでは互換性の証拠にせず、旧クライアントの代表ケースを残す | 非公開と呼んで既知の利用側を無視する。既に採用していないSemVerを強制する |
| 構造や重要な品質が変わり、戻しにくい | 既存の設計メモや Issue に、前提・比較案・選択・残る不利・見直し条件を手短に残す。提案なら提案と書く | 小修正に独立したADRを作る、重複文書を増やす |
| 作業がレイヤーごとに割れそう | 利用者が得る結果を一つずつ区切る。先行する共有部品が必要なら、その成果と確認手段を決めてから並行着手する | 一連の挙動がどの Issue でも検証されない切り方 |

並行実装がある場合は、出発点・担当ごとの編集範囲・統合担当を明示する。共有型・生成物・ロックファイルを同時に更新するなら所有者を一人にする。別ブランチや worktree でもテスト用DBや外部サービスが隔離されるとは限らない。各差分が通っても、統合後の接合部で一つ代表操作を通す。

### エラーを減らすか、区別するか

たとえば「作者名が未入力でも開ける」は正常な入力範囲の設計。「ファイルを読めなかった」を同じ空欄にするのは、原因や再試行の価値が消えるので別の選択。呼び出し側が事前条件を確実に守れる内部処理なら、その条件を契約として一か所で表す。外部入力・I/Oなど、呼び出し側が結果を保証できない場所で失敗を正常値に置き換えない。Ousterhoutの [Error Handling](https://web.stanford.edu/~ouster/cgi-bin/cs190-spring15/lecture.php?topic=errorHandling) と Meyerの [Applying Design by Contract](https://se.inf.ethz.ch/~meyer/publications/computer/contract.pdf) を比較した適用で、独自の例。

### 曖昧さを残してよいとき

「同点の順は任せる」と「同点の順がまだ決まっていない」を区別する。前者は許される範囲を明示し、一つの並びを唯一の合格結果にしない。後者は違いが利用者に影響するときだけ確認する。NASAの [How to Write a Good Requirement](https://www.nasa.gov/reference/appendix-c-how-to-write-a-good-requirement/) と Gervasiらの [Ambiguity in Requirements Engineering](https://arpi.unipi.it/bitstream/11568/1029138/1/Ambiguity_in_RE.pdf) を比較した使い分け。大規模案件の正式な管理手順は既存運用が求める場合だけ。

### 並行に成功しても守れるか

たとえば残り一席を、管理画面と予約画面がどちらも「空きあり」と読む。単独検証では両方が正しくても同時に確定すると過予約になる。守る条件と書込経路を列挙し、競合する二操作の確定・片方の拒否や再確認を試験にする。「トランザクション」の語だけで保証せず、その隔離・制約・確定点で予約数を守れるか見る。反例のない軽い処理に新たな調整機構を増やさない。Bailisら [Coordination Avoidance in Database Systems、§4.3–5](https://www.vldb.org/pvldb/vol8/p185-bailis.pdf#page=6) の適用。不変条件や操作が未確定なら、調整不要と断定しない。

## 原典と参照の範囲

- [IEEE Computer Society: SWEBOK](https://ieeecs-media.computer.org/media/education/swebok/swebok-v4.pdf)：要件・設計・保守・運用の調査範囲を整理する目次として利用。全工程を毎回実行する根拠ではない。
- [CMU SEI: Architecture Tradeoff Analysis Method](https://www.sei.cmu.edu/library/steps-in-an-architecture-tradeoff-analysis-method-quality-attribute-models-and-analysis/)：異なる品質のトレードオフを評価。[W3C: キーボード操作](https://www.w3.org/WAI/WCAG22/Understanding/keyboard) と [フォーカス表示](https://www.w3.org/WAI/WCAG22/Understanding/focus-visible) はWeb UI時のみ。2項目の確認だけで規格準拠とは言わない。
- [John Ousterhout: A Philosophy of Software Design](https://web.stanford.edu/~ouster/cgi-bin/book.php) および著者の [Stanford講義ノート Modular Design](https://web.stanford.edu/~ouster/cgi-bin/cs190-spring16/lecture.php?topic=modularDesign)：利用側に複雑さが漏れていないか。教科書の目次・公開講義を参照。
- [Andrew Hunt・David Thomas: The Pragmatic Programmer](https://pragprog.com/titles/tpp20/the-pragmatic-programmer-20th-anniversary-edition/)：出版社の公開目次でトレーサー・バレットの論点を確認。最小経路で前提を試す手順はこのスキルへの応用。
- [Microsoft Azure Well-Architected: ADR](https://learn.microsoft.com/en-us/azure/well-architected/architect-role/architecture-decision-record) と [Semantic Versioning](https://semver.org/spec/v2.0.0.html)：決定の理由と公開契約。
- [DORA: Working in small batches](https://dora.dev/capabilities/working-in-small-batches/)：独立に確認でき、結果を早く確かめられる単位。[Git: worktree](https://git-scm.com/docs/git-worktree) と [Martin Fowler: Continuous Integration](https://martinfowler.com/articles/continuousIntegration.html) は分担・結合時の判断に使う。
- [Gojko Adzic: Specification by Example 公開第2章](https://manning-content.s3.amazonaws.com/download/d/5a22dfb-908c-408d-aaa1-46873b6b18c9/adzic_ch02.pdf#page=7) と [Ryan Singer: Shape Up](https://basecamp.com/shapeup/1.2-chapter-03)：依頼された手段と解くべき失敗を分ける。期限が動かないなら、合格水準を黙って下げず、今回の範囲を縮める選択肢を示す。
