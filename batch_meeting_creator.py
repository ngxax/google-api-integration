"""
バッチ処理でGoogle Meetミーティングを作成するスクリプト
CSVファイルやテキストファイルから複数のミーティングを一括作成できます
"""

import os
import csv
import json
from datetime import datetime, timedelta
from typing import List, Dict, Any
from google_meet_client import GoogleMeetClient


class BatchMeetingCreator:
    """バッチ処理でミーティングを作成するクラス"""
    
    def __init__(self, credentials_file: str = "tranquil-marker-452708-i1-f14719f63f50.json"):
        """
        初期化
        
        Args:
            credentials_file: 認証ファイルのパス
        """
        self.credentials_file = credentials_file
        self.meet_client = None
        self.created_meetings = []
        self.failed_meetings = []
    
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
    
    def parse_datetime(self, date_str: str, time_str: str) -> datetime:
        """日付と時刻の文字列をdatetimeオブジェクトに変換"""
        now = datetime.now()
        
        # 日付の解析
        if date_str.lower() in ['今日', 'today']:
            target_date = now.date()
        elif date_str.lower() in ['明日', 'tomorrow']:
            target_date = (now + timedelta(days=1)).date()
        elif '/' in date_str:
            month, day = map(int, date_str.split('/'))
            target_date = now.replace(month=month, day=day).date()
        elif '-' in date_str:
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
    
    def load_meetings_from_csv(self, csv_file: str) -> List[Dict[str, Any]]:
        """CSVファイルからミーティング情報を読み込み"""
        meetings = []
        
        try:
            with open(csv_file, 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                for row in reader:
                    try:
                        # 必須フィールドの確認
                        if not all(key in row for key in ['title', 'date', 'start_time']):
                            print(f"⚠️  必須フィールドが不足しています: {row}")
                            continue
                        
                        # 日時の解析
                        start_time = self.parse_datetime(row['date'], row['start_time'])
                        
                        # 終了時刻の計算
                        duration = int(row.get('duration', 60))  # デフォルト60分
                        end_time = start_time + timedelta(minutes=duration)
                        
                        # 参加者の解析
                        attendees = []
                        if row.get('attendees'):
                            attendees = [email.strip() for email in row['attendees'].split(',')]
                        
                        meeting_data = {
                            'title': row['title'],
                            'description': row.get('description', ''),
                            'start_time': start_time,
                            'end_time': end_time,
                            'attendees': attendees
                        }
                        
                        meetings.append(meeting_data)
                        
                    except Exception as e:
                        print(f"⚠️  行の解析エラー: {row} - {str(e)}")
                        continue
            
            print(f"✅ {len(meetings)}件のミーティング情報を読み込みました")
            return meetings
            
        except FileNotFoundError:
            print(f"❌ CSVファイルが見つかりません: {csv_file}")
            return []
        except Exception as e:
            print(f"❌ CSVファイルの読み込みエラー: {str(e)}")
            return []
    
    def load_meetings_from_json(self, json_file: str) -> List[Dict[str, Any]]:
        """JSONファイルからミーティング情報を読み込み"""
        try:
            with open(json_file, 'r', encoding='utf-8') as file:
                data = json.load(file)
                
            meetings = []
            for item in data:
                try:
                    # 日時の解析
                    start_time = self.parse_datetime(item['date'], item['start_time'])
                    
                    # 終了時刻の計算
                    duration = int(item.get('duration', 60))
                    end_time = start_time + timedelta(minutes=duration)
                    
                    meeting_data = {
                        'title': item['title'],
                        'description': item.get('description', ''),
                        'start_time': start_time,
                        'end_time': end_time,
                        'attendees': item.get('attendees', [])
                    }
                    
                    meetings.append(meeting_data)
                    
                except Exception as e:
                    print(f"⚠️  アイテムの解析エラー: {item} - {str(e)}")
                    continue
            
            print(f"✅ {len(meetings)}件のミーティング情報を読み込みました")
            return meetings
            
        except FileNotFoundError:
            print(f"❌ JSONファイルが見つかりません: {json_file}")
            return []
        except Exception as e:
            print(f"❌ JSONファイルの読み込みエラー: {str(e)}")
            return []
    
    def create_meeting(self, meeting_data: Dict[str, Any]) -> bool:
        """単一のミーティングを作成"""
        try:
            meeting = self.meet_client.create_meeting_with_manual_link(
                title=meeting_data['title'],
                start_time=meeting_data['start_time'],
                end_time=meeting_data['end_time'],
                attendees=meeting_data['attendees'],
                description=meeting_data['description']
            )
            
            self.created_meetings.append(meeting)
            print(f"✅ 作成完了: {meeting['title']} - {meeting['meet_link']}")
            return True
            
        except Exception as e:
            self.failed_meetings.append({
                'meeting_data': meeting_data,
                'error': str(e)
            })
            print(f"❌ 作成失敗: {meeting_data['title']} - {str(e)}")
            return False
    
    def create_batch_meetings(self, meetings: List[Dict[str, Any]]) -> None:
        """複数のミーティングを一括作成"""
        print(f"\n🚀 {len(meetings)}件のミーティングを作成中...")
        print("=" * 50)
        
        for i, meeting_data in enumerate(meetings, 1):
            print(f"\n[{i}/{len(meetings)}] {meeting_data['title']}")
            print(f"  開始時刻: {meeting_data['start_time'].strftime('%Y年%m月%d日 %H:%M')}")
            print(f"  参加者: {', '.join(meeting_data['attendees']) if meeting_data['attendees'] else 'なし'}")
            
            self.create_meeting(meeting_data)
    
    def save_results(self, output_file: str = "meeting_results.json") -> None:
        """作成結果をファイルに保存"""
        results = {
            'created_meetings': self.created_meetings,
            'failed_meetings': self.failed_meetings,
            'summary': {
                'total_attempted': len(self.created_meetings) + len(self.failed_meetings),
                'successful': len(self.created_meetings),
                'failed': len(self.failed_meetings)
            }
        }
        
        try:
            with open(output_file, 'w', encoding='utf-8') as file:
                json.dump(results, file, ensure_ascii=False, indent=2, default=str)
            
            print(f"\n📄 結果を保存しました: {output_file}")
            
        except Exception as e:
            print(f"❌ 結果の保存に失敗しました: {str(e)}")
    
    def display_summary(self) -> None:
        """作成結果のサマリーを表示"""
        total = len(self.created_meetings) + len(self.failed_meetings)
        successful = len(self.created_meetings)
        failed = len(self.failed_meetings)
        
        print("\n📊 作成結果サマリー")
        print("=" * 50)
        print(f"総数: {total}件")
        print(f"成功: {successful}件")
        print(f"失敗: {failed}件")
        
        if successful > 0:
            print(f"\n✅ 作成されたミーティング:")
            for meeting in self.created_meetings:
                print(f"  - {meeting['title']}: {meeting['meet_link']}")
        
        if failed > 0:
            print(f"\n❌ 失敗したミーティング:")
            for failed_meeting in self.failed_meetings:
                print(f"  - {failed_meeting['meeting_data']['title']}: {failed_meeting['error']}")


def create_sample_csv():
    """サンプルCSVファイルを作成"""
    sample_data = [
        {
            'title': '週次定例会議',
            'description': '毎週の定例会議です',
            'date': '明日',
            'start_time': '10:00',
            'duration': '60',
            'attendees': 'user1@example.com, user2@example.com'
        },
        {
            'title': 'プロジェクトレビュー',
            'description': 'プロジェクトの進捗をレビューします',
            'date': '12/25',
            'start_time': '14:00',
            'duration': '90',
            'attendees': 'manager@example.com'
        },
        {
            'title': 'チームミーティング',
            'description': 'チーム全体のミーティング',
            'date': '今日',
            'start_time': '16:00',
            'duration': '30',
            'attendees': ''
        }
    ]
    
    with open('sample_meetings.csv', 'w', newline='', encoding='utf-8') as file:
        fieldnames = ['title', 'description', 'date', 'start_time', 'duration', 'attendees']
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(sample_data)
    
    print("📄 サンプルCSVファイルを作成しました: sample_meetings.csv")


def main():
    """メイン関数"""
    print("🎯 バッチ Google Meet ミーティング作成ツール")
    print("=" * 50)
    
    # 認証ファイルの確認
    from config import get_config
    config = get_config()
    credentials_file = config.google_service_account_file
    if not os.path.exists(credentials_file):
        print(f"❌ 認証ファイルが見つかりません: {credentials_file}")
        return
    
    creator = BatchMeetingCreator(credentials_file)
    
    # クライアント初期化
    if not creator.initialize_client():
        return
    
    # ファイル選択
    print("\n📁 ミーティング情報ファイルを選択してください")
    print("1. CSVファイル")
    print("2. JSONファイル")
    print("3. サンプルCSVファイルを作成")
    
    choice = input("選択 (1-3): ").strip()
    
    meetings = []
    
    if choice == '1':
        csv_file = input("CSVファイルのパス: ").strip()
        meetings = creator.load_meetings_from_csv(csv_file)
    elif choice == '2':
        json_file = input("JSONファイルのパス: ").strip()
        meetings = creator.load_meetings_from_json(json_file)
    elif choice == '3':
        create_sample_csv()
        meetings = creator.load_meetings_from_csv('sample_meetings.csv')
    else:
        print("❌ 無効な選択です。")
        return
    
    if not meetings:
        print("❌ ミーティング情報が読み込めませんでした。")
        return
    
    # 確認
    print(f"\n📋 {len(meetings)}件のミーティングを作成します。")
    confirm = input("続行しますか？ (y/n): ").strip().lower()
    if confirm not in ['y', 'yes', 'はい']:
        print("❌ キャンセルしました。")
        return
    
    # バッチ作成
    creator.create_batch_meetings(meetings)
    
    # 結果表示と保存
    creator.display_summary()
    creator.save_results()


if __name__ == "__main__":
    main()
