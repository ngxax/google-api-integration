#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
対話型Googleドキュメント作成システム
コマンドラインから対話的にドキュメントを作成・編集できます
"""

import os
import sys
import json
from datetime import datetime
from google_docs_creator import GoogleDocsCreator
from config import get_config


class InteractiveDocsCreator:
    """対話型ドキュメント作成システム"""
    
    def __init__(self, credentials_file_path=None):
        """
        初期化
        
        Args:
            credentials_file_path (str, optional): サービスアカウントのJSON認証ファイルのパス
                                                  指定しない場合は環境変数から取得
        """
        self.config = get_config()
        self.credentials_file_path = credentials_file_path or self.config.google_service_account_file
        self.docs_creator = None
        self.current_document_id = None
        self.current_document_title = None
        self.session_data = {
            'documents_created': [],
            'session_start': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
        
        self._initialize_docs_creator()
    
    def _initialize_docs_creator(self):
        """GoogleDocsCreatorを初期化"""
        try:
            self.docs_creator = GoogleDocsCreator(self.credentials_file_path)
            print("✅ Google Docs APIに接続しました。")
        except Exception as e:
            print(f"❌ 認証エラー: {e}")
            print("サービスアカウントの認証ファイルを確認してください。")
            sys.exit(1)
    
    def show_welcome(self):
        """ウェルカムメッセージを表示"""
        print("\n" + "="*60)
        print("📝 対話型Googleドキュメント作成システム")
        print("="*60)
        print("このシステムを使用してGoogleドキュメントを対話的に作成・編集できます。")
        print("コマンド一覧を表示するには 'help' または 'h' と入力してください。")
        print("="*60)
    
    def show_help(self):
        """ヘルプメッセージを表示"""
        print("\n📋 利用可能なコマンド:")
        print("-" * 40)
        print("📄 ドキュメント操作:")
        print("  new <タイトル>     - 新しいドキュメントを作成")
        print("  open <ドキュメントID> - 既存のドキュメントを開く")
        print("  info              - 現在のドキュメント情報を表示")
        print("  list              - 作成したドキュメント一覧を表示")
        
        print("\n✏️  テキスト操作:")
        print("  add <テキスト>    - テキストを追加")
        print("  title <テキスト>  - タイトルとしてテキストを追加（太字・大サイズ）")
        print("  heading <テキスト> - 見出しとしてテキストを追加（太字）")
        print("  bold <テキスト>   - 太字でテキストを追加")
        print("  italic <テキスト> - 斜体でテキストを追加")
        print("  large <テキスト>  - 大きなフォントサイズでテキストを追加")
        
        print("\n🔧 システム操作:")
        print("  help, h           - このヘルプを表示")
        print("  quit, q, exit     - システムを終了")
        print("  clear             - 画面をクリア")
        print("  status            - セッション情報を表示")
        
        print("\n💡 使用例:")
        print("  new 私のレポート")
        print("  title 重要な報告書")
        print("  heading 1. 概要")
        print("  add これは重要な内容です。")
        print("  bold 強調したい部分")
    
    def show_status(self):
        """セッション情報を表示"""
        print("\n📊 セッション情報:")
        print("-" * 30)
        print(f"開始時刻: {self.session_data['session_start']}")
        print(f"作成したドキュメント数: {len(self.session_data['documents_created'])}")
        
        if self.current_document_id:
            print(f"現在のドキュメント: {self.current_document_title}")
            print(f"ドキュメントID: {self.current_document_id}")
            print(f"URL: https://docs.google.com/document/d/{self.current_document_id}/edit")
        else:
            print("現在開いているドキュメント: なし")
    
    def show_document_list(self):
        """作成したドキュメント一覧を表示"""
        if not self.session_data['documents_created']:
            print("📝 まだドキュメントが作成されていません。")
            return
        
        print("\n📋 作成したドキュメント一覧:")
        print("-" * 50)
        for i, doc_info in enumerate(self.session_data['documents_created'], 1):
            print(f"{i}. {doc_info['title']}")
            print(f"   ID: {doc_info['document_id']}")
            print(f"   作成時刻: {doc_info['created_at']}")
            print(f"   URL: https://docs.google.com/document/d/{doc_info['document_id']}/edit")
            print()
    
    def create_new_document(self, title):
        """新しいドキュメントを作成"""
        try:
            document_id = self.docs_creator.create_document(title)
            self.current_document_id = document_id
            self.current_document_title = title
            
            # セッションデータに追加
            self.session_data['documents_created'].append({
                'title': title,
                'document_id': document_id,
                'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            })
            
            print(f"✅ ドキュメント '{title}' が作成されました。")
            print(f"📄 ドキュメントID: {document_id}")
            print(f"🔗 URL: https://docs.google.com/document/d/{document_id}/edit")
            
        except Exception as e:
            print(f"❌ ドキュメント作成エラー: {e}")
    
    def open_document(self, document_id):
        """既存のドキュメントを開く"""
        try:
            doc_info = self.docs_creator.get_document_info(document_id)
            self.current_document_id = document_id
            self.current_document_title = doc_info.get('title', '不明')
            
            print(f"✅ ドキュメント '{self.current_document_title}' を開きました。")
            print(f"📄 ドキュメントID: {document_id}")
            
        except Exception as e:
            print(f"❌ ドキュメントを開けませんでした: {e}")
    
    def add_text(self, text, format_type="normal"):
        """テキストを追加"""
        if not self.current_document_id:
            print("❌ まずドキュメントを作成または開いてください。")
            return
        
        try:
            if format_type == "title":
                self.docs_creator.insert_formatted_text(
                    self.current_document_id, 
                    f"{text}\n", 
                    bold=True, 
                    font_size=18
                )
            elif format_type == "heading":
                self.docs_creator.insert_formatted_text(
                    self.current_document_id, 
                    f"{text}\n", 
                    bold=True, 
                    font_size=14
                )
            elif format_type == "bold":
                self.docs_creator.insert_formatted_text(
                    self.current_document_id, 
                    f"{text}\n", 
                    bold=True
                )
            elif format_type == "italic":
                self.docs_creator.insert_formatted_text(
                    self.current_document_id, 
                    f"{text}\n", 
                    italic=True
                )
            elif format_type == "large":
                self.docs_creator.insert_formatted_text(
                    self.current_document_id, 
                    f"{text}\n", 
                    font_size=16
                )
            else:  # normal
                self.docs_creator.insert_text(self.current_document_id, f"{text}\n")
            
            print(f"✅ テキストが追加されました: '{text}'")
            
        except Exception as e:
            print(f"❌ テキスト追加エラー: {e}")
    
    def show_current_document_info(self):
        """現在のドキュメント情報を表示"""
        if not self.current_document_id:
            print("❌ 現在開いているドキュメントがありません。")
            return
        
        try:
            doc_info = self.docs_creator.get_document_info(self.current_document_id)
            print(f"\n📄 現在のドキュメント情報:")
            print("-" * 30)
            print(f"タイトル: {doc_info.get('title', '不明')}")
            print(f"ドキュメントID: {self.current_document_id}")
            print(f"URL: https://docs.google.com/document/d/{self.current_document_id}/edit")
            
        except Exception as e:
            print(f"❌ ドキュメント情報取得エラー: {e}")
    
    def parse_command(self, command_line):
        """コマンドを解析して実行"""
        parts = command_line.strip().split(' ', 1)
        command = parts[0].lower()
        argument = parts[1] if len(parts) > 1 else ""
        
        if command in ['help', 'h']:
            self.show_help()
        
        elif command in ['quit', 'q', 'exit']:
            print("👋 システムを終了します。お疲れ様でした！")
            return False
        
        elif command == 'clear':
            os.system('clear' if os.name == 'posix' else 'cls')
        
        elif command == 'status':
            self.show_status()
        
        elif command == 'list':
            self.show_document_list()
        
        elif command == 'info':
            self.show_current_document_info()
        
        elif command == 'new':
            if not argument:
                print("❌ ドキュメントタイトルを指定してください。例: new 私のレポート")
            else:
                self.create_new_document(argument)
        
        elif command == 'open':
            if not argument:
                print("❌ ドキュメントIDを指定してください。例: open 1ABC2DEF3GHI")
            else:
                self.open_document(argument)
        
        elif command == 'add':
            if not argument:
                print("❌ 追加するテキストを指定してください。例: add こんにちは")
            else:
                self.add_text(argument, "normal")
        
        elif command == 'title':
            if not argument:
                print("❌ タイトルテキストを指定してください。例: title 重要な報告書")
            else:
                self.add_text(argument, "title")
        
        elif command == 'heading':
            if not argument:
                print("❌ 見出しテキストを指定してください。例: heading 1. 概要")
            else:
                self.add_text(argument, "heading")
        
        elif command == 'bold':
            if not argument:
                print("❌ 太字にするテキストを指定してください。例: bold 重要な部分")
            else:
                self.add_text(argument, "bold")
        
        elif command == 'italic':
            if not argument:
                print("❌ 斜体にするテキストを指定してください。例: italic 引用部分")
            else:
                self.add_text(argument, "italic")
        
        elif command == 'large':
            if not argument:
                print("❌ 大きなフォントにするテキストを指定してください。例: large 強調したい部分")
            else:
                self.add_text(argument, "large")
        
        else:
            print(f"❌ 不明なコマンド: {command}")
            print("💡 'help' と入力して利用可能なコマンドを確認してください。")
        
        return True
    
    def run(self):
        """メインループを実行"""
        self.show_welcome()
        
        while True:
            try:
                # プロンプトを表示
                if self.current_document_id:
                    prompt = f"\n📝 [{self.current_document_title}] > "
                else:
                    prompt = "\n📝 [ドキュメントなし] > "
                
                command_line = input(prompt).strip()
                
                if not command_line:
                    continue
                
                # コマンドを実行
                if not self.parse_command(command_line):
                    break
                    
            except KeyboardInterrupt:
                print("\n\n👋 Ctrl+Cが押されました。システムを終了します。")
                break
            except EOFError:
                print("\n\n👋 入力が終了しました。システムを終了します。")
                break
            except Exception as e:
                print(f"❌ 予期しないエラーが発生しました: {e}")
        
        # 終了時のサマリー
        print(f"\n📊 セッションサマリー:")
        print(f"作成したドキュメント数: {len(self.session_data['documents_created'])}")
        if self.session_data['documents_created']:
            print("作成したドキュメント:")
            for doc in self.session_data['documents_created']:
                print(f"  - {doc['title']} (ID: {doc['document_id']})")


def main():
    """メイン関数"""
    print("🚀 対話型Googleドキュメント作成システムを開始します...")
    
    # 設定を取得
    config = get_config()
    
    # 設定の妥当性を検証
    if not config.validate_config():
        return
    
    # 設定サマリーを表示
    config.print_config_summary()
    
    # 認証ファイルが存在するかチェック
    if not os.path.exists(config.google_service_account_file):
        print(f"❌ 認証ファイルが見つかりません: {config.google_service_account_file}")
        print("認証ファイルが正しい場所にあることを確認してください。")
        return
    
    try:
        # 対話型システムを開始
        interactive_system = InteractiveDocsCreator()
        interactive_system.run()
        
    except Exception as e:
        print(f"❌ システム初期化エラー: {e}")


if __name__ == "__main__":
    main()
