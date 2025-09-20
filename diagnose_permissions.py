#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Google Docs API権限診断プログラム
403エラーの原因を特定し、解決策を提示します
"""

import os
import json
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from config import get_config


def diagnose_permissions():
    """権限を診断し、問題を特定"""
    print("🔍 Google Docs API権限診断を開始します...")
    print("=" * 60)
    
    config = get_config()
    credentials_file = config.google_service_account_file
    
    # 1. 認証ファイルの存在確認
    print("1️⃣ 認証ファイルの確認...")
    if not os.path.exists(credentials_file):
        print("❌ 認証ファイルが見つかりません")
        return False
    else:
        print("✅ 認証ファイルが存在します")
    
    # 2. 認証ファイルの内容確認
    print("\n2️⃣ 認証ファイルの内容確認...")
    try:
        with open(credentials_file, 'r') as f:
            cred_data = json.load(f)
        
        print(f"✅ プロジェクトID: {cred_data.get('project_id')}")
        print(f"✅ サービスアカウント: {cred_data.get('client_email')}")
        print(f"✅ タイプ: {cred_data.get('type')}")
        
    except Exception as e:
        print(f"❌ 認証ファイルの読み込みエラー: {e}")
        return False
    
    # 3. Google Docs APIへの接続テスト
    print("\n3️⃣ Google Docs API接続テスト...")
    try:
        credentials = service_account.Credentials.from_service_account_file(
            credentials_file,
            scopes=['https://www.googleapis.com/auth/documents']
        )
        
        service = build('docs', 'v1', credentials=credentials)
        print("✅ Google Docs APIサービスが構築されました")
        
    except Exception as e:
        print(f"❌ Google Docs APIサービス構築エラー: {e}")
        return False
    
    # 4. ドキュメント作成テスト
    print("\n4️⃣ ドキュメント作成テスト...")
    try:
        document = {
            'title': '権限テストドキュメント'
        }
        
        doc = service.documents().create(body=document).execute()
        document_id = doc.get('documentId')
        
        print(f"✅ ドキュメントが正常に作成されました")
        print(f"📄 ドキュメントID: {document_id}")
        print(f"🔗 URL: https://docs.google.com/document/d/{document_id}/edit")
        
        # 作成したテストドキュメントを削除（オプション）
        print("🧹 テストドキュメントを削除します...")
        # 注意: Google Docs APIにはドキュメント削除機能がないため、手動で削除する必要があります
        
        return True
        
    except HttpError as error:
        print(f"❌ ドキュメント作成エラー: {error}")
        
        # エラーの詳細分析
        if error.resp.status == 403:
            print("\n🔍 403エラーの詳細分析:")
            print("このエラーは以下の原因が考えられます:")
            print("1. Google Docs APIが有効化されていない")
            print("2. サービスアカウントにGoogle Docs APIの権限が付与されていない")
            print("3. プロジェクトでGoogle Docs APIが利用できない状態")
            
            print("\n🛠️ 解決策:")
            print("1. Google Cloud Console (https://console.cloud.google.com/) にアクセス")
            print("2. プロジェクト 'tranquil-marker-452708-i1' を選択")
            print("3. 'APIとサービス' > 'ライブラリ' で 'Google Docs API' を検索して有効化")
            print("4. 'IAMと管理' > 'IAM' でサービスアカウント 'test-862@tranquil-marker-452708-i1.iam.gserviceaccount.com' の権限を確認")
            print("5. 必要に応じて 'Google Docs API' の権限を付与")
            
        elif error.resp.status == 404:
            print("❌ APIエンドポイントが見つかりません")
        else:
            print(f"❌ その他のHTTPエラー: {error.resp.status}")
        
        return False
        
    except Exception as e:
        print(f"❌ 予期しないエラー: {e}")
        return False


def show_setup_guide():
    """セットアップガイドを表示"""
    print("\n📋 Google Docs API設定ガイド")
    print("=" * 50)
    print("1. Google Cloud Consoleにアクセス:")
    print("   https://console.cloud.google.com/")
    print()
    print("2. プロジェクトを選択:")
    print("   プロジェクトID: tranquil-marker-452708-i1")
    print()
    print("3. Google Docs APIを有効化:")
    print("   a) 'APIとサービス' > 'ライブラリ' をクリック")
    print("   b) 'Google Docs API' を検索")
    print("   c) '有効にする' をクリック")
    print()
    print("4. サービスアカウントの権限を確認:")
    print("   a) 'IAMと管理' > 'IAM' をクリック")
    print("   b) 'test-862@tranquil-marker-452708-i1.iam.gserviceaccount.com' を検索")
    print("   c) 権限に 'Google Docs API' が含まれているか確認")
    print()
    print("5. 必要に応じて権限を追加:")
    print("   a) サービスアカウントをクリック")
    print("   b) '編集' をクリック")
    print("   c) '別のロールを追加' で 'Google Docs API' 関連の権限を追加")


def main():
    """メイン関数"""
    print("🚀 Google Docs API権限診断ツール")
    print("=" * 60)
    
    # 権限診断を実行
    success = diagnose_permissions()
    
    if not success:
        print("\n❌ 診断結果: 問題が検出されました")
        show_setup_guide()
    else:
        print("\n✅ 診断結果: すべて正常です")
        print("Google Docs APIが正常に動作しています。")
    
    print("\n" + "=" * 60)
    print("診断完了")


if __name__ == "__main__":
    main()

