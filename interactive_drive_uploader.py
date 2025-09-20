#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Google Drive 対話型ファイルアップローダー
ユーザーが対話的にファイルをGoogleドライブにアップロードできるシステムです。
"""

import os
import sys
from pathlib import Path
from google_drive_client import GoogleDriveClient


class InteractiveDriveUploader:
    """対話型Google Driveアップローダー"""
    
    def __init__(self, credentials_file: str):
        """
        初期化
        
        Args:
            credentials_file (str): サービスアカウントの認証ファイルパス
        """
        self.credentials_file = credentials_file
        self.drive_client = None
        self.current_folder_id = None
        
    def start(self):
        """対話型システムを開始"""
        print("🚀 Google Drive 対話型ファイルアップローダー")
        print("=" * 50)
        
        try:
            # Google Drive クライアントの初期化
            print("🔐 Google Drive API認証中...")
            self.drive_client = GoogleDriveClient(self.credentials_file)
            print("✅ 認証完了！")
            print()
            
            # メインメニューの表示
            self._show_main_menu()
            
        except Exception as e:
            print(f"❌ 初期化エラー: {e}")
            return
    
    def _show_main_menu(self):
        """メインメニューを表示"""
        while True:
            print("\n📋 メインメニュー")
            print("-" * 20)
            print("1. ファイルをアップロード")
            print("2. テキストファイルを作成・アップロード")
            print("3. フォルダを作成")
            print("4. ファイル一覧を表示")
            print("5. 現在のフォルダを変更")
            print("6. ファイル情報を表示")
            print("0. 終了")
            print()
            
            choice = input("選択してください (0-6): ").strip()
            
            if choice == "1":
                self._upload_file()
            elif choice == "2":
                self._create_and_upload_text()
            elif choice == "3":
                self._create_folder()
            elif choice == "4":
                self._list_files()
            elif choice == "5":
                self._change_folder()
            elif choice == "6":
                self._show_file_info()
            elif choice == "0":
                print("👋 アプリケーションを終了します。")
                break
            else:
                print("❌ 無効な選択です。0-6の数字を入力してください。")
    
    def _upload_file(self):
        """ファイルアップロード処理"""
        print("\n📤 ファイルアップロード")
        print("-" * 20)
        
        # ファイルパスの入力
        file_path = input("アップロードするファイルのパスを入力してください: ").strip()
        
        if not file_path:
            print("❌ ファイルパスが入力されていません。")
            return
        
        # ファイルの存在確認
        if not os.path.exists(file_path):
            print(f"❌ ファイルが見つかりません: {file_path}")
            return
        
        # ファイル名の変更確認
        original_name = os.path.basename(file_path)
        new_name = input(f"アップロード後のファイル名 (Enterで '{original_name}' のまま): ").strip()
        if not new_name:
            new_name = original_name
        
        # フォルダIDの確認
        folder_id = self.current_folder_id
        if folder_id:
            print(f"📁 アップロード先: 現在のフォルダ (ID: {folder_id})")
            change_folder = input("フォルダを変更しますか？ (y/N): ").strip().lower()
            if change_folder == 'y':
                folder_id = self._get_folder_id()
        else:
            print("📁 アップロード先: ルートフォルダ")
            change_folder = input("特定のフォルダにアップロードしますか？ (y/N): ").strip().lower()
            if change_folder == 'y':
                folder_id = self._get_folder_id()
        
        # アップロード実行
        print(f"\n📤 アップロード開始...")
        result = self.drive_client.upload_file(file_path, folder_id, new_name)
        
        if result['success']:
            print(f"✅ アップロード成功！")
            print(f"   📄 ファイル名: {result['file_name']}")
            print(f"   📁 ファイルID: {result['file_id']}")
            print(f"   🔗 リンク: {result['web_view_link']}")
        else:
            print(f"❌ アップロード失敗: {result['error']}")
    
    def _create_and_upload_text(self):
        """テキストファイル作成・アップロード処理"""
        print("\n📝 テキストファイル作成・アップロード")
        print("-" * 30)
        
        # ファイル名の入力
        file_name = input("ファイル名を入力してください (例: memo.txt): ").strip()
        if not file_name:
            print("❌ ファイル名が入力されていません。")
            return
        
        # テキスト内容の入力
        print("テキスト内容を入力してください (複数行可、空行で終了):")
        lines = []
        while True:
            line = input()
            if line.strip() == "":
                break
            lines.append(line)
        
        if not lines:
            print("❌ テキスト内容が入力されていません。")
            return
        
        content = "\n".join(lines)
        
        # MIMEタイプの選択
        print("\nMIMEタイプを選択してください:")
        print("1. text/plain (プレーンテキスト)")
        print("2. text/markdown (Markdown)")
        print("3. application/json (JSON)")
        print("4. text/html (HTML)")
        
        mime_choice = input("選択 (1-4, デフォルト: 1): ").strip()
        mime_types = {
            "1": "text/plain",
            "2": "text/markdown", 
            "3": "application/json",
            "4": "text/html"
        }
        mime_type = mime_types.get(mime_choice, "text/plain")
        
        # フォルダIDの確認
        folder_id = self.current_folder_id
        if folder_id:
            print(f"📁 アップロード先: 現在のフォルダ (ID: {folder_id})")
            change_folder = input("フォルダを変更しますか？ (y/N): ").strip().lower()
            if change_folder == 'y':
                folder_id = self._get_folder_id()
        else:
            print("📁 アップロード先: ルートフォルダ")
            change_folder = input("特定のフォルダにアップロードしますか？ (y/N): ").strip().lower()
            if change_folder == 'y':
                folder_id = self._get_folder_id()
        
        # アップロード実行
        print(f"\n📤 テキストファイルアップロード開始...")
        result = self.drive_client.upload_text_content(content, file_name, folder_id, mime_type)
        
        if result['success']:
            print(f"✅ アップロード成功！")
            print(f"   📄 ファイル名: {result['file_name']}")
            print(f"   📁 ファイルID: {result['file_id']}")
            print(f"   🔗 リンク: {result['web_view_link']}")
        else:
            print(f"❌ アップロード失敗: {result['error']}")
    
    def _create_folder(self):
        """フォルダ作成処理"""
        print("\n📁 フォルダ作成")
        print("-" * 15)
        
        # フォルダ名の入力
        folder_name = input("作成するフォルダ名を入力してください: ").strip()
        if not folder_name:
            print("❌ フォルダ名が入力されていません。")
            return
        
        # 親フォルダの選択
        parent_folder_id = self.current_folder_id
        if parent_folder_id:
            print(f"📁 作成場所: 現在のフォルダ (ID: {parent_folder_id})")
            change_parent = input("親フォルダを変更しますか？ (y/N): ").strip().lower()
            if change_parent == 'y':
                parent_folder_id = self._get_folder_id()
        else:
            print("📁 作成場所: ルートフォルダ")
            change_parent = input("特定のフォルダ内に作成しますか？ (y/N): ").strip().lower()
            if change_parent == 'y':
                parent_folder_id = self._get_folder_id()
        
        # フォルダ作成実行
        print(f"\n📁 フォルダ作成中...")
        result = self.drive_client.create_folder(folder_name, parent_folder_id)
        
        if result['success']:
            print(f"✅ フォルダ作成成功！")
            print(f"   📁 フォルダ名: {result['folder_name']}")
            print(f"   📁 フォルダID: {result['folder_id']}")
            print(f"   🔗 リンク: {result['web_view_link']}")
            
            # 作成したフォルダを現在のフォルダに設定するか確認
            set_current = input("このフォルダを現在の作業フォルダに設定しますか？ (y/N): ").strip().lower()
            if set_current == 'y':
                self.current_folder_id = result['folder_id']
                print(f"✅ 現在の作業フォルダを '{folder_name}' に設定しました。")
        else:
            print(f"❌ フォルダ作成失敗: {result['error']}")
    
    def _list_files(self):
        """ファイル一覧表示処理"""
        print("\n📋 ファイル一覧")
        print("-" * 15)
        
        # 表示件数の入力
        max_results = input("表示する件数 (デフォルト: 10): ").strip()
        try:
            max_results = int(max_results) if max_results else 10
        except ValueError:
            max_results = 10
        
        # フォルダの選択
        folder_id = self.current_folder_id
        if folder_id:
            print(f"📁 表示対象: 現在のフォルダ (ID: {folder_id})")
            change_folder = input("フォルダを変更しますか？ (y/N): ").strip().lower()
            if change_folder == 'y':
                folder_id = self._get_folder_id()
        else:
            print("📁 表示対象: ルートフォルダ")
            change_folder = input("特定のフォルダを表示しますか？ (y/N): ").strip().lower()
            if change_folder == 'y':
                folder_id = self._get_folder_id()
        
        # ファイル一覧取得
        print(f"\n📋 ファイル一覧を取得中...")
        files = self.drive_client.list_files(folder_id, max_results)
        
        if files:
            print(f"\n📄 ファイル一覧 ({len(files)}件):")
            for i, file in enumerate(files, 1):
                print(f"   {i}. {file['name']}")
                print(f"      ID: {file['id']}")
                print(f"      🔗 {file.get('webViewLink', 'N/A')}")
                print()
        else:
            print("📄 ファイルが見つかりませんでした。")
    
    def _change_folder(self):
        """現在のフォルダ変更処理"""
        print("\n📁 現在のフォルダ変更")
        print("-" * 20)
        
        if self.current_folder_id:
            print(f"現在のフォルダID: {self.current_folder_id}")
        
        print("フォルダIDを入力してください (空でルートフォルダに設定):")
        folder_id = input("フォルダID: ").strip()
        
        if not folder_id:
            self.current_folder_id = None
            print("✅ 現在のフォルダをルートフォルダに設定しました。")
        else:
            # フォルダIDの有効性確認
            result = self.drive_client.get_file_info(folder_id)
            if result['success']:
                file_info = result['file_info']
                if file_info.get('mimeType') == 'application/vnd.google-apps.folder':
                    self.current_folder_id = folder_id
                    print(f"✅ 現在のフォルダを '{file_info['name']}' に設定しました。")
                else:
                    print(f"❌ 指定されたIDはフォルダではありません: {file_info['name']}")
            else:
                print(f"❌ 無効なフォルダIDです: {result['error']}")
    
    def _show_file_info(self):
        """ファイル情報表示処理"""
        print("\n📄 ファイル情報表示")
        print("-" * 20)
        
        file_id = input("ファイルIDを入力してください: ").strip()
        if not file_id:
            print("❌ ファイルIDが入力されていません。")
            return
        
        print(f"\n📄 ファイル情報を取得中...")
        result = self.drive_client.get_file_info(file_id)
        
        if result['success']:
            file_info = result['file_info']
            print(f"\n📄 ファイル情報:")
            print(f"   📄 ファイル名: {file_info['name']}")
            print(f"   📁 ファイルID: {file_info['id']}")
            print(f"   📊 サイズ: {file_info.get('size', 'N/A')} bytes")
            print(f"   📝 MIMEタイプ: {file_info.get('mimeType', 'N/A')}")
            print(f"   📅 作成日時: {file_info.get('createdTime', 'N/A')}")
            print(f"   📅 更新日時: {file_info.get('modifiedTime', 'N/A')}")
            print(f"   🔗 リンク: {file_info.get('webViewLink', 'N/A')}")
        else:
            print(f"❌ ファイル情報取得失敗: {result['error']}")
    
    def _get_folder_id(self) -> str:
        """フォルダIDを取得"""
        while True:
            folder_id = input("フォルダIDを入力してください: ").strip()
            if not folder_id:
                print("❌ フォルダIDが入力されていません。")
                continue
            
            # フォルダIDの有効性確認
            result = self.drive_client.get_file_info(folder_id)
            if result['success']:
                file_info = result['file_info']
                if file_info.get('mimeType') == 'application/vnd.google-apps.folder':
                    print(f"✅ フォルダ '{file_info['name']}' を選択しました。")
                    return folder_id
                else:
                    print(f"❌ 指定されたIDはフォルダではありません: {file_info['name']}")
            else:
                print(f"❌ 無効なフォルダIDです: {result['error']}")
            
            retry = input("再試行しますか？ (y/N): ").strip().lower()
            if retry != 'y':
                return None


def main():
    """メイン関数"""
    # 認証ファイルのパス
    from config import get_config
    config = get_config()
    credentials_file = config.google_service_account_file
    
    # 認証ファイルの存在確認
    if not os.path.exists(credentials_file):
        print(f"❌ 認証ファイルが見つかりません: {credentials_file}")
        print("認証ファイルが正しいパスにあることを確認してください。")
        return
    
    # 対話型アップローダーの開始
    uploader = InteractiveDriveUploader(credentials_file)
    uploader.start()


if __name__ == "__main__":
    main()



