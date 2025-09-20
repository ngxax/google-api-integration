# Google Meet ミーティング作成ツール

このツールは、Pythonを使用してGoogle Meetのオンラインミーティングのスケジュール作成と参加リンクの生成を行うためのライブラリです。サービスアカウントを使用してGoogle Calendar APIにアクセスします。

## 機能

- ✅ Google Meetミーティングの作成
- ✅ 参加リンクの自動生成
- ✅ ミーティングの更新・削除
- ✅ ミーティング詳細の取得
- ✅ 今後のミーティング一覧の取得
- ✅ 参加者の招待
- ✅ リマインダーの設定

## 必要な準備

### 1. Google Cloud Console での設定

1. [Google Cloud Console](https://console.cloud.google.com/) にアクセス
2. 新しいプロジェクトを作成または既存のプロジェクトを選択
3. Google Calendar API を有効化
4. サービスアカウントを作成
5. サービスアカウントの認証キー（JSONファイル）をダウンロード

### 2. サービスアカウントの権限設定

サービスアカウントに以下の権限が必要です：
- Google Calendar API へのアクセス権限
- カレンダーの作成・編集権限

### 3. 依存関係のインストール

```bash
pip install -r requirements.txt
```

## 使用方法

### 基本的な使用方法（サービスアカウント推奨）

```python
from datetime import datetime, timedelta
from google_meet_client import GoogleMeetClient

# クライアントの初期化
meet_client = GoogleMeetClient("path/to/credentials.json")

# ミーティングの作成（手動Meetリンク生成 - 推奨）
start_time = datetime.now() + timedelta(hours=1)
end_time = start_time + timedelta(hours=1)

meeting = meet_client.create_meeting_with_manual_link(
    title="プロジェクト会議",
    start_time=start_time,
    end_time=end_time,
    attendees=["user1@example.com", "user2@example.com"],
    description="プロジェクトの進捗について話し合います。"
)

print(f"Google Meetリンク: {meeting['meet_link']}")
```

### 通常の使用方法（Google Workspaceドメイン用）

```python
# 通常のミーティング作成（Google Workspaceドメインで使用）
meeting = meet_client.create_meeting(
    title="プロジェクト会議",
    start_time=start_time,
    end_time=end_time,
    attendees=["user1@example.com", "user2@example.com"],
    description="プロジェクトの進捗について話し合います。"
)

print(f"Google Meetリンク: {meeting['meet_link']}")
```

### 高度な使用方法

#### ミーティングの更新

```python
# ミーティングの更新
updated_meeting = meet_client.update_meeting(
    event_id="event_id_here",
    title="新しいタイトル",
    start_time=new_start_time,
    end_time=new_end_time,
    attendees=["new_user@example.com"]
)
```

#### ミーティングの削除

```python
# ミーティングの削除
success = meet_client.delete_meeting("event_id_here")
if success:
    print("ミーティングが削除されました")
```

#### 今後のミーティング一覧の取得

```python
# 今後のミーティング一覧
meetings = meet_client.list_upcoming_meetings(max_results=10)
for meeting in meetings:
    print(f"{meeting['title']}: {meeting['meet_link']}")
```

## API リファレンス

### GoogleMeetClient クラス

#### `__init__(credentials_file: str, scopes: Optional[List[str]] = None)`

クライアントを初期化します。

**パラメータ:**
- `credentials_file`: サービスアカウントの認証ファイルパス
- `scopes`: 使用するスコープ（デフォルト: Google Calendar API）

#### `create_meeting(title: str, start_time: datetime, end_time: datetime, attendees: Optional[List[str]] = None, description: Optional[str] = None, location: Optional[str] = None, calendar_id: str = 'primary') -> Dict[str, Any]`

Google Meetミーティングを作成します。

**パラメータ:**
- `title`: ミーティングのタイトル
- `start_time`: 開始時刻
- `end_time`: 終了時刻
- `attendees`: 参加者のメールアドレスリスト
- `description`: ミーティングの説明
- `location`: ミーティングの場所
- `calendar_id`: カレンダーID

**戻り値:**
- 作成されたイベントの情報（参加リンクを含む）

#### `get_meeting_details(event_id: str, calendar_id: str = 'primary') -> Dict[str, Any]`

ミーティングの詳細を取得します。

#### `update_meeting(event_id: str, title: Optional[str] = None, start_time: Optional[datetime] = None, end_time: Optional[datetime] = None, attendees: Optional[List[str]] = None, description: Optional[str] = None, calendar_id: str = 'primary') -> Dict[str, Any]`

ミーティングを更新します。

#### `delete_meeting(event_id: str, calendar_id: str = 'primary') -> bool`

ミーティングを削除します。

#### `list_upcoming_meetings(calendar_id: str = 'primary', max_results: int = 10) -> List[Dict[str, Any]]`

今後のミーティング一覧を取得します。

## 実行例

### サンプルコードの実行

```bash
python meet_example.py
```

### 個別の機能のテスト

```python
# 簡単なミーティング作成
from meet_example import create_quick_meeting
meeting = create_quick_meeting()

# 定期的なミーティング作成
from meet_example import schedule_recurring_meeting
recurring_meeting = schedule_recurring_meeting()
```

## トラブルシューティング

### よくあるエラーと解決方法

1. **認証エラー**
   ```
   Exception: サービスアカウント認証に失敗しました
   ```
   - 認証ファイルのパスが正しいか確認
   - サービスアカウントに適切な権限があるか確認
   - Google Calendar APIが有効化されているか確認

2. **権限エラー**
   ```
   Exception: ミーティング作成に失敗しました: 403 Forbidden
   ```
   - サービスアカウントにカレンダーの編集権限があるか確認
   - カレンダーIDが正しいか確認

3. **Google Meetリンクが生成されない**
   ```
   Meetリンク: None
   ```
   - **解決方法**: `create_meeting_with_manual_link()`を使用してください
   - サービスアカウントでは、Google Meetの自動リンク生成が制限される場合があります
   - 手動リンク生成により、確実にMeetリンクを取得できます

4. **API制限エラー**
   ```
   Exception: ミーティング作成に失敗しました: 429 Too Many Requests
   ```
   - APIの使用制限に達している可能性があります
   - しばらく待ってから再試行してください

5. **Invalid conference type value エラー**
   ```
   Exception: Invalid conference type value
   ```
   - サービスアカウントでGoogle Meet会議を作成する際の制限です
   - `create_meeting_with_manual_link()`を使用してください

### デバッグのヒント

- 認証ファイルの内容を確認
- Google Cloud ConsoleでAPIの使用状況を確認
- ログを有効にして詳細なエラー情報を取得

## セキュリティに関する注意事項

- 認証ファイル（JSON）は安全に保管してください
- 認証ファイルをバージョン管理システムにコミットしないでください
- 本番環境では環境変数を使用して認証情報を管理してください

## ライセンス

このプロジェクトはMITライセンスの下で公開されています。

## サポート

問題が発生した場合は、以下の情報を含めてお問い合わせください：
- エラーメッセージの全文
- 使用しているPythonのバージョン
- 実行環境の詳細
- 認証設定の状況
