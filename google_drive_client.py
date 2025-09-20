#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Google Drive ファイルアップロードクライアント
サービスアカウント認証を使用してGoogleドライブにファイルをアップロードします。
"""

import os
import io
from typing import Optional, Dict, Any, List
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload, MediaIoBaseUpload
from googleapiclient.errors import HttpError


class GoogleDriveClient:
    """Google Drive API クライアント"""
    
    def __init__(self, credentials_file: str):
        """
        初期化
        
        Args:
            credentials_file (str): サービスアカウントの認証ファイルパス
        """
        self.credentials_file = credentials_file
        self.service = None
        self._authenticate()
    
    def _authenticate(self):
        """サービスアカウントで認証"""
        try:
            credentials = service_account.Credentials.from_service_account_file(
                self.credentials_file,
                scopes=['https://www.googleapis.com/auth/drive']
            )
            self.service = build('drive', 'v3', credentials=credentials)
            print("✅ Google Drive API認証が完了しました")
        except Exception as e:
            print(f"❌ 認証エラー: {e}")
            raise
    
    def upload_file(self, file_path: str, folder_id: Optional[str] = None, 
                   file_name: Optional[str] = None) -> Dict[str, Any]:
        """
        ファイルをGoogleドライブにアップロード
        
        Args:
            file_path (str): アップロードするローカルファイルのパス
            folder_id (str, optional): アップロード先のフォルダID（指定しない場合はルートフォルダ）
            file_name (str, optional): アップロード後のファイル名（指定しない場合は元のファイル名）
        
        Returns:
            Dict[str, Any]: アップロード結果の情報
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"ファイルが見つかりません: {file_path}")
        
        # ファイル名の決定
        if file_name is None:
            file_name = os.path.basename(file_path)
        
        # MIMEタイプの取得
        mime_type = self._get_mime_type(file_path)
        
        # メタデータの準備
        file_metadata = {
            'name': file_name
        }
        
        if folder_id:
            file_metadata['parents'] = [folder_id]
        
        try:
            # ファイルのアップロード
            media = MediaFileUpload(file_path, mimetype=mime_type)
            
            print(f"📤 アップロード中: {file_name}")
            
            file = self.service.files().create(
                body=file_metadata,
                media_body=media,
                fields='id,name,size,webViewLink,createdTime'
            ).execute()
            
            print(f"✅ アップロード完了: {file_name}")
            print(f"   📁 ファイルID: {file['id']}")
            print(f"   🔗 リンク: {file.get('webViewLink', 'N/A')}")
            
            return {
                'success': True,
                'file_id': file['id'],
                'file_name': file['name'],
                'file_size': file.get('size', 'N/A'),
                'web_view_link': file.get('webViewLink', 'N/A'),
                'created_time': file.get('createdTime', 'N/A')
            }
            
        except HttpError as e:
            error_msg = f"アップロードエラー: {e}"
            print(f"❌ {error_msg}")
            return {
                'success': False,
                'error': error_msg
            }
    
    def upload_text_content(self, content: str, file_name: str, 
                           folder_id: Optional[str] = None, mime_type: str = 'text/plain') -> Dict[str, Any]:
        """
        テキストコンテンツをGoogleドライブにアップロード
        
        Args:
            content (str): アップロードするテキスト内容
            file_name (str): ファイル名
            folder_id (str, optional): アップロード先のフォルダID
            mime_type (str): MIMEタイプ（デフォルト: text/plain）
        
        Returns:
            Dict[str, Any]: アップロード結果の情報
        """
        file_metadata = {
            'name': file_name
        }
        
        if folder_id:
            file_metadata['parents'] = [folder_id]
        
        try:
            media = MediaIoBaseUpload(io.BytesIO(content.encode('utf-8')), mimetype=mime_type)
            
            print(f"📤 テキストファイルアップロード中: {file_name}")
            
            file = self.service.files().create(
                body=file_metadata,
                media_body=media,
                fields='id,name,size,webViewLink,createdTime'
            ).execute()
            
            print(f"✅ テキストファイルアップロード完了: {file_name}")
            print(f"   📁 ファイルID: {file['id']}")
            print(f"   🔗 リンク: {file.get('webViewLink', 'N/A')}")
            
            return {
                'success': True,
                'file_id': file['id'],
                'file_name': file['name'],
                'file_size': file.get('size', 'N/A'),
                'web_view_link': file.get('webViewLink', 'N/A'),
                'created_time': file.get('createdTime', 'N/A')
            }
            
        except HttpError as e:
            error_msg = f"テキストファイルアップロードエラー: {e}"
            print(f"❌ {error_msg}")
            return {
                'success': False,
                'error': error_msg
            }
    
    def list_files(self, folder_id: Optional[str] = None, max_results: int = 10) -> List[Dict[str, Any]]:
        """
        フォルダ内のファイル一覧を取得
        
        Args:
            folder_id (str, optional): フォルダID（指定しない場合はルートフォルダ）
            max_results (int): 取得する最大件数
        
        Returns:
            List[Dict[str, Any]]: ファイル一覧
        """
        try:
            query = f"'{folder_id}' in parents" if folder_id else None
            
            results = self.service.files().list(
                q=query,
                pageSize=max_results,
                fields="nextPageToken, files(id, name, size, createdTime, webViewLink)"
            ).execute()
            
            files = results.get('files', [])
            
            print(f"📁 ファイル一覧 ({len(files)}件):")
            for file in files:
                print(f"   📄 {file['name']} (ID: {file['id']})")
            
            return files
            
        except HttpError as e:
            print(f"❌ ファイル一覧取得エラー: {e}")
            return []
    
    def create_folder(self, folder_name: str, parent_folder_id: Optional[str] = None) -> Dict[str, Any]:
        """
        フォルダを作成
        
        Args:
            folder_name (str): フォルダ名
            parent_folder_id (str, optional): 親フォルダID（指定しない場合はルートフォルダ）
        
        Returns:
            Dict[str, Any]: 作成結果の情報
        """
        file_metadata = {
            'name': folder_name,
            'mimeType': 'application/vnd.google-apps.folder'
        }
        
        if parent_folder_id:
            file_metadata['parents'] = [parent_folder_id]
        
        try:
            folder = self.service.files().create(
                body=file_metadata,
                fields='id,name,webViewLink'
            ).execute()
            
            print(f"✅ フォルダ作成完了: {folder_name}")
            print(f"   📁 フォルダID: {folder['id']}")
            print(f"   🔗 リンク: {folder.get('webViewLink', 'N/A')}")
            
            return {
                'success': True,
                'folder_id': folder['id'],
                'folder_name': folder['name'],
                'web_view_link': folder.get('webViewLink', 'N/A')
            }
            
        except HttpError as e:
            error_msg = f"フォルダ作成エラー: {e}"
            print(f"❌ {error_msg}")
            return {
                'success': False,
                'error': error_msg
            }
    
    def _get_mime_type(self, file_path: str) -> str:
        """
        ファイルのMIMEタイプを取得
        
        Args:
            file_path (str): ファイルパス
        
        Returns:
            str: MIMEタイプ
        """
        import mimetypes
        mime_type, _ = mimetypes.guess_type(file_path)
        return mime_type or 'application/octet-stream'
    
    def get_file_info(self, file_id: str) -> Dict[str, Any]:
        """
        ファイル情報を取得
        
        Args:
            file_id (str): ファイルID
        
        Returns:
            Dict[str, Any]: ファイル情報
        """
        try:
            file = self.service.files().get(
                fileId=file_id,
                fields='id,name,size,mimeType,createdTime,modifiedTime,webViewLink'
            ).execute()
            
            return {
                'success': True,
                'file_info': file
            }
            
        except HttpError as e:
            error_msg = f"ファイル情報取得エラー: {e}"
            print(f"❌ {error_msg}")
            return {
                'success': False,
                'error': error_msg
            }



