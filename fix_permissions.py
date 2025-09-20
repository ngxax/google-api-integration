#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Google Docs API権限修正プログラム
403エラーを解決するための手順を自動化します
"""

import os
import json
import webbrowser
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from config import get_config


def open_google_cloud_console():
    """Google Cloud Consoleを自動で開く"""
    print("🌐 Google Cloud Consoleを開いています...")
    
    # Google Cloud ConsoleのURL
    project_id = "tranquil-marker-452708-i1"
    console_url = f"https://console.cloud.google.com/apis/library/docs.googleapis.com?project={project_id}"
    
    try:
        webbrowser.open(console_url)
        print(f"✅ Google Cloud Consoleが開きました: {console_url}")
        return True
    except Exception as e:
        print(f"❌ ブラウザを開けませんでした: {e}")
        print(f"手動で以下のURLにアクセスしてください: {console_url}")
        return False


def check_api_status():
    """APIの状態をチェック"""
    print("🔍 Google Docs APIの状態をチェックしています...")
    
    config = get_config()
    credentials_file = config.google_service_account_file
    
    try:
        credentials = service_account.Credentials.from_service_account_file(
            credentials_file,
            scopes=['https://www.googleapis.com/auth/documents']
        )
        
        # Service Management APIを使用してAPIの状態をチェック
        service = build('serviceusage', 'v1', credentials=credentials)
        
        # Google Docs APIの状態を確認
        name = f"projects/tranquil-marker-452708-i1/services/docs.googleapis.com"
        
        try:
            response = service.services().get(name=name).execute()
            state = response.get('state', 'UNKNOWN')
            
            if state == 'ENABLED':
                print("✅ Google Docs APIは有効化されています")
                return True
            else:
                print(f"❌ Google Docs APIの状態: {state}")
                print("Google Docs APIを有効化する必要があります")
                return False
                
        except HttpError as e:
            if e.resp.status == 404:
                print("❌ Google Docs APIが見つかりません（有効化されていません）")
                return False
            else:
                print(f"❌ API状態チェックエラー: {e}")
                return False
                
    except Exception as e:
        print(f"❌ サービス構築エラー: {e}")
        return False


def create_test_document():
    """テストドキュメントを作成して権限をテスト"""
    print("📝 テストドキュメントを作成しています...")
    
    config = get_config()
    credentials_file = config.google_service_account_file
    
    try:
        credentials = service_account.Credentials.from_service_account_file(
            credentials_file,
            scopes=['https://www.googleapis.com/auth/documents']
        )
        
        service = build('docs', 'v1', credentials=credentials)
        
        # テストドキュメントを作成
        document = {
            'title': '権限テストドキュメント - 修正後'
        }
        
        doc = service.documents().create(body=document).execute()
        document_id = doc.get('documentId')
        
        print(f"✅ テストドキュメントが正常に作成されました！")
        print(f"📄 ドキュメントID: {document_id}")
        print(f"🔗 URL: https://docs.google.com/document/d/{document_id}/edit")
        
        # テキストを追加してテスト
        requests = [
            {
                'insertText': {
                    'location': {
                        'index': 1,
                    },
                    'text': '権限修正が成功しました！\n\nこのドキュメントは自動的に作成されました。\n'
                }
            }
        ]
        
        result = service.documents().batchUpdate(
            documentId=document_id, body={'requests': requests}
        ).execute()
        
        print("✅ テキストの挿入も成功しました！")
        print("🎉 Google Docs APIが正常に動作しています。")
        
        return True
        
    except HttpError as error:
        print(f"❌ ドキュメント作成エラー: {error}")
        
        if error.resp.status == 403:
            print("\n🔍 まだ権限エラーが発生しています。")
            print("以下の手順を確認してください:")
            print("1. Google Cloud ConsoleでGoogle Docs APIが有効化されているか")
            print("2. サービスアカウントに適切な権限が付与されているか")
            print("3. プロジェクトの課金設定が有効になっているか")
        
        return False
        
    except Exception as e:
        print(f"❌ 予期しないエラー: {e}")
        return False


def show_manual_steps():
    """手動での修正手順を表示"""
    print("\n📋 手動での修正手順")
    print("=" * 50)
    print("1. Google Cloud Consoleにアクセス:")
    print("   https://console.cloud.google.com/")
    print()
    print("2. プロジェクトを選択:")
    print("   プロジェクトID: tranquil-marker-452708-i1")
    print()
    print("3. Google Docs APIを有効化:")
    print("   a) 左側メニューから 'APIとサービス' > 'ライブラリ' をクリック")
    print("   b) 検索ボックスに 'Google Docs API' と入力")
    print("   c) 'Google Docs API' をクリック")
    print("   d) '有効にする' ボタンをクリック")
    print()
    print("4. サービスアカウントの権限を確認:")
    print("   a) 左側メニューから 'IAMと管理' > 'IAM' をクリック")
    print("   b) 'test-862@tranquil-marker-452708-i1.iam.gserviceaccount.com' を検索")
    print("   c) 権限に 'Google Docs API' が含まれているか確認")
    print()
    print("5. 必要に応じて権限を追加:")
    print("   a) サービスアカウントの行の '編集' ボタンをクリック")
    print("   b) '別のロールを追加' をクリック")
    print("   c) 'Google Docs API' 関連の権限を追加")
    print()
    print("6. 課金設定を確認:")
    print("   a) '課金' メニューをクリック")
    print("   b) 課金アカウントが有効になっているか確認")


def main():
    """メイン関数"""
    print("🔧 Google Docs API権限修正ツール")
    print("=" * 60)
    
    # 1. APIの状態をチェック
    api_enabled = check_api_status()
    
    if not api_enabled:
        print("\n🚨 Google Docs APIが有効化されていません")
        
        # Google Cloud Consoleを開く
        if open_google_cloud_console():
            print("\n⏳ Google Cloud ConsoleでGoogle Docs APIを有効化してください")
            print("有効化が完了したら、Enterキーを押してください...")
            input()
        
        # 再度APIの状態をチェック
        print("\n🔄 APIの状態を再チェックしています...")
        api_enabled = check_api_status()
    
    if api_enabled:
        print("\n✅ Google Docs APIが有効化されています")
        
        # テストドキュメントを作成
        success = create_test_document()
        
        if success:
            print("\n🎉 権限修正が完了しました！")
            print("これで元のプログラムが正常に動作するはずです。")
        else:
            print("\n❌ まだ問題が残っています")
            show_manual_steps()
    else:
        print("\n❌ Google Docs APIの有効化に失敗しました")
        show_manual_steps()
    
    print("\n" + "=" * 60)
    print("修正手順完了")


if __name__ == "__main__":
    main()

