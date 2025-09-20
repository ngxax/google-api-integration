# Gmail API メール送信プログラム

このプログラムは、Google Gmail APIを使用してサービスアカウントでメールを送信する対話型ツールです。

## 機能

- サービスアカウントを使用したGmail API認証
- 対話型メール送信インターフェース
- 宛先、CC、BCCの設定
- 添付ファイルの送信
- メールアドレスの検証
- 送信前の内容確認

## 必要な準備

### 1. Google Cloud Consoleでの設定

1. [Google Cloud Console](https://console.cloud.google.com/)にアクセス
2. 新しいプロジェクトを作成または既存のプロジェクトを選択
3. Gmail APIを有効化：
   - 「APIとサービス」→「ライブラリ」→「Gmail API」を検索して有効化
4. サービスアカウントを作成：
   - 「APIとサービス」→「認証情報」→「認証情報を作成」→「サービスアカウント」
   - サービスアカウント名を入力して作成
5. サービスアカウントキーをダウンロード：
   - 作成したサービスアカウントをクリック
   - 「キー」タブ→「キーを追加」→「新しいキーを作成」
   - JSON形式でダウンロード

### 2. Gmail APIの権限設定

サービスアカウントでGmailを送信するには、以下のいずれかの方法が必要です：

#### 方法1: ドメイン全体の委任（推奨）
1. Google Admin Consoleにアクセス
2. 「セキュリティ」→「API制御」→「ドメイン全体の委任」
3. サービスアカウントのクライアントIDを追加
4. スコープに `https://www.googleapis.com/auth/gmail.send` を追加

#### 方法2: 個別ユーザーの委任
1. 送信したいGmailアカウントでサービスアカウントに委任権限を付与
2. この方法は個人のGmailアカウントでは制限があります

### OAuth2認証の設定（推奨）

1. [Google Cloud Console](https://console.cloud.google.com/)にアクセス
2. プロジェクトを選択（または新規作成）
3. Gmail APIを有効化：
   - 「APIとサービス」→「ライブラリ」→「Gmail API」を検索して有効化
4. OAuth2認証情報を作成：
   - 「APIとサービス」→「認証情報」→「認証情報を作成」→「OAuth クライアント ID」
   - アプリケーションの種類：「デスクトップアプリケーション」
   - 名前を入力して作成
5. 認証情報をダウンロード：
   - 作成したOAuth2クライアントをクリック
   - 「JSONをダウンロード」をクリック
   - ファイル名を`credentials.json`に変更してプロジェクトディレクトリに配置

## インストール

1. 必要な依存関係をインストール：
```bash
pip install -r requirements.txt
```

2. 認証情報ファイルを準備：
   - **サービスアカウント認証**: `tranquil-marker-452708-i1-f14719f63f50.json`がプロジェクトディレクトリに配置されていることを確認
   - **OAuth2認証**: `credentials.json`ファイルをGoogle Cloud Consoleで作成してプロジェクトディレクトリに配置

## 使用方法

### 方法1: サービスアカウント認証（現在のエラーが発生）

```bash
python interactive_email_sender.py
```

### 方法2: OAuth2認証（推奨）

```bash
python interactive_email_oauth_sender.py
```

プログラムを実行すると、以下の手順でメールを送信できます：

1. **セットアップ**：
   - サービスアカウントファイル（`tranquil-marker-452708-i1-f14719f63f50.json`）が自動的に使用されます
   - 送信者のメールアドレスを入力

2. **メール送信**：
   - 宛先メールアドレスを入力
   - 件名を入力
   - 本文を入力（複数行対応、空行で終了）
   - CC、BCC（オプション）
   - 添付ファイル（オプション）

3. **確認と送信**：
   - 送信内容を確認
   - 確認後にメールを送信

### プログラムでの使用例

```python
from gmail_client import GmailClient

# Gmailクライアントを初期化
client = GmailClient(
    service_account_file='tranquil-marker-452708-i1-f14719f63f50.json',
    sender_email='your-email@domain.com'
)

# メールを送信
success = client.send_email(
    to_email='recipient@example.com',
    subject='テストメール',
    body='これはテストメールです。',
    cc_email='cc@example.com',
    attachments=['/path/to/file.pdf']
)

if success:
    print("メールが正常に送信されました")
else:
    print("メールの送信に失敗しました")
```

## ファイル構成

- `gmail_client.py`: Gmail APIクライアントクラス
- `interactive_email_sender.py`: 対話型メール送信プログラム
- `requirements.txt`: 必要な依存関係
- `GMAIL_API_README.md`: このファイル

## トラブルシューティング

### よくあるエラー

1. **認証エラー**：
   - サービスアカウントのJSONファイルパスが正しいか確認
   - Gmail APIが有効化されているか確認
   - サービスアカウントに適切な権限が付与されているか確認

2. **送信エラー**：
   - 送信者のメールアドレスが正しいか確認
   - ドメイン全体の委任が設定されているか確認
   - 宛先メールアドレスが有効か確認

3. **添付ファイルエラー**：
   - ファイルパスが正しいか確認
   - ファイルが存在するか確認
   - ファイルサイズがGmailの制限内か確認（25MB以下）

### ログの確認

プログラム実行時にエラーメッセージが表示されます。詳細なエラー情報を確認して問題を特定してください。

## セキュリティ注意事項

- サービスアカウントのJSONファイルは機密情報です。適切に管理してください
- ファイルをバージョン管理システムにコミットしないでください
- 本番環境では環境変数を使用して認証情報を管理することを推奨します

## 制限事項

- Gmail APIの送信制限に従います（1日あたりの送信数制限など）
- 添付ファイルは25MB以下に制限されます
- サービスアカウントでの送信には適切な権限設定が必要です
