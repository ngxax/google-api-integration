# Gmail API 設定ガイド

Gmail APIを使用してメールを送信するための設定手順を説明します。

## 🔧 必要な設定

### 1. Google Cloud Console での設定

#### 1.1 プロジェクトの作成・選択
1. [Google Cloud Console](https://console.cloud.google.com/) にアクセス
2. 新しいプロジェクトを作成または既存のプロジェクトを選択

#### 1.2 Gmail API の有効化
1. 「APIとサービス」→「ライブラリ」に移動
2. 「Gmail API」を検索
3. 「Gmail API」をクリックして「有効にする」を選択

#### 1.3 サービスアカウントの作成
1. 「APIとサービス」→「認証情報」に移動
2. 「認証情報を作成」→「サービスアカウント」を選択
3. サービスアカウントの詳細を入力：
   - サービスアカウント名: `gmail-sender`
   - サービスアカウントID: `gmail-sender`
   - 説明: `Gmail APIを使用してメールを送信するためのサービスアカウント`

#### 1.4 サービスアカウントキーの作成
1. 作成したサービスアカウントをクリック
2. 「キー」タブに移動
3. 「キーを追加」→「新しいキーを作成」
4. 「JSON」を選択してダウンロード
5. ダウンロードしたJSONファイルを `tranquil-marker-452708-i1-f14719f63f50.json` として保存

### 2. Domain-Wide Delegation の設定

#### 2.1 Google Workspace 管理者として設定
**注意**: この設定はGoogle Workspaceドメインの管理者権限が必要です。

1. [Google Admin Console](https://admin.google.com/) にアクセス
2. 「セキュリティ」→「API制御」→「Domain-wide Delegation」に移動
3. 「新しい委任を追加」をクリック
4. サービスアカウントのクライアントIDを入力
5. スコープを設定：
   ```
   https://www.googleapis.com/auth/gmail.send,https://www.googleapis.com/auth/gmail.compose,https://www.googleapis.com/auth/gmail.modify
   ```

#### 2.2 送信者メールアドレスの設定
1. 委任されたメールアドレスを決定（例: `noreply@yourdomain.com`）
2. このメールアドレスがGoogle Workspaceドメインに属していることを確認

### 3. 代替案: OAuth2認証の使用

Domain-Wide Delegationが設定できない場合は、OAuth2認証を使用できます。

#### 3.1 OAuth2認証情報の作成
1. Google Cloud Consoleで「認証情報を作成」→「OAuth クライアント ID」
2. アプリケーションの種類を「デスクトップアプリケーション」に設定
3. クライアントIDとクライアントシークレットを取得

#### 3.2 OAuth2認証の実装
```python
from google_auth_oauthlib.flow import InstalledAppFlow

# OAuth2認証フロー
SCOPES = ['https://www.googleapis.com/auth/gmail.send']
flow = InstalledAppFlow.from_client_secrets_file(
    'credentials.json', SCOPES)
creds = flow.run_local_server(port=0)
```

## 🚀 使用方法

### 基本的な使用方法

```python
from gmail_client import GmailClient

# サービスアカウントを使用
client = GmailClient(
    service_account_file="tranquil-marker-452708-i1-f14719f63f50.json",
    sender_email="noreply@yourdomain.com"
)

# メールを送信
success = client.send_email(
    to_email="recipient@example.com",
    subject="テストメール",
    body="これはテストメールです。"
)
```

### 対話型ツールの使用

```bash
python interactive_email_sender.py
```

## ⚠️ よくあるエラーと解決策

### 1. `[Errno 49] Can't assign requested address`

**原因**: サービスアカウントにGmail APIの権限がない

**解決策**:
1. Google Cloud ConsoleでGmail APIを有効化
2. サービスアカウントにGmail APIの権限を付与
3. Domain-Wide Delegationを設定
4. 送信者メールアドレスが正しいか確認

### 2. `403 Forbidden`

**原因**: Gmail APIが有効化されていない、または権限不足

**解決策**:
1. Google Cloud ConsoleでGmail APIを有効化
2. サービスアカウントの権限を確認
3. Domain-Wide Delegationの設定を確認

### 3. `401 Unauthorized`

**原因**: 認証情報が正しくない

**解決策**:
1. サービスアカウントのJSONファイルが正しいか確認
2. 委任されたメールアドレスが正しいか確認
3. Domain-Wide Delegationの設定を確認

### 4. `Permission denied`

**原因**: スコープが不足している

**解決策**:
1. 必要なスコープを追加：
   - `https://www.googleapis.com/auth/gmail.send`
   - `https://www.googleapis.com/auth/gmail.compose`
   - `https://www.googleapis.com/auth/gmail.modify`

## 📋 チェックリスト

### 設定前の確認事項
- [ ] Google Cloud Consoleでプロジェクトが作成されている
- [ ] Gmail APIが有効化されている
- [ ] サービスアカウントが作成されている
- [ ] サービスアカウントキーがダウンロードされている
- [ ] Google Workspaceドメインの管理者権限がある（Domain-Wide Delegation用）

### 設定後の確認事項
- [ ] Domain-Wide Delegationが設定されている
- [ ] 送信者メールアドレスが正しく設定されている
- [ ] 必要なスコープが設定されている
- [ ] サービスアカウントにGmail APIの権限がある

## 🔍 トラブルシューティング

### 1. 認証の確認
```python
# 認証情報の確認
from google.oauth2 import service_account

credentials = service_account.Credentials.from_service_account_file(
    'tranquil-marker-452708-i1-f14719f63f50.json',
    scopes=['https://www.googleapis.com/auth/gmail.send']
)
print(f"認証情報: {credentials}")
```

### 2. APIの有効化確認
Google Cloud Consoleで以下を確認：
- Gmail APIが有効化されている
- サービスアカウントにGmail APIの権限がある
- Domain-Wide Delegationが設定されている

### 3. ログの確認
エラーが発生した場合は、詳細なエラーメッセージを確認し、上記の解決策を試してください。

## 📞 サポート

問題が解決しない場合は、以下の情報を含めてお問い合わせください：
- エラーメッセージの全文
- 使用している認証方法（サービスアカウント/OAuth2）
- Google Workspaceドメインの設定状況
- 実行環境の詳細
