"""
作成されたミーティングを確認するスクリプト
"""

from datetime import datetime
from google_meet_client import GoogleMeetClient


def check_meetings():
    """作成されたミーティングを確認"""
    
    # 認証ファイルのパス
    from config import get_config
    config = get_config()
    credentials_file = config.google_service_account_file
    
    try:
        # クライアント初期化
        print("🔧 Google Meetクライアントを初期化中...")
        meet_client = GoogleMeetClient(credentials_file)
        print("✅ 初期化完了")
        
        # 今後のミーティング一覧を取得
        print("\n📅 今後のミーティング一覧")
        print("=" * 50)
        
        meetings = meet_client.list_upcoming_meetings(max_results=20)
        
        # 過去のミーティングも確認（過去1週間）
        print("\n📅 過去1週間のミーティング一覧")
        print("=" * 50)
        
        from datetime import timedelta
        one_week_ago = datetime.now() - timedelta(days=7)
        
        try:
            # 過去のイベントを取得
            events_result = meet_client.service.events().list(
                calendarId='primary',
                timeMin=one_week_ago.isoformat() + 'Z',
                maxResults=20,
                singleEvents=True,
                orderBy='startTime'
            ).execute()
            
            past_meetings = []
            for event in events_result.get('items', []):
                # Google Meetイベントかどうかチェック
                if event.get('conferenceData') or event.get('hangoutLink') or 'meet.google.com' in event.get('description', ''):
                    meet_link = meet_client._extract_meet_link(event)
                    past_meetings.append({
                        'event_id': event['id'],
                        'title': event['summary'],
                        'start_time': event['start']['dateTime'],
                        'end_time': event['end']['dateTime'],
                        'meet_link': meet_link,
                        'hangout_link': event.get('hangoutLink'),
                        'attendees': [attendee['email'] for attendee in event.get('attendees', [])],
                        'status': event.get('status', 'confirmed'),
                        'html_link': event.get('htmlLink')
                    })
            
            if past_meetings:
                print(f"📊 {len(past_meetings)}件の過去のミーティングが見つかりました\n")
                
                for i, meeting in enumerate(past_meetings, 1):
                    print(f"【{i}】 {meeting['title']}")
                    print(f"    📅 開始時刻: {meeting['start_time']}")
                    print(f"    📅 終了時刻: {meeting['end_time']}")
                    print(f"    🆔 イベントID: {meeting['event_id']}")
                    
                    if meeting['meet_link']:
                        print(f"    🔗 Google Meetリンク: {meeting['meet_link']}")
                    else:
                        print(f"    🔗 Google Meetリンク: なし")
                    
                    if meeting['attendees']:
                        print(f"    👥 参加者: {', '.join(meeting['attendees'])}")
                    else:
                        print(f"    👥 参加者: なし")
                    
                    print(f"    🌐 カレンダーリンク: {meeting['html_link']}")
                    print("-" * 50)
            else:
                print("📭 過去1週間にミーティングはありません")
                
        except Exception as e:
            print(f"⚠️  過去のミーティング取得エラー: {str(e)}")
        
        if not meetings:
            print("📭 今後のミーティングはありません")
            return
        
        print(f"📊 {len(meetings)}件のミーティングが見つかりました\n")
        
        for i, meeting in enumerate(meetings, 1):
            print(f"【{i}】 {meeting['title']}")
            print(f"    📅 開始時刻: {meeting['start_time']}")
            print(f"    📅 終了時刻: {meeting['end_time']}")
            print(f"    🆔 イベントID: {meeting['event_id']}")
            
            if meeting['meet_link']:
                print(f"    🔗 Google Meetリンク: {meeting['meet_link']}")
            else:
                print(f"    🔗 Google Meetリンク: なし")
            
            if meeting['attendees']:
                print(f"    👥 参加者: {', '.join(meeting['attendees'])}")
            else:
                print(f"    👥 参加者: なし")
            
            print(f"    🌐 カレンダーリンク: {meeting['html_link']}")
            print("-" * 50)
        
        # 特定のミーティングの詳細を確認
        if meetings:
            print("\n🔍 特定のミーティングの詳細を確認しますか？")
            choice = input("イベントIDを入力してください（空欄でスキップ）: ").strip()
            
            if choice:
                try:
                    details = meet_client.get_meeting_details(choice)
                    print(f"\n📋 ミーティング詳細")
                    print("=" * 30)
                    print(f"タイトル: {details['title']}")
                    print(f"説明: {details['description'] or 'なし'}")
                    print(f"開始時刻: {details['start_time']}")
                    print(f"終了時刻: {details['end_time']}")
                    print(f"場所: {details.get('location', 'なし')}")
                    print(f"ステータス: {details['status']}")
                    print(f"作成日時: {details['created']}")
                    print(f"更新日時: {details['updated']}")
                    
                    if details['meet_link']:
                        print(f"Google Meetリンク: {details['meet_link']}")
                    
                except Exception as e:
                    print(f"❌ ミーティング詳細の取得に失敗しました: {str(e)}")
        
    except Exception as e:
        print(f"❌ エラーが発生しました: {str(e)}")


def check_specific_meeting(event_id: str):
    """特定のミーティングの詳細を確認"""
    
    from config import get_config
    config = get_config()
    credentials_file = config.google_service_account_file
    
    try:
        meet_client = GoogleMeetClient(credentials_file)
        details = meet_client.get_meeting_details(event_id)
        
        print(f"📋 ミーティング詳細: {details['title']}")
        print("=" * 50)
        print(f"🆔 イベントID: {details['event_id']}")
        print(f"📝 説明: {details['description'] or 'なし'}")
        print(f"📅 開始時刻: {details['start_time']}")
        print(f"📅 終了時刻: {details['end_time']}")
        print(f"📍 場所: {details.get('location', 'なし')}")
        print(f"📊 ステータス: {details['status']}")
        print(f"👥 参加者: {', '.join(details['attendees']) if details['attendees'] else 'なし'}")
        
        if details['meet_link']:
            print(f"🔗 Google Meetリンク: {details['meet_link']}")
        else:
            print(f"🔗 Google Meetリンク: なし")
        
        print(f"🌐 カレンダーリンク: {details['html_link']}")
        print(f"📅 作成日時: {details['created']}")
        print(f"📅 更新日時: {details['updated']}")
        
    except Exception as e:
        print(f"❌ エラーが発生しました: {str(e)}")


if __name__ == "__main__":
    print("🔍 Google Meet ミーティング確認ツール")
    print("=" * 50)
    
    # コマンドライン引数がある場合は特定のミーティングを確認
    import sys
    if len(sys.argv) > 1:
        event_id = sys.argv[1]
        check_specific_meeting(event_id)
    else:
        check_meetings()
