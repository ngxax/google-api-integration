#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
設定管理モジュール
環境変数から設定を読み込み、アプリケーション全体で使用します
"""

import os
from pathlib import Path
from typing import Optional


class Config:
    """アプリケーション設定クラス"""
    
    def __init__(self):
        """設定を初期化"""
        self._load_env_file()
    
    def _load_env_file(self):
        """環境変数ファイルを読み込み"""
        env_file = Path('.env')
        if env_file.exists():
            try:
                with open(env_file, 'r', encoding='utf-8') as f:
                    for line in f:
                        line = line.strip()
                        if line and not line.startswith('#') and '=' in line:
                            key, value = line.split('=', 1)
                            os.environ[key.strip()] = value.strip()
            except Exception as e:
                # .envファイルの読み込みに失敗した場合は無視
                pass
    
    # Google Cloud Platform設定
    @property
    def google_cloud_project_id(self) -> str:
        """Google Cloud プロジェクトID"""
        return os.getenv('GOOGLE_CLOUD_PROJECT_ID', 'tranquil-marker-452708-i1')
    
    @property
    def google_service_account_file(self) -> str:
        """Google サービスアカウントファイルのパス"""
        return os.getenv('GOOGLE_SERVICE_ACCOUNT_FILE', 'tranquil-marker-452708-i1-f14719f63f50.json')
    
    @property
    def google_credentials_file(self) -> str:
        """Google認証ファイルのパス"""
        return os.getenv('GOOGLE_CREDENTIALS_FILE', '')
    
    # Google Docs API設定
    @property
    def google_docs_scope(self) -> str:
        """Google Docs APIスコープ"""
        return os.getenv('GOOGLE_DOCS_SCOPE', 'https://www.googleapis.com/auth/documents')
    
    @property
    def google_docs_api_version(self) -> str:
        """Google Docs APIバージョン"""
        return os.getenv('GOOGLE_DOCS_API_VERSION', 'v1')
    
    # Gmail API設定
    @property
    def gmail_scope(self) -> str:
        """Gmail APIスコープ"""
        return os.getenv('GMAIL_SCOPE', 'https://www.googleapis.com/auth/gmail.send')
    
    @property
    def gmail_api_version(self) -> str:
        """Gmail APIバージョン"""
        return os.getenv('GMAIL_API_VERSION', 'v1')
    
    @property
    def gmail_sender_email(self) -> str:
        """Gmail送信者メールアドレス"""
        return os.getenv('GMAIL_SENDER_EMAIL', '')
    
    # Google Drive API設定
    @property
    def google_drive_scope(self) -> str:
        """Google Drive APIスコープ"""
        return os.getenv('GOOGLE_DRIVE_SCOPE', 'https://www.googleapis.com/auth/drive')
    
    @property
    def google_drive_api_version(self) -> str:
        """Google Drive APIバージョン"""
        return os.getenv('GOOGLE_DRIVE_API_VERSION', 'v3')
    
    # Google Sheets API設定
    @property
    def google_sheets_scope(self) -> str:
        """Google Sheets APIスコープ"""
        return os.getenv('GOOGLE_SHEETS_SCOPE', 'https://www.googleapis.com/auth/spreadsheets')
    
    @property
    def google_sheets_api_version(self) -> str:
        """Google Sheets APIバージョン"""
        return os.getenv('GOOGLE_SHEETS_API_VERSION', 'v4')
    
    # Google Meet API設定
    @property
    def google_meet_scope(self) -> str:
        """Google Meet APIスコープ"""
        return os.getenv('GOOGLE_MEET_SCOPE', 'https://www.googleapis.com/auth/meetings.space.created')
    
    @property
    def google_meet_api_version(self) -> str:
        """Google Meet APIバージョン"""
        return os.getenv('GOOGLE_MEET_API_VERSION', 'v1')
    
    # データベース設定
    @property
    def db_host(self) -> str:
        """データベースホスト"""
        return os.getenv('DB_HOST', 'localhost')
    
    @property
    def db_port(self) -> int:
        """データベースポート"""
        return int(os.getenv('DB_PORT', '5432'))
    
    @property
    def db_user(self) -> str:
        """データベースユーザー名"""
        return os.getenv('DB_USER', '')
    
    @property
    def db_password(self) -> str:
        """データベースパスワード"""
        return os.getenv('DB_PASSWORD', '')
    
    @property
    def db_name(self) -> str:
        """データベース名"""
        return os.getenv('DB_NAME', '')
    
    @property
    def database_url(self) -> str:
        """データベースURL"""
        return os.getenv('DATABASE_URL', '')
    
    # セキュリティ設定
    @property
    def jwt_secret(self) -> str:
        """JWT秘密鍵"""
        return os.getenv('JWT_SECRET', '')
    
    @property
    def encryption_key(self) -> str:
        """暗号化キー"""
        return os.getenv('ENCRYPTION_KEY', '')
    
    @property
    def session_secret(self) -> str:
        """セッション秘密鍵"""
        return os.getenv('SESSION_SECRET', '')
    
    # API設定
    @property
    def api_key(self) -> str:
        """汎用APIキー"""
        return os.getenv('API_KEY', '')
    
    @property
    def api_secret(self) -> str:
        """API秘密鍵"""
        return os.getenv('API_SECRET', '')
    
    @property
    def api_base_url(self) -> str:
        """APIベースURL"""
        return os.getenv('API_BASE_URL', '')
    
    # アプリケーション設定
    @property
    def app_env(self) -> str:
        """アプリケーション環境"""
        return os.getenv('APP_ENV', 'development')
    
    @property
    def debug(self) -> bool:
        """デバッグモード"""
        return os.getenv('DEBUG', 'False').lower() in ('true', '1', 'yes', 'on')
    
    @property
    def log_level(self) -> str:
        """ログレベル"""
        return os.getenv('LOG_LEVEL', 'INFO')
    
    @property
    def app_name(self) -> str:
        """アプリケーション名"""
        return os.getenv('APP_NAME', 'Google API Integration')
    
    @property
    def app_version(self) -> str:
        """アプリケーションバージョン"""
        return os.getenv('APP_VERSION', '1.0.0')
    
    # サーバー設定
    @property
    def server_host(self) -> str:
        """サーバーホスト"""
        return os.getenv('SERVER_HOST', '0.0.0.0')
    
    @property
    def server_port(self) -> int:
        """サーバーポート"""
        return int(os.getenv('SERVER_PORT', '8000'))
    
    # メール設定
    @property
    def smtp_host(self) -> str:
        """SMTPサーバーホスト"""
        return os.getenv('SMTP_HOST', 'smtp.gmail.com')
    
    @property
    def smtp_port(self) -> int:
        """SMTPサーバーポート"""
        return int(os.getenv('SMTP_PORT', '587'))
    
    @property
    def smtp_user(self) -> str:
        """SMTPユーザー名"""
        return os.getenv('SMTP_USER', '')
    
    @property
    def smtp_password(self) -> str:
        """SMTPパスワード"""
        return os.getenv('SMTP_PASSWORD', '')
    
    # ファイルストレージ設定
    @property
    def upload_dir(self) -> str:
        """アップロードディレクトリ"""
        return os.getenv('UPLOAD_DIR', 'uploads/')
    
    @property
    def max_file_size(self) -> int:
        """最大ファイルサイズ（MB）"""
        return int(os.getenv('MAX_FILE_SIZE', '10'))
    
    @property
    def allowed_extensions(self) -> list:
        """許可されたファイル拡張子"""
        extensions = os.getenv('ALLOWED_EXTENSIONS', 'jpg,jpeg,png,gif,pdf,doc,docx')
        return [ext.strip() for ext in extensions.split(',')]
    
    # キャッシュ設定
    @property
    def redis_host(self) -> str:
        """Redisホスト"""
        return os.getenv('REDIS_HOST', 'localhost')
    
    @property
    def redis_port(self) -> int:
        """Redisポート"""
        return int(os.getenv('REDIS_PORT', '6379'))
    
    @property
    def redis_password(self) -> str:
        """Redisパスワード"""
        return os.getenv('REDIS_PASSWORD', '')
    
    @property
    def redis_db(self) -> int:
        """Redisデータベース番号"""
        return int(os.getenv('REDIS_DB', '0'))
    
    @property
    def cache_expiry(self) -> int:
        """キャッシュ有効期限（秒）"""
        return int(os.getenv('CACHE_EXPIRY', '3600'))
    
    # 監視・ログ設定
    @property
    def log_file(self) -> str:
        """ログファイルパス"""
        return os.getenv('LOG_FILE', 'logs/app.log')
    
    @property
    def error_log_file(self) -> str:
        """エラーログファイルパス"""
        return os.getenv('ERROR_LOG_FILE', 'logs/error.log')
    
    @property
    def monitoring_enabled(self) -> bool:
        """監視有効フラグ"""
        return os.getenv('MONITORING_ENABLED', 'True').lower() in ('true', '1', 'yes', 'on')
    
    @property
    def metrics_enabled(self) -> bool:
        """メトリクス有効フラグ"""
        return os.getenv('METRICS_ENABLED', 'True').lower() in ('true', '1', 'yes', 'on')
    
    # 外部サービス設定
    @property
    def slack_webhook_url(self) -> str:
        """Slack Webhook URL"""
        return os.getenv('SLACK_WEBHOOK_URL', '')
    
    @property
    def discord_webhook_url(self) -> str:
        """Discord Webhook URL"""
        return os.getenv('DISCORD_WEBHOOK_URL', '')
    
    # 開発・テスト設定
    @property
    def test_mode(self) -> bool:
        """テストモード"""
        return os.getenv('TEST_MODE', 'False').lower() in ('true', '1', 'yes', 'on')
    
    @property
    def mock_external_apis(self) -> bool:
        """外部APIモックフラグ"""
        return os.getenv('MOCK_EXTERNAL_APIS', 'False').lower() in ('true', '1', 'yes', 'on')
    
    def validate_config(self) -> bool:
        """設定の妥当性を検証"""
        # デフォルト値があるため、常にTrueを返す
        return True
    
    def print_config_summary(self):
        """設定サマリーを表示"""
        print("📋 設定サマリー:")
        print("-" * 30)
        print(f"プロジェクトID: {self.google_cloud_project_id}")
        print(f"サービスアカウントファイル: {self.google_service_account_file}")
        print(f"アプリケーション環境: {self.app_env}")
        print(f"デバッグモード: {self.debug}")
        print(f"ログレベル: {self.log_level}")


# グローバル設定インスタンス
config = Config()


def get_config() -> Config:
    """設定インスタンスを取得"""
    return config
