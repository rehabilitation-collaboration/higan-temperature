# Review Report: Atsusa samusa mo higan made — Statistical validation of a Japanese weather proverb

Date: 2026-03-22
System: Asura(Sonnet×3) + Monju(Opus×1)

---

## Critical Findings (P1)

なし。阿修羅Agent3がC-03（IRB承認番号なし）をP1評価したが、文殊がREJECT — 公開気象データの分析にIRB承認は不要であり、法的根拠を正しく引用済み。

## Important Findings (P2)

| # | ID | Issue | Source | Action Required |
|---|-----|-------|--------|----------------|
| 1 | D-07 / A-22 | Chen et al. (2025)引用の正確性に疑義。「15.9% of China」が原著で確認できず（21.6%の可能性）。「polynomial curves」もleast-square fittingの可能性。§4.4の「no p-values anywhere」も要確認 | Monju-independent | Chen et al.原著を精読し、数値・手法記述を修正 |
| 2 | C-14 | GitHub URLが2箇所でプレースホルダー「[GitHub repository URL]」のまま | Asura(3/3) | 投稿前に実URLに置換 |
| 3 | B-08 | 多重比較補正なし。Wilcoxon×8 + MK×16 = 24検定で補正なし・省略理由もなし。Bonferroni補正でSapporo(p=0.037)等が非有意に | Asura(3/3) | Limitationsに多重比較補正を適用しなかった理由を記述（各局を独立研究単位と見なすアプローチ等） |
| 4 | A-13 | Missing data処理の記述に混乱。§2.1「longer gaps left as missing」vs §2.3「all remaining missing filled by interpolation」。2段階処理が読者に伝わらない | Asura(2/3) | §2.1と§2.3の2段階処理を明確化（例：「§2.1の前処理後に残った欠損は§2.3でPELT適用前に補間」と明記） |
| 5 | B-24 | HAC感度分析がnarrative形式のみ。有意4局のautumnのみ記述、非有意局やspringのHAC結果なし | Asura(3/3) | 少なくともsignificant findingsのOLS vs HAC比較を表形式で提示 |
| 6 | A-05 | Station選択基準が「latitudinal rangeをスパン」のみ。159局からの選定理由が不明確 | Asura(3/3) | 選定基準（県庁所在地、長期観測記録、地域代表性等）を§2.1に追記 |
| 7 | E-04 | Supplementary Table S1が参照されているが本文に存在しない | Asura(3/3) | Supplementary fileを作成するか、本文Table 3に全8局分を掲載 |
| 8 | A-12 | Sample size justificationなし。8局×76年の統計的根拠なし | Asura(3/3) | 探索的研究として、1950年開始の根拠（JMA全局の完全記録開始等）を§2.1に追記 |

## Minor Findings (P3)

| # | ID | Issue | Source | Action Required |
|---|-----|-------|--------|----------------|
| 1 | B-30 | Table 6に1980-1999の中間期データが欠落（Methodsで3期定義したのに2期のみ表示） | Asura(2/3) | 中間期を追加するか、省略理由を注記 |
| 2 | E-03 | AbstractでIQRが未展開（Interquartile Range） | Asura(3/3), Monju partial | Abstractで初出時に展開 |
| 3 | B-15 | Table 4にWilcoxon検定のn（対応ペア数）が未記載 | Asura(1/3) | n列を追加（全局76） |
| 4 | B-03 | Segmented regressionの残差診断（正規性、等分散性）が未報告 | Asura(2/3), Monju partial | 残差診断の結果を簡潔に記述、またはLimitationsで言及 |
| 5 | B-19 | PELTのモデル適合度指標が未報告（R²はsegmented regressionのみ） | Asura(3/3) | PELTの性質上R²は不適切だが、BIC値等の報告を検討 |
| 6 | B-14 | 各局の有効n（station-season別）が明示されていない。PELT検出失敗年の割合も不明 | Asura(3/3), Monju partial | Table 2またはMethodsにPELT検出率を追記 |
| 7 | B-06 | α=0.05がMann-Kendall（§2.5）のみに明示。Wilcoxon等の閾値はResults(§3.3)で暗黙的 | Asura(3/3) | §2.5でα=0.05を「全検定に適用」と明記、またはMethodsの冒頭で宣言 |
| 8 | D-06 | Thermal lagに関する気象学文献の引用が不足（Trenberth 1983等） | Monju-independent | 気候科学側の古典的参照の追加を検討 |
| 9 | E-06 | EarthArXiv投稿想定だがmedRxivテンプレート使用（害はないが不統一） | Monju-independent | EarthArXivの要件を確認し、不要セクションがあれば調整 |
| 10 | B-25 | HAC p-value範囲（0.001-0.009）が表形式で提示されておらず検証不能 | Monju-independent | P2 #5（B-24）の対応で解消 |

## Rejected by Monju

| # | Asura Finding | Rejection Reason |
|---|--------------|-----------------|
| 1 | A-16: Era comparison（§3.5）が事後分析だがexploratoryとラベルされていない (3/3) | §2.5（Methods）で事前に定義済み。結果は統計検定なし（記述統計のみ）であり、exploratoryラベル不要 |
| 2 | B-04: BIC penalty「2×log n」が非標準 (3/3) | rupturesライブラリの標準BIC penalty。Killick et al. (2012)で引用済み。非標準ではない |
| 3 | C-02: IRB免除が自己判断 (2/3) | 公開気象データの統計分析にIRB不要。日本の倫理指針条文を正しく引用しており、法的根拠に基づく免除 |
| 4 | C-03: IRB承認番号なし (3/3) | IRBに申請していないので承認番号は存在しない。公開気象データにIRB不要。P1評価は不当 |
| 5 | C-01: Helsinki宣言の「where applicable」が曖昧 (1/3) | 気象データ分析にヘルシンキ宣言は直接適用されない。「where applicable」は正確で誠実な限定 |
| 6 | C-10: ICMJE COIフォーム完了の明記なし (1/3) | フォーム完了は投稿プロセスの一部。本文への記載不要。EarthArXivにはICMJEフォーム不要 |
| 7 | C-12: 機関のin-kind支援への言及なし (1/3) | 公開データ＋AIツール使用の個人研究。in-kind支援がなければ言及しないのが正しい |
| 8 | E-01: Python 3.14はpre-release版 (1/3) | Python 3.14.0は2025年10月7日にリリース済み安定版。2026年3月現在3.14.3が最新 |

## Review Statistics

- Asura: 49 items × 3 agents
  - Agent 1: 17 findings (P1:0, P2:7, P3:10)
  - Agent 2: 18 findings (P1:0, P2:12, P3:5, note: Python 3.14 flag)
  - Agent 3: 19 findings (P1:1, P2:9, P3:8, note: C-03をP1と評価)
  - After 2/3 filter: 18 unique findings
- Monju verification: ACCEPT 11 / Partial ACCEPT 4 / REJECT 7
- Monju independent: 4 findings (P2:1, P3:3)
- Pre-processing: not run (statcheck/CrossRef未実施)

## Priority Action List (投稿前)

1. **Chen et al. (2025)原著を精読** — 15.9%の数値、polynomial curvesの記述を確認・修正（ハルシネーションの可能性あり）
2. **GitHub URLプレースホルダーを置換**（§2.7 + Data availability）
3. **多重比較補正の議論をLimitationsに追加**
4. **Missing data処理（§2.1/§2.3）の記述を明確化**
5. **HAC結果の比較表を追加**（OLS vs HAC、少なくともsignificant findings）
6. **Station選択基準を§2.1に追記**
7. **Supplementary Table S1の作成**（または本文Table 3を全8局に拡張）
8. **Table 6に1980-1999中間期を追加**（または省略理由を注記）
9. **AbstractでIQRを展開、Table 4にnを追加**
