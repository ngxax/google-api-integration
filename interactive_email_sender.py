"""
対話型メール送信プログラム
Gmail APIを使用してサービスアカウントでメールを送信する対話型ツール
"""

import os
import sys
from gmail_client import GmailClient


class InteractiveEmailSender:
    def __init__(self):
        self.gmail_client = None
        from config import get_config
        config = get_config()
        self.service_account_file = config.google_service_account_file
        self.sender_email = None
    
    def validate_email(self, email):
        """メールアドレスの基本的な検証"""
        import re
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None
    
    def setup_gmail_client(self):
        """Gmailクライアントのセットアップ"""
        print("=== Gmail API セットアップ ===")
        
        # サービスアカウントファイルの確認
        if not self.service_account_file:
            self.service_account_file = input("サービスアカウントのJSONファイルパスを入力してください: ").strip()
        
        print(f"使用するサービスアカウントファイル: {self.service_account_file}")
        
        if not os.path.exists(self.service_account_file):
            print(f"エラー: ファイルが見つかりません: {self.service_account_file}")
            return False
        
        # 送信者メールアドレスの確認
        if not self.sender_email:
            print("送信者のメールアドレスを入力してください:")
            print("注意: サービスアカウントで送信する場合は、委任されたメールアドレスを入力してください")
            self.sender_email = input("送信者のメールアドレス: ").strip()
        
        # メールアドレスの基本的な検証
        if not self.validate_email(self.sender_email):
            print("エラー: 有効なメールアドレスを入力してください")
            return False
        
        try:
            self.gmail_client = GmailClient(self.service_account_file, self.sender_email)
            print("Gmailクライアントの初期化が完了しました。")
            return True
        except Exception as e:
            error_msg = str(e)
            print(f"Gmailクライアントの初期化に失敗しました: {error_msg}")
            
            # 特定のエラーに対する解決策を提示
            if "Can't assign requested address" in error_msg:
                print("\n💡 解決策:")
                print("1. Google Cloud ConsoleでGmail APIを有効化してください")
                print("2. サービスアカウントにGmail APIの権限を付与してください")
                print("3. Domain-Wide Delegationを設定してください")
                print("4. 送信者メールアドレスが正しいか確認してください")
            elif "Permission denied" in error_msg:
                print("\n💡 解決策:")
                print("1. サービスアカウントの権限を確認してください")
                print("2. Gmail APIのスコープが正しく設定されているか確認してください")
            
            return False
    
    def get_email_input(self):
        """メール送信に必要な情報を対話的に取得"""
        print("\n=== メール送信情報の入力 ===")
        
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
        print("=== 対話型メール送信プログラム ===")
        print("Gmail APIを使用してサービスアカウントでメールを送信します。")
        
        # Gmailクライアントの初期化
        if not self.setup_gmail_client():
            print("プログラムを終了します。")
            return
        
        # メインループ
        while True:
            print("\n=== メニュー ===")
            print("1. メールを送信")
            print("2. 設定を変更")
            print("3. 終了")
            
            choice = input("選択してください (1-3): ").strip()
            
            if choice == '1':
                self.send_email_interactive()
            elif choice == '2':
                self.sender_email = None
                self.setup_gmail_client()
            elif choice == '3':
                print("プログラムを終了します。")
                break
            else:
                print("無効な選択です。1-3の数字を入力してください。")


def main():
    """メイン関数"""
    try:
        sender = InteractiveEmailSender()
        sender.run()
    except KeyboardInterrupt:
        print("\n\nプログラムが中断されました。")
    except Exception as e:
        print(f"予期しないエラーが発生しました: {str(e)}")


if __name__ == "__main__":
    main()
