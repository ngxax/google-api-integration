"""
OAuth2認証を使用した対話型メール送信プログラム
Gmail APIを使用してOAuth2認証でメールを送信する対話型ツール
"""

import os
import sys
from gmail_oauth_client import GmailOAuthClient


class InteractiveEmailOAuthSender:
    def __init__(self):
        self.gmail_client = None
        from config import get_config
        config = get_config()
        self.credentials_file = config.google_credentials_file or "credentials.json"
        self.token_file = "token.pickle"
    
    def validate_email(self, email):
        """メールアドレスの基本的な検証"""
        import re
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None
    
    def setup_gmail_client(self):
        """Gmailクライアントのセットアップ"""
        print("=== Gmail OAuth2 API セットアップ ===")
        
        # 認証情報ファイルの確認
        if not os.path.exists(self.credentials_file):
            print(f"エラー: 認証情報ファイルが見つかりません: {self.credentials_file}")
            print("Google Cloud ConsoleでOAuth2認証情報を作成してください。")
            return False
        
        try:
            self.gmail_client = GmailOAuthClient(self.credentials_file, self.token_file)
            print("OAuth2認証を開始します...")
            self.gmail_client.authenticate()
            print("Gmailクライアントの初期化が完了しました。")
            return True
        except Exception as e:
            print(f"Gmailクライアントの初期化に失敗しました: {str(e)}")
            return False
    
    def get_email_input(self):
        """メール送信に必要な情報を対話的に取得"""
        print("\n=== メール送信情報の入力 ===")
        
        # 送信者メールアドレス
        sender_email = input("送信者のメールアドレス: ").strip()
        if not self.validate_email(sender_email):
            print("エラー: 有効なメールアドレスを入力してください")
            return None
        
        # 宛先メールアドレス
        to_email = input("宛先メールアドレス: ").strip()
        if not self.validate_email(to_email):
            print("エラー: 有効なメールアドレスを入力してください")
            return None
        
        # 件名
        subject = input("件名: ").strip()
        if not subject:
            print("エラー: 件名を入力してください")
            return None
        
        # 本文
        print("本文を入力してください（複数行入力可能、空行で終了）:")
        body_lines = []
        while True:
            line = input()
            if line.strip() == "":
                break
            body_lines.append(line)
        
        body = "\n".join(body_lines)
        if not body.strip():
            print("エラー: 本文を入力してください")
            return None
        
        # CC（オプション）
        cc_email = input("CCメールアドレス（オプション、空でスキップ）: ").strip()
        if cc_email and not self.validate_email(cc_email):
            print("警告: CCのメールアドレスが無効です。スキップします。")
            cc_email = None
        
        # BCC（オプション）
        bcc_email = input("BCCメールアドレス（オプション、空でスキップ）: ").strip()
        if bcc_email and not self.validate_email(bcc_email):
            print("警告: BCCのメールアドレスが無効です。スキップします。")
            bcc_email = None
        
        # 添付ファイル（オプション）
        attachments = []
        while True:
            attachment_path = input("添付ファイルのパス（オプション、空でスキップ）: ").strip()
            if not attachment_path:
                break
            
            if os.path.exists(attachment_path):
                attachments.append(attachment_path)
                print(f"添付ファイルを追加しました: {attachment_path}")
            else:
                print(f"警告: ファイルが見つかりません: {attachment_path}")
        
        return {
            'sender_email': sender_email,
            'to_email': to_email,
            'subject': subject,
            'body': body,
            'cc_email': cc_email if cc_email else None,
            'bcc_email': bcc_email if bcc_email else None,
            'attachments': attachments if attachments else None
        }
    
    def send_email_interactive(self):
        """対話的にメールを送信"""
        if not self.gmail_client:
            print("エラー: Gmailクライアントが初期化されていません")
            return False
        
        # メール情報を取得
        email_data = self.get_email_input()
        if not email_data:
            return False
        
        # 送信前の確認
        print("\n=== 送信内容の確認 ===")
        print(f"送信者: {email_data['sender_email']}")
        print(f"宛先: {email_data['to_email']}")
        print(f"件名: {email_data['subject']}")
        print(f"本文: {email_data['body'][:100]}{'...' if len(email_data['body']) > 100 else ''}")
        if email_data['cc_email']:
            print(f"CC: {email_data['cc_email']}")
        if email_data['bcc_email']:
            print(f"BCC: {email_data['bcc_email']}")
        if email_data['attachments']:
            print(f"添付ファイル: {', '.join(email_data['attachments'])}")
        
        confirm = input("\nこの内容で送信しますか？ (y/N): ").strip().lower()
        if confirm != 'y':
            print("送信をキャンセルしました。")
            return False
        
        # メールを送信
        success = self.gmail_client.send_email(**email_data)
        if success:
            print("メールが正常に送信されました！")
        else:
            print("メールの送信に失敗しました。")
        
        return success
    
    def run(self):
        """メイン実行ループ"""
        print("=== OAuth2認証 対話型メール送信プログラム ===")
        print("Gmail APIを使用してOAuth2認証でメールを送信します。")
        
        # Gmailクライアントの初期化
        if not self.setup_gmail_client():
            print("プログラムを終了します。")
            return
        
        # メインループ
        while True:
            print("\n=== メニュー ===")
            print("1. メールを送信")
            print("2. 再認証")
            print("3. 終了")
            
            choice = input("選択してください (1-3): ").strip()
            
            if choice == '1':
                self.send_email_interactive()
            elif choice == '2':
                # トークンファイルを削除して再認証
                if os.path.exists(self.token_file):
                    os.remove(self.token_file)
                self.setup_gmail_client()
            elif choice == '3':
                print("プログラムを終了します。")
                break
            else:
                print("無効な選択です。1-3の数字を入力してください。")


def main():
    """メイン関数"""
    try:
        sender = InteractiveEmailOAuthSender()
        sender.run()
    except KeyboardInterrupt:
        print("\n\nプログラムが中断されました。")
    except Exception as e:
        print(f"予期しないエラーが発生しました: {str(e)}")


if __name__ == "__main__":
    main()



