# 対話形式 Google Meet ミーティング作成ツール

このディレクトリには、対話形式でGoogle Meetミーティングを作成するための3つのツールが含まれています。

## 🛠️ 利用可能なツール

### 1. フル機能版 - `interactive_meeting_creator.py`
最も機能豊富な対話形式ツールです。

**特徴:**
- 詳細な入力検証
- 柔軟な日時入力（今日/明日/MM/DD/YYYY-MM-DD）
- メールアドレス検証
- ミーティング作成方法の選択
- 詳細な確認画面
- 包括的なエラーハンドリング

**使用方法:**
```bash
python interactive_meeting_creator.py
```

**入力例:**
```
ミーティングのタイトル: プロジェクト会議
ミーティングの説明（任意）: 進捗確認とタスク分担
日付: 明日
開始時刻 (HH:MM または HHMM): 14:00
ミーティング時間（分）: 60
参加者のメールアドレス（カンマ区切り、任意）: user1@example.com, user2@example.com
```

### 2. シンプル版 - `simple_meeting_creator.py`
最小限の入力でミーティングを作成できるシンプルなツールです。

**特徴:**
- 簡単な入力形式
- 基本的な日時入力
- 最小限の検証
- 素早いミーティング作成

**使用方法:**
```bash
python simple_meeting_creator.py
```

**入力例:**
```
ミーティングタイトル: チーム会議
説明（任意）: 週次ミーティング
日付 (今日/明日/MM/DD): 明日
開始時刻 (HH:MM): 10:00
ミーティング時間（分）: 30
参加者のメールアドレス（カンマ区切り、任意）: 
```

### 3. バッチ処理版 - `batch_meeting_creator.py`
CSVファイルやJSONファイルから複数のミーティングを一括作成できます。

**特徴:**
- CSV/JSONファイルからの一括読み込み
- 複数ミーティングの同時作成
- 作成結果の詳細レポート
- 結果のファイル保存

**使用方法:**
```bash
python batch_meeting_creator.py
```

## 📋 CSVファイル形式

バッチ処理で使用するCSVファイルの形式：

```csv
title,description,date,start_time,duration,attendees
週次定例会議,毎週の定例会議です,明日,10:00,60,user1@example.com, user2@example.com
プロジェクトレビュー,プロジェクトの進捗をレビューします,12/25,14:00,90,manager@example.com
チームミーティング,チーム全体のミーティング,今日,16:00,30,
```

**フィールド説明:**
- `title`: ミーティングのタイトル（必須）
- `description`: ミーティングの説明（任意）
- `date`: 日付（今日/明日/MM/DD/YYYY-MM-DD）
- `start_time`: 開始時刻（HH:MM または HHMM）
- `duration`: ミーティング時間（分）
- `attendees`: 参加者のメールアドレス（カンマ区切り、任意）

## 📋 JSONファイル形式

バッチ処理で使用するJSONファイルの形式：

```json
[
  {
    "title": "週次定例会議",
    "description": "毎週の定例会議です",
    "date": "明日",
    "start_time": "10:00",
    "duration": 60,
    "attendees": ["user1@example.com", "user2@example.com"]
  },
  {
    "title": "プロジェクトレビュー",
    "description": "プロジェクトの進捗をレビューします",
    "date": "12/25",
    "start_time": "14:00",
    "duration": 90,
    "attendees": ["manager@example.com"]
  }
]
```

## 🚀 クイックスタート

### 1. 依存関係のインストール
```bash
pip install -r requirements.txt
```

### 2. 認証ファイルの確認
認証ファイル `tranquil-marker-452708-i1-f14719f63f50.json` が存在することを確認してください。

### 3. ツールの実行

**シンプルなミーティング作成:**
```bash
python simple_meeting_creator.py
```

**詳細なミーティング作成:**
```bash
python interactive_meeting_creator.py
```

**複数ミーティングの一括作成:**
```bash
python batch_meeting_creator.py
```

## 📝 日時入力の形式

### 日付形式
- `今日` / `today` - 今日の日付
- `明日` / `tomorrow` - 明日の日付
- `MM/DD` - 月/日（例: 12/25）
- `YYYY-MM-DD` - 年-月-日（例: 2024-12-25）

### 時刻形式
- `HH:MM` - 時:分（例: 14:30）
- `HHMM` - 時分（例: 1430）

## ⚠️ 注意事項

### サービスアカウントの制限
- サービスアカウントでは参加者招待に制限がある場合があります
- 参加者が招待できない場合は、参加者なしでミーティングを作成します
- Google Meetリンクは手動生成方式（`create_meeting_with_manual_link`）を使用します

### 入力検証
- メールアドレスは基本的な形式チェックを行います
- 日時は現在時刻より後に設定する必要があります
- 必須フィールドは空にできません

## 🔧 カスタマイズ

### 認証ファイルの変更
各スクリプトの先頭で認証ファイルのパスを変更できます：

```python
credentials_file = "your-credentials-file.json"
```

### デフォルト値の変更
各ツールでデフォルト値を変更できます：

```python
# デフォルトの開始時刻を変更
time_input = get_input("開始時刻 (HH:MM)", "09:00")

# デフォルトのミーティング時間を変更
duration = int(get_input("ミーティング時間（分）", "45"))
```

## 📊 結果の確認

### 作成されたミーティングの確認
- Google Meetリンクが表示されます
- カレンダーリンクが表示されます
- イベントIDが表示されます

### バッチ処理の結果
- 成功/失敗の件数が表示されます
- 詳細な結果が `meeting_results.json` に保存されます
- 失敗したミーティングのエラー情報が記録されます

## 🆘 トラブルシューティング

### よくある問題

1. **認証エラー**
   ```
   ❌ クライアント初期化に失敗しました
   ```
   - 認証ファイルのパスを確認
   - ファイルが存在することを確認

2. **日時入力エラー**
   ```
   ❌ 日時入力エラー: 無効な日付形式
   ```
   - 指定された形式で入力してください
   - 現在時刻より後の日時を設定してください

3. **参加者招待エラー**
   ```
   Service accounts cannot invite attendees
   ```
   - 参加者なしでミーティングを作成します
   - 手動で参加者にリンクを共有してください

### デバッグモード
詳細なエラー情報が必要な場合は、スクリプトにデバッグ出力を追加できます：

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## 📞 サポート

問題が発生した場合は、以下の情報を含めてお問い合わせください：
- 使用したツール名
- エラーメッセージの全文
- 入力したデータの例
- 実行環境の詳細
