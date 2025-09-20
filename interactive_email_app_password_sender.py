"""
アプリパスワードを使用した対話型メール送信プログラム
Gmail SMTPを使用してアプリパスワードでメールを送信する対話型ツール
"""

import os
import sys
from gmail_app_password_client import GmailAppPasswordClient


class InteractiveEmailAppPasswordSender:
    def __init__(self):
        self.gmail_client = None
        self.email = None
        self.app_password = None
    
    def validate_email(self, email):
        """メールアドレスの基本的な検証"""
        import re
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None
    
    def setup_gmail_client(self):
        """Gmailクライアントのセットアップ"""
        print("=== Gmail アプリパスワード セットアップ ===")
        print("注意: この方法を使用するには、Gmailアカウントでアプリパスワードを生成する必要があります。")
        print("手順:")
        print("1. Google アカウント設定 → セキュリティ → 2段階認証を有効化")
        print("2. アプリ パスワードを生成")
        print("3. 安全性の低いアプリのアクセスを有効化")
        print()
        
        # Gmailアドレスの確認
        if not self.email:
            self.email = input("Gmailアドレスを入力してください: ").strip()
        
        if not self.validate_email(self.email):
            print("エラー: 有効なGmailアドレスを入力してください")
            return False
        
        # アプリパスワードの確認
        if not self.app_password:
            print("アプリパスワードを入力してください（16文字のパスワード）:")
            print("例: abcd efgh ijkl mnop")
            print("注意: スペースは自動的に削除されます")
            self.app_password = input("アプリパスワード: ").strip().replace(" ", "")
        
        if len(self.app_password) != 16:
            print(f"エラー: アプリパスワードは16文字である必要があります（現在: {len(self.app_password)}文字）")
            print("正しいアプリパスワードを生成してください:")
            print("1. Google アカウント設定 → セキュリティ → 2段階認証を有効化")
            print("2. アプリ パスワードを生成")
            print("3. 安全性の低いアプリのアクセスを有効化")
            return False
        
        try:
            self.gmail_client = GmailAppPasswordClient(self.email, self.app_password)
            print("Gmailクライアントの初期化が完了しました。")
            return True
        except Exception as e:
            print(f"Gmailクライアントの初期化に失敗しました: {str(e)}")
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
        print(f"送信者: {self.email}")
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
        print("=== アプリパスワード 対話型メール送信プログラム ===")
        print("Gmail SMTPを使用してアプリパスワードでメールを送信します。")
        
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
                self.email = None
                self.app_password = None
                self.setup_gmail_client()
            elif choice == '3':
                print("プログラムを終了します。")
                break
            else:
                print("無効な選択です。1-3の数字を入力してください。")


def main():
    """メイン関数"""
    try:
        sender = InteractiveEmailAppPasswordSender()
        sender.run()
    except KeyboardInterrupt:
        print("\n\nプログラムが中断されました。")
    except Exception as e:
        print(f"予期しないエラーが発生しました: {str(e)}")


if __name__ == "__main__":
    main()



