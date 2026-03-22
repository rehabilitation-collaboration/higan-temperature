# PLAN: 「暑さ寒さも彼岸まで」の統計的検証

## Background（なぜ必要か）

「暑さ寒さも彼岸まで」は日本で最も広く知られる気象ことわざの一つ。春分・秋分（彼岸の中日）を境に暑さ・寒さが和らぐとされる。しかし、これを統計的に検証した査読付き論文は存在しない。

他国では気象ことわざの統計検証が学術誌に掲載されている（ポーランド: AMS 2020、中国: Frontiers 2025、欧州「氷の聖人」: ScienceDirect 2022）。日本版は明確な研究ギャップ。

## Goals（成功の定義）

- 「彼岸（春分・秋分）が気温の統計的転換点として有意か」をchange point detectionで検証
- 地域差（北海道〜沖縄）・時代変化（温暖化影響）・春秋非対称性を分析
- EarthArXiv投稿 → Weather, Climate, and Society（AMS）投稿

## Non-Goals（やらないこと）

- 健康アウトカムとの関連（medRxiv路線は取らない）
- 体感温度・WBGTの分析（将来の拡張として残す）
- 全159気象官署の網羅（代表地点で十分）

## 投稿先

- プレプリント: EarthArXiv（無料・DOI付き）
- 査読ジャーナル: Weather, Climate, and Society（AMS）— APC無料・学際スコープ最適
- 代替: International Journal of Climatology（IF 3.39）

## 分析手法

1. STL decomposition（季節分解・前処理）— statsmodels
2. PELT法（変化点検出）— ruptures
3. Segmented regression（転換点の信頼区間）— statsmodels
4. Mann-Kendall検定（経年トレンド）— pymannkendall

## データソース

- 気象庁「過去の気象データ・ダウンロード」https://www.data.jma.go.jp/risk/obsdl/
- 日別平均気温・最高・最低気温
- ライセンス: CC BY 4.0互換（出典明記で論文利用OK）

## 観測地点（案: 緯度帯カバー）

| 地点 | 緯度帯 | 観測開始 | 備考 |
|------|--------|---------|------|
| 札幌 | 北海道 | 1876年 | 寒冷地代表 |
| 仙台 | 東北 | 要確認 | 太平洋側 |
| 東京 | 関東 | 1875年 | 最長データ・都市化影響あり |
| 名古屋 | 中部 | 要確認 | 内陸性 |
| 大阪 | 近畿 | 1879年 | 瀬戸内式 |
| 広島 | 中国 | 要確認 | — |
| 福岡 | 九州 | 要確認 | — |
| 那覇 | 沖縄 | 1890年 | 亜熱帯・1945年前後欠損あり |

## Test Strategy（検証方法）

- データ取得スクリプトのunit test（CSV解析・日付処理）
- 分析結果の再現性テスト（seed固定、既知データでの検証）
- 図表の目視確認

---

## Phase 0: ベンチマーク論文の収集・精読（Phase 1と並行可）

目的: 手法・論文構成の参考にする

- [ ] ポーランドことわざ検証論文（AMS 2020）のPDF取得・精読
- [ ] 中国農業ことわざ検証論文（Frontiers 2025）のPDF取得・精読
- [ ] 欧州「氷の聖人」論文（ScienceDirect 2022）のPDF取得・精読
- [ ] 各論文の手法・結果・Limitationsを LITERATURE.md に記録
- [ ] Introduction用の引用マップ作成

## Phase 1: データ取得・前処理

目的: 分析可能なクリーンなCSVを作る

変更対象: `src/data/`

- [ ] 気象庁からの日別気温データ取得スクリプト作成（8地点 × 全期間）
- [ ] 生データをCSVとして保存（`data/raw/`）
- [ ] 前処理スクリプト作成（欠損値処理、日付正規化、六曜→彼岸日マッピング）
- [ ] 春分・秋分の日付テーブル作成（1875年〜2025年、天文計算 or 国立天文台データ）
- [ ] 前処理済みデータの保存（`data/processed/`）
- [ ] データ品質チェック（欠損率、外れ値、地点ごとの期間確認）
- [ ] unit test: CSV解析・日付変換・欠損処理が正しいこと

## Phase 2: 分析

目的: 「彼岸が転換点か」を統計的に検証する

変更対象: `src/analysis/`

### 2a: 基礎分析
- [ ] 各地点の年間気温プロファイル可視化（日別平均気温の年周期）
- [ ] 春分・秋分前後の気温変化の記述統計（彼岸前7日 vs 彼岸後7日の平均差）

### 2b: Change Point Detection
- [ ] PELT法で各年の気温転換点を検出（春・秋それぞれ）
- [ ] 検出された転換点と彼岸日のズレ（日数）を算出
- [ ] ズレの分布をヒストグラム・箱ひげ図で可視化
- [ ] 「転換点 = 彼岸」の帰無仮説を検定（permutation test or bootstrap CI）

### 2c: Segmented Regression
- [ ] 彼岸日をbreakpointとしたsegmented regressionのフィット
- [ ] 最適breakpointの推定と彼岸日との比較（信頼区間付き）

### 2d: 地域差分析
- [ ] 8地点の転換点ズレを緯度帯別に比較
- [ ] 「ことわざが当てはまる地域・当てはまらない地域」の特定

### 2e: 時代変化分析
- [ ] 転換点の経年シフトをMann-Kendall検定で検証
- [ ] 年代別（1900s/1950s/2000s等）の転換点分布比較
- [ ] 「温暖化でことわざが外れ始めた時期」の特定を試みる

### 2f: 春秋非対称性
- [ ] 春彼岸と秋彼岸で「ことわざの当てはまり度」に差があるか検定
- [ ] Seasonal lagとの関係を考察

## Phase 3: 論文執筆

目的: EarthArXiv投稿可能な原稿を完成させる

変更対象: `manuscript/`

- [x] Title & Abstract
- [x] Introduction（研究ギャップ、他国の先行事例、本研究の目的）
- [x] Methods（データ、分析手法の詳細）
- [x] Results（Phase 2の結果を構造化）
- [x] Discussion（ことわざの妥当性、温暖化の影響、限界、将来展望）
- [x] References（全9件DOI検証済み、Skvareninova DOI修正、Truong著者名修正）
- [x] 図表（6枚生成: boxplot, profile, trend, latitude, era, histogram）
- [x] Supplementary Materials（Table S1-S3）
- [x] HAC標準誤差の計算（Table 5b）
- [x] 因果的言語チェック（§4.2修正済み）
- [x] 阿修羅・文殊レビュー（2026-03-22完了）
- [x] GPT-4o査読対応（2026-03-23完了）
  - [x] 全期間PELT感度分析（100%一致、Table S2）
  - [x] BH多重比較補正（24検定、Table 4/5a更新）
  - [x] 効果量Cohen's d（§3.1追加）
  - [x] Block bootstrap Wilcoxon（§2.6/§4.5追加）
  - [x] MK variance correction Hamed-Rao（Table S3）
  - [x] 用語統一（§2.3: "PELT-detected temperature change points"定義）
  - [x] トーン調整（§4.1/Abstract: "approximately consistent"）
  - [x] 因果言語弱化（§4.2: "suggests"/"is consistent with"）
  - [x] §4.5 Limitations大幅改訂（estimand/探索バイアス/空間相関/時系列依存）
  - [x] References追加（Benjamini & Hochberg 1995, Hamed & Rao 1998）
  - [x] PDF再生成（30ページ, 1.5MB）

## Phase 4: 投稿

- [x] EarthArXivフォーマット確認・PDF作成（23ページ, 1.4MB, カバーシート付き）
- [ ] GitHubリポジトリ公開（rehabilitation-collaboration org）
- [ ] EarthArXiv投稿
- [ ] Weather, Climate, and Society投稿準備

## リスク / Trade-offs

| リスク | 対策 |
|--------|------|
| 気象庁スクレイピングがブロックされる | sleep入れて丁寧にアクセス。手動DLも併用 |
| 那覇の戦時欠損 | 1950年以降のみ使用、または那覇を除外 |
| 都市ヒートアイランドの交絡 | Discussion で limitation として議論 |
| 「彼岸 = 転換点」が成立してしまう（反証できない） | それはそれで「ことわざは正しかった」という結論になり、論文価値はある |
| EarthArXivのスコープ外と判断される | arXiv stat.AP を代替として用意 |

## 著者情報

- Mizuki Shirai, MHS
- Specified Nonprofit Corporation Rehabilitation Collaboration
- ORCID: 0009-0005-3615-0670
