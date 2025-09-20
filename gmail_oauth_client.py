"""
Gmail OAuth2 クライアント
OAuth2認証を使用してGmail APIにアクセスし、メールを送信するためのクライアント
"""

import os
import base64
import pickle
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError


class GmailOAuthClient:
    def __init__(self, credentials_file=None, token_file='token.pickle'):
        """
        Gmail OAuth2クライアントを初期化
        
        Args:
            credentials_file (str): OAuth2認証情報のJSONファイルパス
            token_file (str): トークンを保存するファイルパス
        """
        if credentials_file is None:
            from config import get_config
            config = get_config()
            credentials_file = config.google_credentials_file or 'credentials.json'
        
        self.credentials_file = credentials_file
        self.token_file = token_file
        self.service = None
        self.credentials = None
        
    def authenticate(self):
        """OAuth2認証を実行"""
        SCOPES = ['https://www.googleapis.com/auth/gmail.send']
        
        # 既存のトークンを読み込み
        if os.path.exists(self.token_file):
            with open(self.token_file, 'rb') as token:
                self.credentials = pickle.load(token)
        
        # 認証情報が無効または存在しない場合
        if not self.credentials or not self.credentials.valid:
            if self.credentials and self.credentials.expired and self.credentials.refresh_token:
                # トークンを更新
                self.credentials.refresh(Request())
            else:
                # 新しい認証フローを開始
                if not os.path.exists(self.credentials_file):
                    raise FileNotFoundError(f"認証情報ファイルが見つかりません: {self.credentials_file}")
                
                flow = InstalledAppFlow.from_client_secrets_file(
                    self.credentials_file, SCOPES)
                self.credentials = flow.run_local_server(port=0)
            
            # トークンを保存
            with open(self.token_file, 'wb') as token:
                pickle.dump(self.credentials, token)
        
        # Gmail APIサービスを構築
        self.service = build('gmail', 'v1', credentials=self.credentials)
        return True
    
    def create_message(self, sender_email, to_email, subject, body, cc_email=None, bcc_email=None, attachments=None):
        """
        メールメッセージを作成
        
        Args:
            sender_email (str): 送信者のメールアドレス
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
            message['from'] = sender_email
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
    
    def send_email(self, sender_email, to_email, subject, body, cc_email=None, bcc_email=None, attachments=None):
        """
        メールを送信
        
        Args:
            sender_email (str): 送信者のメールアドレス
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
            if not self.service:
                raise Exception("Gmailサービスが初期化されていません。authenticate()を先に呼び出してください。")
            
            # メッセージを作成
            message = self.create_message(sender_email, to_email, subject, body, cc_email, bcc_email, attachments)
            
            # メールを送信
            sent_message = self.service.users().messages().send(
                userId='me',
                body=message
            ).execute()
            
            print(f"メールが正常に送信されました。メッセージID: {sent_message['id']}")
            return True
            
        except HttpError as error:
            print(f"Gmail APIエラー: {error}")
            return False
        except Exception as e:
            print(f"メール送信エラー: {str(e)}")
            return False
    
    def validate_email(self, email):
        """メールアドレスの基本的な検証"""
        import re
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None



