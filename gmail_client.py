"""
Gmail API クライアント
サービスアカウントを使用してGmail APIにアクセスし、メールを送信するためのクライアント
"""

import os
import base64
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError


class GmailClient:
    def __init__(self, service_account_file, sender_email):
        """
        Gmailクライアントを初期化
        
        Args:
            service_account_file (str): サービスアカウントのJSONファイルパス
            sender_email (str): 送信者のメールアドレス（サービスアカウントに委任されたメール）
        """
        self.sender_email = sender_email
        self.service = self._create_service(service_account_file)
    
    def _create_service(self, service_account_file):
        """Gmail APIサービスを作成"""
        try:
            # サービスアカウントの認証情報を読み込み
            # より広いスコープを設定して権限問題を回避
            scopes = [
                'https://www.googleapis.com/auth/gmail.send',
                'https://www.googleapis.com/auth/gmail.compose',
                'https://www.googleapis.com/auth/gmail.modify'
            ]
            
            credentials = service_account.Credentials.from_service_account_file(
                service_account_file,
                scopes=scopes
            )
            
            # 委任されたメールアドレスを設定（Domain-Wide Delegation）
            if self.sender_email:
                credentials = credentials.with_subject(self.sender_email)
            
            # Gmail APIサービスを構築
            service = build('gmail', 'v1', credentials=credentials)
            return service
        except Exception as e:
            raise Exception(f"Gmail APIサービスの作成に失敗しました: {str(e)}")
    
    def create_message(self, to_email, subject, body, cc_email=None, bcc_email=None, attachments=None):
        """
        メールメッセージを作成
        
        Args:
            to_email (str): 宛先メールアドレス
            subject (str): 件名
            body (str): 本文
            cc_email (str, optional): CCメールアドレス
            bcc_email (str, optional): BCCメールアドレス
            attachments (list, optional): 添付ファイルのパスリスト
            
        Returns:
            dict: エンコードされたメールメッセージ
        """
        try:
            # メッセージオブジェクトを作成
            message = MIMEMultipart()
            message['to'] = to_email
            message['from'] = self.sender_email
            message['subject'] = subject
            
            # CCとBCCを設定
            if cc_email:
                message['cc'] = cc_email
            if bcc_email:
                message['bcc'] = bcc_email
            
            # 本文を追加
            message.attach(MIMEText(body, 'plain', 'utf-8'))
            
            # 添付ファイルを追加
            if attachments:
                for file_path in attachments:
                    if os.path.isfile(file_path):
                        with open(file_path, "rb") as attachment:
                            part = MIMEBase('application', 'octet-stream')
                            part.set_payload(attachment.read())
                        
                        encoders.encode_base64(part)
                        part.add_header(
                            'Content-Disposition',
                            f'attachment; filename= {os.path.basename(file_path)}'
                        )
                        message.attach(part)
                    else:
                        print(f"警告: ファイルが見つかりません: {file_path}")
            
            # メッセージをエンコード
            raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode('utf-8')
            return {'raw': raw_message}
            
        except Exception as e:
            raise Exception(f"メッセージの作成に失敗しました: {str(e)}")
    
    def send_email(self, to_email, subject, body, cc_email=None, bcc_email=None, attachments=None):
        """
        メールを送信
        
        Args:
            to_email (str): 宛先メールアドレス
            subject (str): 件名
            body (str): 本文
            cc_email (str, optional): CCメールアドレス
            bcc_email (str, optional): BCCメールアドレス
            attachments (list, optional): 添付ファイルのパスリスト
            
        Returns:
            bool: 送信成功の場合はTrue
        """
        try:
            # メッセージを作成
            message = self.create_message(to_email, subject, body, cc_email, bcc_email, attachments)
            
            # メールを送信
            sent_message = self.service.users().messages().send(
                userId='me',
                body=message
            ).execute()
            
            print(f"メールが正常に送信されました。メッセージID: {sent_message['id']}")
            return True
            
        except HttpError as error:
            error_details = error.error_details if hasattr(error, 'error_details') else str(error)
            print(f"Gmail APIエラー: {error}")
            print(f"エラー詳細: {error_details}")
            
            # 一般的なエラーの解決策を提示
            if "403" in str(error):
                print("\n💡 解決策:")
                print("1. Google Cloud ConsoleでGmail APIが有効化されているか確認してください")
                print("2. サービスアカウントにGmail APIの権限があるか確認してください")
                print("3. Domain-Wide Delegationが設定されているか確認してください")
            elif "401" in str(error):
                print("\n💡 解決策:")
                print("1. サービスアカウントの認証情報が正しいか確認してください")
                print("2. 委任されたメールアドレスが正しいか確認してください")
            
            return False
        except Exception as e:
            error_msg = str(e)
            print(f"メール送信エラー: {error_msg}")
            
            # 特定のエラーメッセージに対する解決策を提示
            if "Can't assign requested address" in error_msg:
                print("\n💡 解決策:")
                print("1. サービスアカウントにGmail APIの権限を付与してください")
                print("2. Google Cloud ConsoleでGmail APIを有効化してください")
                print("3. Domain-Wide Delegationを設定してください")
                print("4. 送信者メールアドレスが正しいか確認してください")
            elif "Permission denied" in error_msg:
                print("\n💡 解決策:")
                print("1. サービスアカウントの権限を確認してください")
                print("2. Gmail APIのスコープが正しく設定されているか確認してください")
            
            return False
    
    def validate_email(self, email):
        """メールアドレスの基本的な検証"""
        import re
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None
