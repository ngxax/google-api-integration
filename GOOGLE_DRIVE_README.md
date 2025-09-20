# Google Drive ファイルアップロードツール

このドキュメントでは、Google Drive APIを使用したファイルアップロード機能の詳細な使用方法を説明します。

## 📋 目次

1. [概要](#概要)
2. [セットアップ](#セットアップ)
3. [Google Drive クライアント](#google-drive-クライアント)
4. [対話型アップローダー](#対話型アップローダー)
5. [使用例](#使用例)
6. [API リファレンス](#api-リファレンス)
7. [トラブルシューティング](#トラブルシューティング)

## 📖 概要

Google Drive ファイルアップロードツールは、サービスアカウント認証を使用してGoogle DriveにファイルをアップロードするためのPythonライブラリと対話型ツールです。

### 主な機能

- ✅ ローカルファイルのアップロード
- ✅ テキストコンテンツの直接アップロード
- ✅ フォルダの作成
- ✅ ファイル一覧の取得
- ✅ ファイル情報の取得
- ✅ 対話型ユーザーインターフェース

## 🚀 セットアップ

### 1. 依存関係のインストール

```bash
pip install -r requirements.txt
```

### 2. Google Drive API の有効化

1. [Google Cloud Console](https://console.cloud.google.com/) にアクセス
2. プロジェクトを選択
3. 「APIとサービス」→「ライブラリ」に移動
4. 「Google Drive API」を検索して有効化

### 3. サービスアカウントの設定

1. 「APIとサービス」→「認証情報」に移動
2. 「認証情報を作成」→「サービスアカウント」を選択
3. サービスアカウントを作成
4. 「キー」タブで「キーを追加」→「JSON」を選択
5. ダウンロードしたJSONファイルを `tranquil-marker-452708-i1-f14719f63f50.json` として保存

### 4. 権限の設定

サービスアカウントに以下の権限を付与：

- Google Drive API の読み書き権限
- 必要に応じて、特定のGoogle Driveフォルダへの共有権限

## 🔧 Google Drive クライアント

### 基本的な使用方法

```python
from google_drive_client import GoogleDriveClient

# クライアントの初期化
client = GoogleDriveClient("tranquil-marker-452708-i1-f14719f63f50.json")

# ファイルのアップロード
result = client.upload_file(
    file_path="/path/to/file.txt",
    folder_id=None,  # ルートフォルダ
    file_name="uploaded_file.txt"
)

if result['success']:
    print(f"アップロード成功: {result['web_view_link']}")
```

### メソッド一覧

#### `upload_file(file_path, folder_id=None, file_name=None)`

ローカルファイルをGoogle Driveにアップロードします。

**パラメータ:**
- `file_path` (str): アップロードするローカルファイルのパス
- `folder_id` (str, optional): アップロード先のフォルダID
- `file_name` (str, optional): アップロード後のファイル名

**戻り値:**
```python
{
    'success': True,
    'file_id': '1BxiMVs0XRA5nFMdKvBdBZjgmUUqptlbs74OgvE2upms',
    'file_name': 'uploaded_file.txt',
    'file_size': '1024',
    'web_view_link': 'https://drive.google.com/file/d/...',
    'created_time': '2023-12-01T10:00:00.000Z'
}
```

#### `upload_text_content(content, file_name, folder_id=None, mime_type='text/plain')`

テキストコンテンツを直接Google Driveにアップロードします。

**パラメータ:**
- `content` (str): アップロードするテキスト内容
- `file_name` (str): ファイル名
- `folder_id` (str, optional): アップロード先のフォルダID
- `mime_type` (str): MIMEタイプ

**戻り値:**
```python
{
    'success': True,
    'file_id': '1BxiMVs0XRA5nFMdKvBdBZjgmUUqptlbs74OgvE2upms',
    'file_name': 'text_file.txt',
    'file_size': '512',
    'web_view_link': 'https://drive.google.com/file/d/...',
    'created_time': '2023-12-01T10:00:00.000Z'
}
```

#### `create_folder(folder_name, parent_folder_id=None)`

フォルダを作成します。

**パラメータ:**
- `folder_name` (str): フォルダ名
- `parent_folder_id` (str, optional): 親フォルダID

**戻り値:**
```python
{
    'success': True,
    'folder_id': '1BxiMVs0XRA5nFMdKvBdBZjgmUUqptlbs74OgvE2upms',
    'folder_name': 'New Folder',
    'web_view_link': 'https://drive.google.com/drive/folders/...'
}
```

#### `list_files(folder_id=None, max_results=10)`

フォルダ内のファイル一覧を取得します。

**パラメータ:**
- `folder_id` (str, optional): フォルダID
- `max_results` (int): 取得する最大件数

**戻り値:**
```python
[
    {
        'id': '1BxiMVs0XRA5nFMdKvBdBZjgmUUqptlbs74OgvE2upms',
        'name': 'file1.txt',
        'size': '1024',
        'createdTime': '2023-12-01T10:00:00.000Z',
        'webViewLink': 'https://drive.google.com/file/d/...'
    },
    ...
]
```

#### `get_file_info(file_id)`

ファイル情報を取得します。

**パラメータ:**
- `file_id` (str): ファイルID

**戻り値:**
```python
{
    'success': True,
    'file_info': {
        'id': '1BxiMVs0XRA5nFMdKvBdBZjgmUUqptlbs74OgvE2upms',
        'name': 'file.txt',
        'size': '1024',
        'mimeType': 'text/plain',
        'createdTime': '2023-12-01T10:00:00.000Z',
        'modifiedTime': '2023-12-01T11:00:00.000Z',
        'webViewLink': 'https://drive.google.com/file/d/...'
    }
}
```

## 🖥️ 対話型アップローダー

### 起動方法

```bash
python interactive_drive_uploader.py
```

### メニュー機能

1. **ファイルをアップロード**
   - ローカルファイルを選択してアップロード
   - ファイル名の変更
   - アップロード先フォルダの指定

2. **テキストファイルを作成・アップロード**
   - テキスト内容を直接入力
   - MIMEタイプの選択（プレーンテキスト、Markdown、JSON、HTML）
   - リアルタイムでのファイル作成

3. **フォルダを作成**
   - 新しいフォルダの作成
   - 親フォルダの指定
   - 作成後の作業フォルダ設定

4. **ファイル一覧を表示**
   - 指定フォルダ内のファイル一覧
   - 表示件数の調整
   - ファイル情報の確認

5. **現在のフォルダを変更**
   - 作業フォルダの変更
   - フォルダIDの直接指定
   - ルートフォルダへの戻り

6. **ファイル情報を表示**
   - ファイルIDから詳細情報を取得
   - サイズ、作成日時、更新日時などの表示

## 💡 使用例

### 例1: 基本的なファイルアップロード

```python
from google_drive_client import GoogleDriveClient

client = GoogleDriveClient("tranquil-marker-452708-i1-f14719f63f50.json")

# ファイルをアップロード
result = client.upload_file(
    file_path="/Users/username/Documents/report.pdf",
    file_name="月次レポート_2023年12月.pdf"
)

if result['success']:
    print(f"アップロード完了: {result['web_view_link']}")
```

### 例2: フォルダ内へのアップロード

```python
# フォルダを作成
folder_result = client.create_folder("プロジェクト資料")

if folder_result['success']:
    folder_id = folder_result['folder_id']
    
    # フォルダ内にファイルをアップロード
    file_result = client.upload_file(
        file_path="/path/to/document.docx",
        folder_id=folder_id,
        file_name="仕様書_v1.0.docx"
    )
```

### 例3: テキストファイルの作成

```python
# Markdownファイルを作成
markdown_content = """# プロジェクト概要

## 目的
このプロジェクトは...

## 技術スタック
- Python
- Google Drive API
- サービスアカウント認証
"""

result = client.upload_text_content(
    content=markdown_content,
    file_name="README.md",
    mime_type="text/markdown"
)
```

### 例4: ファイル一覧の取得と処理

```python
# ファイル一覧を取得
files = client.list_files(max_results=20)

for file in files:
    print(f"ファイル: {file['name']}")
    print(f"ID: {file['id']}")
    print(f"リンク: {file['webViewLink']}")
    print("-" * 40)
```

## 🔍 API リファレンス

### エラーハンドリング

すべてのメソッドは以下の形式でエラーを返します：

```python
{
    'success': False,
    'error': 'エラーメッセージの詳細'
}
```

### 対応MIMEタイプ

| ファイル拡張子 | MIMEタイプ |
|---------------|------------|
| .txt | text/plain |
| .md | text/markdown |
| .html | text/html |
| .json | application/json |
| .pdf | application/pdf |
| .docx | application/vnd.openxmlformats-officedocument.wordprocessingml.document |
| .xlsx | application/vnd.openxmlformats-officedocument.spreadsheetml.sheet |
| .pptx | application/vnd.openxmlformats-officedocument.presentationml.presentation |

### ファイルサイズ制限

- 単一ファイル: 5TB
- アップロード時間制限: 24時間

## 🛠️ トラブルシューティング

### よくある問題と解決方法

#### 1. 認証エラー

**症状:** `認証エラー: 403 Forbidden`

**解決方法:**
- Google Drive APIが有効化されているか確認
- サービスアカウントの権限を確認
- 認証ファイルのパスが正しいか確認

#### 2. ファイルが見つからない

**症状:** `ファイルが見つかりません`

**解決方法:**
- ファイルパスが正しいか確認
- ファイルが存在するか確認
- ファイルの読み取り権限を確認

#### 3. フォルダIDが無効

**症状:** `無効なフォルダIDです`

**解決方法:**
- フォルダIDが正しいか確認
- フォルダが存在するか確認
- サービスアカウントにフォルダへのアクセス権限があるか確認

#### 4. アップロード失敗

**症状:** `アップロードエラー: 413 Request Entity Too Large`

**解決方法:**
- ファイルサイズが5TB以下か確認
- ネットワーク接続を確認
- 一時的にファイルサイズを小さくしてテスト

### デバッグモード

詳細なエラー情報を取得するには、以下のように例外をキャッチしてください：

```python
try:
    result = client.upload_file("/path/to/file.txt")
except Exception as e:
    print(f"詳細エラー: {e}")
    import traceback
    traceback.print_exc()
```

## 📞 サポート

問題が発生した場合は、以下の情報を含めてお問い合わせください：

- 使用したメソッド名
- エラーメッセージの全文
- 実行環境の詳細（OS、Python バージョン）
- 認証ファイルの設定状況

## 📄 ライセンス

このプロジェクトはMITライセンスの下で公開されています。



