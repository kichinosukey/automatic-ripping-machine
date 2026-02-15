## 仕様書: 音楽CDメタデータ取得フォールバック強化（`CDDBMETHOD` 複数ソース化）

### 概要
音楽CD取り込み時に MusicBrainz が `404 Not Found` となるケースで、現行は `Unknown Artist / Unknown Album` に落ちやすい。  
本仕様では `abcde` 設定の `CDDBMETHOD` を単一の `musicbrainz` から複数ソースへ拡張し、メタデータ取得成功率を改善する。

- 対象: `abcde` 設定とその配布/初期化フロー
- 非対象: ARM Python ロジック（`music_brainz.py` 等）変更、UIバリデーション追加

---

### 1. 目的
1. MusicBrainz 単独失敗時のフォールバックを有効化する。  
2. 既存運用との互換性を保ちながら、未知タグ発生率を下げる。  
3. Docker/通常インストールのどちらでも同じ初期値が適用される状態にする。

---

### 2. スコープ

#### 2.1 In Scope
- `setup/.abcde.conf` の `CDDBMETHOD` デフォルト値更新
- 初期セットアップで配布される `abcde.conf` への反映確認
  - Docker初期化フロー
  - インストーラスクリプトフロー
- ドキュメント更新（設定値の意図と順序）

#### 2.2 Out of Scope
- `arm/ripper/music_brainz.py` の処理変更
- `arm/ripper/main.py` の分岐変更
- UI (`/settings`) 側の入力検証や専用項目追加
- 既存ユーザー環境の自動マイグレーション強制

---

### 3. 決定事項（確定）

1. **`CDDBMETHOD` デフォルト順序**  
   `musicbrainz,cddb` を採用する。  
   - 現行優先（MusicBrainz）を維持しつつ、失敗時に `cddb` へフォールバック。

2. **適用範囲**  
   `abcde` 設定のみ適用する。  
   - Python 側連携・UI拡張は今回行わない。

---

### 4. 仕様詳細

#### 4.1 設定仕様
- 対象キー: `CDDBMETHOD`
- 変更前: `CDDBMETHOD=musicbrainz`
- 変更後: `CDDBMETHOD=musicbrainz,cddb`

#### 4.2 期待動作
1. まず MusicBrainz で照会する。  
2. MusicBrainz が未登録/404等で失敗した場合、`cddb` へ照会する。  
3. どちらも失敗した場合のみ unknown へフォールバックする（現行同等）。

#### 4.3 反映箇所（実装対象ファイル）
- `setup/.abcde.conf`（デフォルト定義）
- 必要に応じて説明文更新
  - `arm_wiki` または `README` 系の設定説明

#### 4.4 配布・初期化との整合
- Docker初期化:
  - `scripts/docker/runit/arm_user_files_setup.sh` は `abcde.conf` 未存在時のみコピーするため、**新規環境のみ**自動反映。
- インストーラ:
  - `scripts/installers/DebianInstaller.sh` のコピー元は `setup/.abcde.conf`。新規導入時に反映。
- 既存環境:
  - 既存 ` /etc/arm/config/abcde.conf` は上書きしない設計を維持。手動更新手順をドキュメント化。

---

### 5. 公開API / インターフェース変更
コードAPI変更はなし。  
外部インターフェースとしての「設定デフォルト値」のみ変更。

- 変更: `abcde.conf` の `CDDBMETHOD` デフォルト
- 互換性: 既存ユーザーが明示設定している場合はその設定を優先（非破壊）

---

### 6. テスト仕様（受け入れ基準付き）

#### 6.1 設定反映テスト
1. 新規環境で `abcde.conf` を生成したとき、`CDDBMETHOD=musicbrainz,cddb` であること。  
2. 既存 `abcde.conf` が存在する環境では上書きされないこと。

#### 6.2 動作テスト（実機/擬似）
1. MusicBrainz未登録ディスクで、abcdeログに MusicBrainz失敗後の次ソース試行痕跡が出ること。  
2. 最終的に `Unknown Artist/Album` へ落ちる比率が改善すること（比較ログで確認）。

#### 6.3 回帰テスト
1. MusicBrainzで取得可能なCDは従来通り取得できること。  
2. リッピング処理成功/失敗判定ロジック（`abcde call successful`）に影響がないこと。

#### 受け入れ基準
- 新規配布値が `musicbrainz,cddb` で統一されている。  
- 既存環境を壊さない（非上書き）。  
- メタデータ未取得の再現ケースで、フォールバック挙動がログで確認できる。

---

### 7. ロールアウト計画
1. 設定テンプレート更新（`setup/.abcde.conf`）。  
2. ドキュメントに「既存環境は手動反映が必要」を追記。  
3. 次リリースで変更点として明示（CHANGELOG記載）。

---

### 8. リスクと対策
- リスク: `cddb` 結果品質が MusicBrainz より粗い場合がある。  
  - 対策: 優先順を `musicbrainz,cddb` に固定。
- リスク: ネットワーク環境に依存し結果が揺れる。  
  - 対策: 取得不能時の現行フォールバックを維持。

---

### 9. 明示的な前提・デフォルト
- 前提1: `abcde` は `CDDBMETHOD` のカンマ区切り順に試行する。  
- 前提2: 既存ユーザー設定は上書きしない。  
- デフォルト選択:
  - 優先順: `musicbrainz,cddb`
  - 適用範囲: `abcde設定のみ`
