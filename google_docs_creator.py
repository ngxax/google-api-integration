#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Googleドキュメント作成・テキスト挿入プログラム
サービスアカウント認証を使用
"""

import os
import json
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from config import get_config


class GoogleDocsCreator:
    """Googleドキュメント作成・編集クラス"""
    
    def __init__(self, credentials_file_path=None):
        """
        初期化
        
        Args:
            credentials_file_path (str, optional): サービスアカウントのJSON認証ファイルのパス
                                                  指定しない場合は環境変数から取得
        """
        config = get_config()
        self.credentials_file_path = credentials_file_path or config.google_service_account_file
        self.service = None
        self._authenticate()
    
    def _authenticate(self):
        """サービスアカウントで認証"""
        try:
            config = get_config()
            # 認証情報を読み込み
            credentials = service_account.Credentials.from_service_account_file(
                self.credentials_file_path,
                scopes=[config.google_docs_scope]
            )
            
            # Google Docs APIサービスを構築
            self.service = build('docs', config.google_docs_api_version, credentials=credentials)
            print("認証が完了しました。")
            
        except Exception as e:
            print(f"認証エラー: {e}")
            raise
    
    def create_document(self, title="新しいドキュメント"):
        """
        新しいGoogleドキュメントを作成
        
        Args:
            title (str): ドキュメントのタイトル
            
        Returns:
            str: 作成されたドキュメントのID
        """
        try:
            # 新しいドキュメントを作成
            document = {
                'title': title
            }
            
            doc = self.service.documents().create(body=document).execute()
            document_id = doc.get('documentId')
            
            print(f"ドキュメント '{title}' が作成されました。")
            print(f"ドキュメントID: {document_id}")
            print(f"URL: https://docs.google.com/document/d/{document_id}/edit")
            
            return document_id
            
        except HttpError as error:
            print(f"ドキュメント作成エラー: {error}")
            raise
    
    def insert_text(self, document_id, text, index=1):
        """
        ドキュメントにテキストを挿入
        
        Args:
            document_id (str): ドキュメントのID
            text (str): 挿入するテキスト
            index (int): 挿入位置（デフォルト: 1）
        """
        try:
            # テキスト挿入のリクエスト
            requests = [
                {
                    'insertText': {
                        'location': {
                            'index': index,
                        },
                        'text': text
                    }
                }
            ]
            
            # リクエストを実行
            result = self.service.documents().batchUpdate(
                documentId=document_id, body={'requests': requests}
            ).execute()
            
            print(f"テキストが挿入されました: '{text}'")
            
        except HttpError as error:
            print(f"テキスト挿入エラー: {error}")
            raise
    
    def insert_formatted_text(self, document_id, text, index=1, bold=False, italic=False, font_size=None):
        """
        フォーマットされたテキストを挿入
        
        Args:
            document_id (str): ドキュメントのID
            text (str): 挿入するテキスト
            index (int): 挿入位置（デフォルト: 1）
            bold (bool): 太字にするかどうか
            italic (bool): 斜体にするかどうか
            font_size (int): フォントサイズ
        """
        try:
            # テキスト挿入のリクエスト
            requests = [
                {
                    'insertText': {
                        'location': {
                            'index': index,
                        },
                        'text': text
                    }
                }
            ]
            
            # フォーマット設定
            if bold or italic or font_size:
                format_requests = []
                
                # 挿入したテキストの範囲を取得
                end_index = index + len(text)
                
                if bold or italic:
                    format_requests.append({
                        'updateTextStyle': {
                            'range': {
                                'startIndex': index,
                                'endIndex': end_index
                            },
                            'textStyle': {
                                'bold': bold,
                                'italic': italic
                            },
                            'fields': 'bold,italic'
                        }
                    })
                
                if font_size:
                    format_requests.append({
                        'updateTextStyle': {
                            'range': {
                                'startIndex': index,
                                'endIndex': end_index
                            },
                            'textStyle': {
                                'fontSize': {
                                    'magnitude': font_size,
                                    'unit': 'PT'
                                }
                            },
                            'fields': 'fontSize'
                        }
                    })
                
                requests.extend(format_requests)
            
            # リクエストを実行
            result = self.service.documents().batchUpdate(
                documentId=document_id, body={'requests': requests}
            ).execute()
            
            print(f"フォーマットされたテキストが挿入されました: '{text}'")
            
        except HttpError as error:
            print(f"フォーマットテキスト挿入エラー: {error}")
            raise
    
    def get_document_info(self, document_id):
        """
        ドキュメントの情報を取得
        
        Args:
            document_id (str): ドキュメントのID
            
        Returns:
            dict: ドキュメントの情報
        """
        try:
            doc = self.service.documents().get(documentId=document_id).execute()
            return doc
            
        except HttpError as error:
            print(f"ドキュメント情報取得エラー: {error}")
            raise


def main():
    """メイン関数 - 使用例"""
    
    # 設定を取得
    config = get_config()
    
    # 設定の妥当性を検証
    if not config.validate_config():
        return
    
    # 設定サマリーを表示
    config.print_config_summary()
    
    # 認証ファイルが存在するかチェック
    if not os.path.exists(config.google_service_account_file):
        print(f"認証ファイルが見つかりません: {config.google_service_account_file}")
        print("認証ファイルが正しい場所にあることを確認してください。")
        return
    
    try:
        # GoogleDocsCreatorインスタンスを作成
        docs_creator = GoogleDocsCreator()
        
        # 新しいドキュメントを作成
        document_id = docs_creator.create_document("Pythonで作成したドキュメント")
        
        # テキストを挿入
        docs_creator.insert_text(document_id, "こんにちは！これはPythonで作成されたGoogleドキュメントです。\n\n")
        
        # フォーマットされたテキストを挿入
        docs_creator.insert_formatted_text(
            document_id, 
            "このテキストは太字で表示されます。\n", 
            bold=True
        )
        
        docs_creator.insert_formatted_text(
            document_id, 
            "このテキストは斜体で表示されます。\n", 
            italic=True
        )
        
        docs_creator.insert_formatted_text(
            document_id, 
            "このテキストは大きなフォントサイズで表示されます。\n", 
            font_size=18
        )
        
        # ドキュメント情報を取得
        doc_info = docs_creator.get_document_info(document_id)
        print(f"\nドキュメントのタイトル: {doc_info.get('title')}")
        
    except Exception as e:
        print(f"エラーが発生しました: {e}")


if __name__ == "__main__":
    main()
