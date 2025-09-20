"""
対話形式でGoogle Meetミーティングを作成するスクリプト
ユーザーがコマンドラインで対話的にミーティングの詳細を入力できます
"""

import os
import sys
import re
from datetime import datetime, timedelta
from typing import List, Optional, Dict, Any
from google_meet_client import GoogleMeetClient


class InteractiveMeetingCreator:
    """対話形式でミーティングを作成するクラス"""
    
    def __init__(self, credentials_file: str = "tranquil-marker-452708-i1-f14719f63f50.json"):
        """
        初期化
        
        Args:
            credentials_file: 認証ファイルのパス
        """
        self.credentials_file = credentials_file
        self.meet_client = None
        self.meeting_data = {}
    
    def initialize_client(self) -> bool:
        """Google Meetクライアントを初期化"""
        try:
            print("🔧 Google Meetクライアントを初期化中...")
            self.meet_client = GoogleMeetClient(self.credentials_file)
            print("✅ クライアント初期化完了")
            return True
        except Exception as e:
            print(f"❌ クライアント初期化に失敗しました: {str(e)}")
            return False
    
    def get_user_input(self, prompt: str, default: str = None, required: bool = True) -> str:
        """
        ユーザーから入力を受け取る
        
        Args:
            prompt: プロンプトメッセージ
            default: デフォルト値
            required: 必須入力かどうか
        
        Returns:
            ユーザーの入力
        """
        while True:
            if default:
                user_input = input(f"{prompt} (デフォルト: {default}): ").strip()
                if not user_input:
                    return default
            else:
                user_input = input(f"{prompt}: ").strip()
            
            if not user_input and required:
                print("❌ この項目は必須です。入力してください。")
                continue
            
            return user_input
    
    def get_meeting_title(self) -> str:
        """ミーティングタイトルを取得"""
        print("\n📝 ミーティングの詳細を入力してください")
        print("=" * 50)
        
        title = self.get_user_input("ミーティングのタイトル")
        self.meeting_data['title'] = title
        return title
    
    def get_meeting_description(self) -> str:
        """ミーティングの説明を取得"""
        description = self.get_user_input("ミーティングの説明（任意）", required=False)
        self.meeting_data['description'] = description
        return description
    
    def parse_datetime(self, date_str: str, time_str: str) -> datetime:
        """
        日付と時刻の文字列をdatetimeオブジェクトに変換
        
        Args:
            date_str: 日付文字列 (YYYY-MM-DD または MM/DD または "今日" など)
            time_str: 時刻文字列 (HH:MM または HHMM)
        
        Returns:
            datetimeオブジェクト
        """
        now = datetime.now()
        
        # 日付の解析
        if date_str.lower() in ['今日', 'today']:
            target_date = now.date()
        elif date_str.lower() in ['明日', 'tomorrow']:
            target_date = (now + timedelta(days=1)).date()
        elif '/' in date_str:
            # MM/DD形式
            month, day = map(int, date_str.split('/'))
            target_date = now.replace(month=month, day=day).date()
        elif '-' in date_str:
            # YYYY-MM-DD形式
            year, month, day = map(int, date_str.split('-'))
            target_date = datetime(year, month, day).date()
        else:
            raise ValueError(f"無効な日付形式: {date_str}")
        
        # 時刻の解析
        if ':' in time_str:
            hour, minute = map(int, time_str.split(':'))
        else:
            hour = int(time_str[:2])
            minute = int(time_str[2:])
        
        return datetime.combine(target_date, datetime.min.time().replace(hour=hour, minute=minute))
    
    def get_meeting_datetime(self) -> tuple[datetime, datetime]:
        """ミーティングの開始・終了時刻を取得"""
        print("\n⏰ ミーティングの日時を設定してください")
        print("-" * 30)
        
        # 日付の入力
        print("日付の形式:")
        print("  - 今日/明日")
        print("  - MM/DD (例: 12/25)")
        print("  - YYYY-MM-DD (例: 2024-12-25)")
        
        while True:
            date_input = self.get_user_input("日付")
            try:
                # 時刻の入力
                time_input = self.get_user_input("開始時刻 (HH:MM または HHMM)", "14:00")
                start_time = self.parse_datetime(date_input, time_input)
                
                # 現在時刻より前でないかチェック
                if start_time <= datetime.now():
                    print("❌ 開始時刻は現在時刻より後に設定してください。")
                    continue
                
                break
            except ValueError as e:
                print(f"❌ 日時入力エラー: {str(e)}")
                continue
        
        # 終了時刻の入力
        while True:
            duration_input = self.get_user_input("ミーティング時間（分）", "60")
            try:
                duration_minutes = int(duration_input)
                if duration_minutes <= 0:
                    print("❌ ミーティング時間は1分以上にしてください。")
                    continue
                break
            except ValueError:
                print("❌ 有効な数値を入力してください。")
                continue
        
        end_time = start_time + timedelta(minutes=duration_minutes)
        
        self.meeting_data['start_time'] = start_time
        self.meeting_data['end_time'] = end_time
        
        return start_time, end_time
    
    def get_attendees(self) -> List[str]:
        """参加者を取得"""
        print("\n👥 参加者を設定してください")
        print("-" * 30)
        print("メールアドレスをカンマ区切りで入力してください")
        print("例: user1@example.com, user2@example.com")
        print("参加者がいない場合は空欄でEnterを押してください")
        
        attendees_input = self.get_user_input("参加者のメールアドレス", required=False)
        
        if not attendees_input:
            attendees = []
        else:
            # メールアドレスの検証
            attendees = [email.strip() for email in attendees_input.split(',')]
            valid_attendees = []
            
            for email in attendees:
                if self.is_valid_email(email):
                    valid_attendees.append(email)
                else:
                    print(f"⚠️  無効なメールアドレス: {email}")
            
            attendees = valid_attendees
        
        self.meeting_data['attendees'] = attendees
        return attendees
    
    def is_valid_email(self, email: str) -> bool:
        """メールアドレスの妥当性をチェック"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None
    
    def get_meeting_type(self) -> str:
        """ミーティング作成方法を選択"""
        print("\n🔧 ミーティング作成方法を選択してください")
        print("-" * 30)
        print("1. 手動Meetリンク生成（推奨・確実にリンクが生成されます）")
        print("2. 通常の作成（Google Workspaceドメイン用）")
        
        while True:
            choice = self.get_user_input("選択 (1 または 2)", "1")
            if choice in ['1', '2']:
                return choice
            print("❌ 1 または 2 を入力してください。")
    
    def confirm_meeting_details(self) -> bool:
        """ミーティング詳細の確認"""
        print("\n📋 ミーティング詳細の確認")
        print("=" * 50)
        print(f"タイトル: {self.meeting_data['title']}")
        print(f"説明: {self.meeting_data['description'] or 'なし'}")
        print(f"開始時刻: {self.meeting_data['start_time'].strftime('%Y年%m月%d日 %H:%M')}")
        print(f"終了時刻: {self.meeting_data['end_time'].strftime('%Y年%m月%d日 %H:%M')}")
        print(f"参加者: {', '.join(self.meeting_data['attendees']) if self.meeting_data['attendees'] else 'なし'}")
        
        while True:
            confirm = self.get_user_input("この内容でミーティングを作成しますか？ (y/n)", "y")
            if confirm.lower() in ['y', 'yes', 'はい']:
                return True
            elif confirm.lower() in ['n', 'no', 'いいえ']:
                return False
            print("❌ y または n を入力してください。")
    
    def create_meeting(self) -> Optional[Dict[str, Any]]:
        """ミーティングを作成"""
        try:
            meeting_type = self.get_meeting_type()
            
            if meeting_type == '1':
                # 手動Meetリンク生成
                print("\n🚀 手動Meetリンク生成でミーティングを作成中...")
                meeting = self.meet_client.create_meeting_with_manual_link(
                    title=self.meeting_data['title'],
                    start_time=self.meeting_data['start_time'],
                    end_time=self.meeting_data['end_time'],
                    attendees=self.meeting_data['attendees'],
                    description=self.meeting_data['description']
                )
            else:
                # 通常の作成
                print("\n🚀 通常の方法でミーティングを作成中...")
                meeting = self.meet_client.create_meeting(
                    title=self.meeting_data['title'],
                    start_time=self.meeting_data['start_time'],
                    end_time=self.meeting_data['end_time'],
                    attendees=self.meeting_data['attendees'],
                    description=self.meeting_data['description']
                )
            
            return meeting
            
        except Exception as e:
            print(f"❌ ミーティング作成に失敗しました: {str(e)}")
            return None
    
    def display_meeting_result(self, meeting: Dict[str, Any]):
        """ミーティング作成結果を表示"""
        print("\n🎉 ミーティングが正常に作成されました！")
        print("=" * 50)
        print(f"📅 タイトル: {meeting['title']}")
        print(f"🆔 イベントID: {meeting['event_id']}")
        print(f"⏰ 開始時刻: {meeting['start_time']}")
        print(f"⏰ 終了時刻: {meeting['end_time']}")
        
        if meeting['meet_link']:
            print(f"🔗 Google Meetリンク: {meeting['meet_link']}")
        else:
            print("🔗 Google Meetリンク: 生成されませんでした")
        
        if meeting['attendees']:
            print(f"👥 参加者: {', '.join(meeting['attendees'])}")
        else:
            print("👥 参加者: なし")
        
        print(f"🌐 カレンダーリンク: {meeting['html_link']}")
    
    def run(self):
        """メイン実行関数"""
        print("🎯 Google Meet 対話形式ミーティング作成ツール")
        print("=" * 50)
        
        # クライアント初期化
        if not self.initialize_client():
            return
        
        try:
            # ミーティング詳細の入力
            self.get_meeting_title()
            self.get_meeting_description()
            self.get_meeting_datetime()
            self.get_attendees()
            
            # 確認
            if not self.confirm_meeting_details():
                print("❌ ミーティング作成をキャンセルしました。")
                return
            
            # ミーティング作成
            meeting = self.create_meeting()
            if meeting:
                self.display_meeting_result(meeting)
            else:
                print("❌ ミーティング作成に失敗しました。")
                
        except KeyboardInterrupt:
            print("\n\n❌ ユーザーによって中断されました。")
        except Exception as e:
            print(f"\n❌ 予期しないエラーが発生しました: {str(e)}")


def main():
    """メイン関数"""
    # 認証ファイルの確認
    from config import get_config
    config = get_config()
    credentials_file = config.google_service_account_file
    
    if not os.path.exists(credentials_file):
        print(f"❌ 認証ファイルが見つかりません: {credentials_file}")
        print("認証ファイルのパスを確認してください。")
        return
    
    # 対話形式ミーティング作成ツールを実行
    creator = InteractiveMeetingCreator(credentials_file)
    creator.run()


if __name__ == "__main__":
    main()
