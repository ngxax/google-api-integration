# Google API Integration Project

Google関連サービス（Gmail、Google Meet、Google Drive、Google Sheets、Google Docs）を統合したPythonアプリケーションプロジェクトです。

## 🚀 機能

- **Google Docs**: ドキュメントの作成・編集・テキスト挿入
- **Gmail**: メール送信機能
- **Google Drive**: ファイルアップロード・管理
- **Google Sheets**: スプレッドシート操作
- **Google Meet**: 会議作成・管理
- **対話型インターフェース**: コマンドラインから対話的に操作可能

## 📋 前提条件

- Python 3.8以上
- Google Cloud Platformアカウント
- 有効な課金アカウント（Google API使用のため）

## 🛠️ セットアップ手順

### 1. リポジトリのクローン

```bash
git clone https://github.com/your-username/google-api-integration.git
cd google-api-integration
```

### 2. 仮想環境の作成とアクティベート

```bash
# 仮想環境を作成
python -m venv venv

# 仮想環境をアクティベート
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate
```

### 3. 依存関係のインストール

```bash
pip install -r requirements.txt
```

### 4. Google Cloud Platform設定

#### 4.1 プロジェクトの作成
1. [Google Cloud Console](https://console.cloud.google.com/)にアクセス
2. 新しいプロジェクトを作成または既存のプロジェクトを選択

#### 4.2 必要なAPIを有効化
以下のAPIを有効化してください：
- Google Docs API
- Gmail API
- Google Drive API
- Google Sheets API
- Google Meet API

#### 4.3 サービスアカウントの作成
1. `IAMと管理` > `サービスアカウント` をクリック
2. `サービスアカウントを作成` をクリック
3. 適切な権限を付与
4. JSONキーファイルをダウンロード

#### 4.4 課金アカウントの設定
⚠️ **重要**: Google APIの使用には課金アカウントが必要です。

### 5. 環境変数の設定

```bash
# 環境変数テンプレートをコピー
cp env.example .env

# .envファイルを編集して実際の値を設定
nano .env  # またはお好みのエディタ
```

#### 必須の環境変数
```bash
# Google Cloud設定
GOOGLE_CLOUD_PROJECT_ID=your_project_id
GOOGLE_SERVICE_ACCOUNT_FILE=path/to/service-account-key.json

# Gmail設定
GMAIL_SENDER_EMAIL=your-email@gmail.com
```

### 6. 認証ファイルの配置

サービスアカウントのJSONキーファイルをプロジェクトルートに配置し、`.env`ファイルでパスを指定してください。

## 🎯 使用方法

### Google Docs操作

#### 基本的な使用例
```bash
python google_docs_creator.py
```

#### 対話型システム
```bash
python interactive_docs_creator.py
```

対話型システムの主なコマンド：
- `new <タイトル>` - 新しいドキュメントを作成
- `add <テキスト>` - テキストを追加
- `title <テキスト>` - タイトルを追加
- `heading <テキスト>` - 見出しを追加
- `bold <テキスト>` - 太字でテキストを追加
- `help` - ヘルプを表示

### Gmail操作

```bash
python interactive_email_sender.py
```

### サンプルプログラムの実行

```bash
python sample_usage.py
```

### デモンストレーション

```bash
python demo_interactive.py
```

## 🔧 トラブルシューティング

### よくある問題と解決策

#### 1. 認証エラー（403 Permission Denied）
```
HttpError 403: The caller does not have permission
```

**解決策**:
1. Google Cloud ConsoleでAPIが有効化されているか確認
2. サービスアカウントに適切な権限が付与されているか確認
3. 課金アカウントが設定されているか確認

#### 2. 認証ファイルが見つからない
```
FileNotFoundError: [Errno 2] No such file or directory
```

**解決策**:
1. 認証ファイルのパスが正しいか確認
2. `.env`ファイルで`GOOGLE_SERVICE_ACCOUNT_FILE`が正しく設定されているか確認

#### 3. API制限エラー
```
HttpError 429: Quota exceeded
```

**解決策**:
1. API使用量を確認
2. 必要に応じてクォータを増加
3. リクエスト間隔を調整

### 診断ツール

問題の診断には以下のツールを使用してください：

```bash
# 権限診断
python diagnose_permissions.py

# 権限修正
python fix_permissions.py
```

## 📁 プロジェクト構造

```
google-api-integration/
├── .gitignore                 # Git除外設定
├── env.example               # 環境変数テンプレート
├── requirements.txt          # Python依存関係
├── README.md                # このファイル
├── google_docs_creator.py   # Google Docs基本機能
├── interactive_docs_creator.py # 対話型ドキュメント作成
├── interactive_email_sender.py # 対話型メール送信
├── sample_usage.py          # 使用例
├── demo_interactive.py      # デモンストレーション
├── diagnose_permissions.py  # 権限診断ツール
├── fix_permissions.py       # 権限修正ツール
└── docs/                    # ドキュメント
    ├── GMAIL_SETUP_GUIDE.md
    └── API_REFERENCE.md
```

## 🔐 セキュリティ

### 機密情報の管理
- 認証ファイル（JSON）は絶対にGitにコミットしないでください
- `.env`ファイルもGitにコミットしないでください
- 本番環境では強力なパスワードと秘密鍵を使用してください

### 推奨事項
1. 定期的にAPIキーとトークンを更新
2. 最小権限の原則に従って権限を設定
3. アクセスログを監視
4. 異常なアクセスパターンを検出

## 📚 APIリファレンス

### Google Docs API
- [公式ドキュメント](https://developers.google.com/docs/api)
- スコープ: `https://www.googleapis.com/auth/documents`

### Gmail API
- [公式ドキュメント](https://developers.google.com/gmail/api)
- スコープ: `https://www.googleapis.com/auth/gmail.send`

### Google Drive API
- [公式ドキュメント](https://developers.google.com/drive/api)
- スコープ: `https://www.googleapis.com/auth/drive`

## 🤝 貢献

1. このリポジトリをフォーク
2. 機能ブランチを作成 (`git checkout -b feature/amazing-feature`)
3. 変更をコミット (`git commit -m 'Add amazing feature'`)
4. ブランチにプッシュ (`git push origin feature/amazing-feature`)
5. プルリクエストを作成

## 📄 ライセンス

このプロジェクトはMITライセンスの下で公開されています。詳細は[LICENSE](LICENSE)ファイルを参照してください。

## 📞 サポート

問題が発生した場合：
1. [Issues](https://github.com/your-username/google-api-integration/issues)で既存の問題を確認
2. 新しいIssueを作成
3. 詳細なエラーメッセージと再現手順を提供

## 🔄 更新履歴

### v1.0.0
- 初回リリース
- Google Docs、Gmail、Drive、Sheets、Meet API統合
- 対話型インターフェース実装
- セキュリティ対策実装

## ⚠️ 注意事項

1. **課金**: Google APIの使用には課金アカウントが必要です
2. **制限**: API使用量には制限があります
3. **セキュリティ**: 認証情報を適切に管理してください
4. **バックアップ**: 重要なデータは定期的にバックアップしてください

---

**Happy Coding! 🚀**