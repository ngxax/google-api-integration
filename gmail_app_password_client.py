"""
Gmail アプリパスワード クライアント
アプリパスワードを使用してGmail SMTPでメールを送信するクライアント
"""

import smtplib
import ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
import os


class GmailAppPasswordClient:
    def __init__(self, email, app_password):
        """
        Gmail アプリパスワードクライアントを初期化
        
        Args:
            email (str): Gmailアドレス
            app_password (str): アプリパスワード（16文字のパスワード）
        """
        self.email = email
        self.app_password = app_password
        self.smtp_server = "smtp.gmail.com"
        self.smtp_port = 587
    
    def validate_email(self, email):
        """メールアドレスの基本的な検証"""
        import re
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None
    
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
            MIMEMultipart: メールメッセージオブジェクト
        """
        try:
            # メッセージオブジェクトを作成
            message = MIMEMultipart()
            message['From'] = self.email
            message['To'] = to_email
            message['Subject'] = subject
            
            # CCとBCCを設定
            if cc_email:
                message['Cc'] = cc_email
            if bcc_email:
                message['Bcc'] = bcc_email
            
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
            
            return message
            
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
            
            # 宛先リストを作成
            recipients = [to_email]
            if cc_email:
                recipients.append(cc_email)
            if bcc_email:
                recipients.append(bcc_email)
            
            # SMTPサーバーに接続してメールを送信
            context = ssl.create_default_context()
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls(context=context)
                server.login(self.email, self.app_password)
                server.send_message(message, to_addrs=recipients)
            
            print("メールが正常に送信されました！")
            return True
            
        except smtplib.SMTPAuthenticationError as e:
            print(f"認証エラー: アプリパスワードが正しくない可能性があります。エラー: {e}")
            return False
        except smtplib.SMTPException as e:
            print(f"SMTPエラー: {e}")
            return False
        except Exception as e:
            print(f"メール送信エラー: {str(e)}")
            return False

