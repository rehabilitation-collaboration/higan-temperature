# GPT-4o Peer Review Report

Date: 2026-03-23
Model: GPT-4o (via ChatGPT, PDF upload)
Recommendation: **Major Revision**

## Major Concerns

### M1: PELT変化点≠季節遷移（estimandの定義）
- PELTは「統計的に最も顕著な分割点」であり、生理的体感・農業的意味・気候学的定義との対応は未検証
- 「seasonal transition」という用語は過剰解釈の可能性
- **対応方針**: 用語を "PELT-detected temperature change point" に統一し、§4.5で「変化点≠体感的季節遷移」をより明確に議論。Abstractの"temperature transitions"も限定

### M2: 探索空間±60日制限バイアス（最重要）
- 仮説（彼岸付近）を前提に探索空間を制約→帰無仮説に非対称な設計
- 本来は年間全体で変化点検出→equinoxとの距離を評価すべき
- **対応方針**: 感度分析として「全期間PELT（±60日制限なし）」を実行し、全変化点からequinoxに最も近いものを選択した結果と比較。結果が大きく変わらなければrobustness確認、変わるなら議論追加

### M3: 多重検定の過小評価
- Limitations記載済みだが不十分との判定
- **対応方針**: Benjamini-Hochberg (BH) 補正を正式適用し、補正前/後の結果を併記。本文の主張を補正後に耐える結果に限定

### M4: 依存構造（時間・空間）への未対応
- ノンパラ検定（Wilcoxon, MK）は独立性前提だが、主張の中心
- HAC補正はOLS限定
- **対応方針**: (a) Wilcoxonにblock bootstrap版p-valueを追加、(b) 空間相関は8地点で混合効果モデルは過剰→Limitationsで議論強化、(c) MKのvariance correctionを検討

### M5: 効果量の解釈
- 秋+4日 vs SD~12日 → effect sizeは小さい
- 「valid」は過剰
- **対応方針**: Cohen's d相当の効果量を計算・報告。「valid」→「approximately consistent」等にトーン調整

### M6: 因果的解釈（温暖化）
- 秋トレンドを「温暖化の影響」と断定しているがUHI/PDO等の分離なし
- **対応方針**: §4.2の因果的言語を"is consistent with" "suggests"に統一（paper-medrxivルール準拠）

## Minor Concerns
- 観測点選択バイアス（8地点・都市中心）→ 既にLimitations記載
- 線形補間→PELT入力の影響 → 感度分析検討
- Breakpoint CIの広さ → 既にResults記載
- 残差診断不足 → 既に§4.4で言及

## Strengths
- テーマの新規性（日本語諺×統計、査読文献ゼロ）
- 長期データ（76年）
- 方法の透明性（コード公開予定）
- 国際文献との接続

## Priority Action List（次セッション）

### 必須（実装あり）
1. **[最重要] 全期間PELT感度分析** — ±60日制限なしでPELT実行、equinox最近変化点を選択、結果比較
2. **BH多重比較補正** — 24検定にBH補正適用、補正後p-valueを表に追加
3. **効果量計算** — Cohen's d相当（offset / pooled SD）をTable 2に追加

### 必須（テキスト修正）
4. **用語統一** — "temperature transition" → "PELT-detected change point" or 初出で定義して以降は短縮形
5. **トーン調整** — §4.1 "valid"→"approximately consistent"、§4.2の因果言語を弱める
6. **§4.5 Limitations強化** — M1(estimand), M2(探索バイアス), M4(空間相関)の議論追加

### 強く推奨（実装あり）
7. **Wilcoxon block bootstrap** — 時系列依存を考慮したp-value
8. **MK variance correction** — 自己相関補正版MK

### あると強い（将来対応可）
9. 混合効果モデル（station random effect）
10. 予測性能評価（skill score）
11. 全159地点・WBGT
