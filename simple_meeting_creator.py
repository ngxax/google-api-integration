"""
シンプルな対話形式でGoogle Meetミーティングを作成するスクリプト
最小限の入力でミーティングを作成できます
"""

import os
from datetime import datetime, timedelta
from google_meet_client import GoogleMeetClient


def get_input(prompt, default=None):
    """ユーザー入力を受け取る"""
    if default:
        return input(f"{prompt} (デフォルト: {default}): ").strip() or default
    return input(f"{prompt}: ").strip()


def parse_time(time_str):
    """時刻文字列を解析してdatetimeオブジェクトを返す"""
    now = datetime.now()
    
    if ':' in time_str:
        hour, minute = map(int, time_str.split(':'))
    else:
        hour = int(time_str[:2])
        minute = int(time_str[2:])
    
    return now.replace(hour=hour, minute=minute, second=0, microsecond=0)


def main():
    """メイン関数"""
    print("🎯 シンプル Google Meet ミーティング作成ツール")
    print("=" * 50)
    
    # 認証ファイルの確認
    from config import get_config
    config = get_config()
    credentials_file = config.google_service_account_file
    if not os.path.exists(credentials_file):
        print(f"❌ 認証ファイルが見つかりません: {credentials_file}")
        return
    
    try:
        # クライアント初期化
        print("🔧 クライアントを初期化中...")
        meet_client = GoogleMeetClient(credentials_file)
        print("✅ 初期化完了")
        
        # ミーティング情報の入力
        print("\n📝 ミーティング情報を入力してください")
        print("-" * 30)
        
        title = get_input("ミーティングタイトル")
        description = get_input("説明（任意）", "")
        
        # 日時の入力
        print("\n⏰ 日時を設定してください")
        date_input = get_input("日付 (今日/明日/MM/DD)", "今日")
        
        now = datetime.now()
        if date_input.lower() in ['今日', 'today']:
            target_date = now.date()
        elif date_input.lower() in ['明日', 'tomorrow']:
            target_date = (now + timedelta(days=1)).date()
        elif '/' in date_input:
            month, day = map(int, date_input.split('/'))
            target_date = now.replace(month=month, day=day).date()
        else:
            target_date = now.date()
        
        time_input = get_input("開始時刻 (HH:MM)", "14:00")
        start_time = datetime.combine(target_date, parse_time(time_input).time())
        
        duration = int(get_input("ミーティング時間（分）", "60"))
        end_time = start_time + timedelta(minutes=duration)
        
        # 参加者の入力
        attendees_input = get_input("参加者のメールアドレス（カンマ区切り、任意）", "")
        attendees = [email.strip() for email in attendees_input.split(',')] if attendees_input else []
        
        # 確認
        print("\n📋 入力内容の確認")
        print("-" * 30)
        print(f"タイトル: {title}")
        print(f"説明: {description or 'なし'}")
        print(f"開始時刻: {start_time.strftime('%Y年%m月%d日 %H:%M')}")
        print(f"終了時刻: {end_time.strftime('%Y年%m月%d日 %H:%M')}")
        print(f"参加者: {', '.join(attendees) if attendees else 'なし'}")
        
        confirm = get_input("この内容で作成しますか？ (y/n)", "y")
        if confirm.lower() not in ['y', 'yes', 'はい']:
            print("❌ キャンセルしました。")
            return
        
        # ミーティング作成
        print("\n🚀 ミーティングを作成中...")
        meeting = meet_client.create_meeting_with_manual_link(
            title=title,
            start_time=start_time,
            end_time=end_time,
            attendees=attendees,
            description=description
        )
        
        # 結果表示
        print("\n🎉 ミーティングが作成されました！")
        print("=" * 50)
        print(f"📅 タイトル: {meeting['title']}")
        print(f"🔗 Google Meetリンク: {meeting['meet_link']}")
        print(f"🌐 カレンダーリンク: {meeting['html_link']}")
        
    except KeyboardInterrupt:
        print("\n\n❌ 中断されました。")
    except Exception as e:
        print(f"\n❌ エラーが発生しました: {str(e)}")


if __name__ == "__main__":
    main()
