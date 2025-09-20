1
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Googleドキュメント作成プログラムの使用例
"""

from google_docs_creator import GoogleDocsCreator
from config import get_config
import os


def sample_basic_usage():
    """基本的な使用例"""
    print("=== 基本的な使用例 ===")
    
    # 設定を取得
    config = get_config()
    
    # 認証ファイルが存在するかチェック
    if not os.path.exists(config.google_service_account_file):
        print(f"認証ファイルが見つかりません: {config.google_service_account_file}")
        print("認証ファイルが正しい場所にあることを確認してください。")
        return
    
    try:
        # GoogleDocsCreatorインスタンスを作成
        docs_creator = GoogleDocsCreator()
        
        # 新しいドキュメントを作成
        document_id = docs_creator.create_document("サンプルドキュメント")
        
        # 基本的なテキストを挿入
        docs_creator.insert_text(document_id, "これは基本的なテキストです。\n\n")
        
        # フォーマットされたテキストを挿入
        docs_creator.insert_formatted_text(
            document_id, 
            "見出し: 重要な情報\n", 
            bold=True,
            font_size=16
        )
        
        docs_creator.insert_formatted_text(
            document_id, 
            "これは斜体のテキストです。\n", 
            italic=True
        )
        
        docs_creator.insert_text(document_id, "\nプログラムの実行が完了しました！")
        
    except Exception as e:
        print(f"エラーが発生しました: {e}")


def sample_document_with_content():
    """より詳細なコンテンツを含むドキュメントの作成例"""
    print("\n=== 詳細なコンテンツの例 ===")
    
    # 設定を取得
    config = get_config()
    
    if not os.path.exists(config.google_service_account_file):
        print(f"認証ファイルが見つかりません: {config.google_service_account_file}")
        return
    
    try:
        docs_creator = GoogleDocsCreator()
        
        # ドキュメントを作成
        document_id = docs_creator.create_document("レポート - Python API使用例")
        
        # タイトル
        docs_creator.insert_formatted_text(
            document_id, 
            "Python Google Docs API 使用レポート\n", 
            bold=True,
            font_size=20
        )
        
        # 日付
        docs_creator.insert_text(document_id, f"作成日: {__import__('datetime').datetime.now().strftime('%Y年%m月%d日')}\n\n")
        
        # セクション1
        docs_creator.insert_formatted_text(
            document_id, 
            "1. 概要\n", 
            bold=True,
            font_size=14
        )
        docs_creator.insert_text(document_id, "このドキュメントは、Pythonを使用してGoogle Docs APIでドキュメントを作成し、テキストを挿入する方法を示しています。\n\n")
        
        # セクション2
        docs_creator.insert_formatted_text(
            document_id, 
            "2. 主な機能\n", 
            bold=True,
            font_size=14
        )
        docs_creator.insert_text(document_id, "• 新しいドキュメントの作成\n")
        docs_creator.insert_text(document_id, "• プレーンテキストの挿入\n")
        docs_creator.insert_text(document_id, "• フォーマットされたテキストの挿入（太字、斜体、フォントサイズ）\n\n")
        
        # セクション3
        docs_creator.insert_formatted_text(
            document_id, 
            "3. 技術仕様\n", 
            bold=True,
            font_size=14
        )
        docs_creator.insert_text(document_id, "• 使用言語: Python 3\n")
        docs_creator.insert_text(document_id, "• API: Google Docs API v1\n")
        docs_creator.insert_text(document_id, "• 認証方式: サービスアカウント\n\n")
        
        # 結論
        docs_creator.insert_formatted_text(
            document_id, 
            "4. 結論\n", 
            bold=True,
            font_size=14
        )
        docs_creator.insert_text(document_id, "Google Docs APIを使用することで、プログラムからドキュメントを自動的に作成・編集することができます。\n")
        docs_creator.insert_text(document_id, "これにより、レポート生成やドキュメント管理の自動化が可能になります。\n\n")
        
        docs_creator.insert_text(document_id, "---\n")
        docs_creator.insert_text(document_id, "このドキュメントは自動的に生成されました。")
        
        print("詳細なドキュメントが作成されました！")
        
    except Exception as e:
        print(f"エラーが発生しました: {e}")


if __name__ == "__main__":
    print("Googleドキュメント作成プログラムの使用例")
    print("=" * 50)
    
    # 基本的な使用例
    sample_basic_usage()
    
    # 詳細なコンテンツの例
    sample_document_with_content()
    
    print("\n使用例の実行が完了しました。")
    print("認証ファイルは既に設定済みです。")
