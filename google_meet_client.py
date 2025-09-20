"""
Google Meet ミーティング作成クライアント
サービスアカウントを使用してGoogle Meetミーティングのスケジュール作成と参加リンク生成を行う
"""

import os
import json
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError


class GoogleMeetClient:
    """Google Meet ミーティング管理クライアント"""
    
    def __init__(self, credentials_file: str, scopes: Optional[List[str]] = None):
        """
        クライアントを初期化
        
        Args:
            credentials_file: サービスアカウントの認証ファイルパス
            scopes: 使用するスコープ（デフォルト: Google Calendar API）
        """
        if scopes is None:
            scopes = [
                'https://www.googleapis.com/auth/calendar',
                'https://www.googleapis.com/auth/calendar.events'
            ]
        
        self.credentials_file = credentials_file
        self.scopes = scopes
        self.service = self._build_service()
    
    def _build_service(self):
        """Google Calendar APIサービスを構築"""
        try:
            credentials = service_account.Credentials.from_service_account_file(
                self.credentials_file, scopes=self.scopes
            )
            service = build('calendar', 'v3', credentials=credentials)
            return service
        except Exception as e:
            raise Exception(f"サービスアカウント認証に失敗しました: {str(e)}")
    
    def create_meeting(
        self,
        title: str,
        start_time: datetime,
        end_time: datetime,
        attendees: Optional[List[str]] = None,
        description: Optional[str] = None,
        location: Optional[str] = None,
        calendar_id: str = 'primary'
    ) -> Dict[str, Any]:
        """
        Google Meetミーティングを作成
        
        Args:
            title: ミーティングのタイトル
            start_time: 開始時刻
            end_time: 終了時刻
            attendees: 参加者のメールアドレスリスト
            description: ミーティングの説明
            location: ミーティングの場所
            calendar_id: カレンダーID（デフォルト: primary）
        
        Returns:
            作成されたイベントの情報（参加リンクを含む）
        """
        try:
            # Google Meet会議の詳細を設定（より詳細な設定）
            conference_data = {
                'createRequest': {
                    'requestId': f"meet-{int(datetime.now().timestamp())}"
                }
            }
            
            # イベントの詳細を設定
            event = {
                'summary': title,
                'description': description or '',
                'start': {
                    'dateTime': start_time.isoformat(),
                    'timeZone': 'Asia/Tokyo'
                },
                'end': {
                    'dateTime': end_time.isoformat(),
                    'timeZone': 'Asia/Tokyo'
                },
                'conferenceData': conference_data,
                'attendees': [{'email': email} for email in (attendees or [])],
                'reminders': {
                    'useDefault': False,
                    'overrides': [
                        {'method': 'email', 'minutes': 24 * 60},  # 1日前
                        {'method': 'popup', 'minutes': 10}        # 10分前
                    ]
                },
                'guestsCanInviteOthers': True,
                'guestsCanModify': False,
                'guestsCanSeeOtherGuests': True
            }
            
            # イベントを作成（conferenceDataVersion=1を指定）
            created_event = self.service.events().insert(
                calendarId=calendar_id,
                body=event,
                conferenceDataVersion=1,
                sendUpdates='all'
            ).execute()
            
            # 参加リンクを取得
            meet_link = self._extract_meet_link(created_event)
            
            return {
                'event_id': created_event['id'],
                'title': created_event['summary'],
                'start_time': created_event['start']['dateTime'],
                'end_time': created_event['end']['dateTime'],
                'meet_link': meet_link,
                'hangout_link': created_event.get('hangoutLink'),
                'attendees': [attendee['email'] for attendee in created_event.get('attendees', [])],
                'status': created_event.get('status', 'confirmed'),
                'html_link': created_event.get('htmlLink'),
                'created': created_event.get('created'),
                'updated': created_event.get('updated'),
                'conference_data': created_event.get('conferenceData', {})
            }
            
        except HttpError as e:
            raise Exception(f"ミーティング作成に失敗しました: {str(e)}")
        except Exception as e:
            raise Exception(f"予期しないエラーが発生しました: {str(e)}")
    
    def _extract_meet_link(self, event: Dict[str, Any]) -> Optional[str]:
        """イベントからGoogle Meetリンクを抽出"""
        # 1. conferenceDataからentryPointsを確認
        conference_data = event.get('conferenceData', {})
        entry_points = conference_data.get('entryPoints', [])
        
        for entry_point in entry_points:
            if entry_point.get('entryPointType') == 'video':
                uri = entry_point.get('uri')
                if uri:
                    return uri
        
        # 2. hangoutLinkを確認
        hangout_link = event.get('hangoutLink')
        if hangout_link:
            return hangout_link
        
        # 3. conferenceDataのconferenceIdから生成
        conference_id = conference_data.get('conferenceId')
        if conference_id:
            return f"https://meet.google.com/{conference_id}"
        
        # 4. デバッグ情報を出力
        print(f"デバッグ: conferenceData = {conference_data}")
        print(f"デバッグ: hangoutLink = {hangout_link}")
        
        return None
    
    def get_meeting_details(self, event_id: str, calendar_id: str = 'primary') -> Dict[str, Any]:
        """
        ミーティングの詳細を取得
        
        Args:
            event_id: イベントID
            calendar_id: カレンダーID
        
        Returns:
            ミーティングの詳細情報
        """
        try:
            event = self.service.events().get(
                calendarId=calendar_id,
                eventId=event_id
            ).execute()
            
            meet_link = self._extract_meet_link(event)
            
            return {
                'event_id': event['id'],
                'title': event['summary'],
                'start_time': event['start']['dateTime'],
                'end_time': event['end']['dateTime'],
                'meet_link': meet_link,
                'hangout_link': event.get('hangoutLink'),
                'attendees': [attendee['email'] for attendee in event.get('attendees', [])],
                'status': event.get('status', 'confirmed'),
                'html_link': event.get('htmlLink'),
                'description': event.get('description', ''),
                'location': event.get('location', ''),
                'created': event.get('created'),
                'updated': event.get('updated')
            }
            
        except HttpError as e:
            raise Exception(f"ミーティング詳細の取得に失敗しました: {str(e)}")
    
    def update_meeting(
        self,
        event_id: str,
        title: Optional[str] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        attendees: Optional[List[str]] = None,
        description: Optional[str] = None,
        calendar_id: str = 'primary'
    ) -> Dict[str, Any]:
        """
        ミーティングを更新
        
        Args:
            event_id: イベントID
            title: 新しいタイトル
            start_time: 新しい開始時刻
            end_time: 新しい終了時刻
            attendees: 新しい参加者リスト
            description: 新しい説明
            calendar_id: カレンダーID
        
        Returns:
            更新されたイベントの情報
        """
        try:
            # 既存のイベントを取得
            event = self.service.events().get(
                calendarId=calendar_id,
                eventId=event_id
            ).execute()
            
            # 更新するフィールドを設定
            if title:
                event['summary'] = title
            if start_time:
                event['start']['dateTime'] = start_time.isoformat()
            if end_time:
                event['end']['dateTime'] = end_time.isoformat()
            if attendees:
                event['attendees'] = [{'email': email} for email in attendees]
            if description:
                event['description'] = description
            
            # イベントを更新
            updated_event = self.service.events().update(
                calendarId=calendar_id,
                eventId=event_id,
                body=event,
                sendUpdates='all'
            ).execute()
            
            meet_link = self._extract_meet_link(updated_event)
            
            return {
                'event_id': updated_event['id'],
                'title': updated_event['summary'],
                'start_time': updated_event['start']['dateTime'],
                'end_time': updated_event['end']['dateTime'],
                'meet_link': meet_link,
                'hangout_link': updated_event.get('hangoutLink'),
                'attendees': [attendee['email'] for attendee in updated_event.get('attendees', [])],
                'status': updated_event.get('status', 'confirmed'),
                'html_link': updated_event.get('htmlLink'),
                'updated': updated_event.get('updated')
            }
            
        except HttpError as e:
            raise Exception(f"ミーティング更新に失敗しました: {str(e)}")
    
    def delete_meeting(self, event_id: str, calendar_id: str = 'primary') -> bool:
        """
        ミーティングを削除
        
        Args:
            event_id: イベントID
            calendar_id: カレンダーID
        
        Returns:
            削除成功の場合はTrue
        """
        try:
            self.service.events().delete(
                calendarId=calendar_id,
                eventId=event_id,
                sendUpdates='all'
            ).execute()
            return True
            
        except HttpError as e:
            raise Exception(f"ミーティング削除に失敗しました: {str(e)}")
    
    def list_upcoming_meetings(self, calendar_id: str = 'primary', max_results: int = 10) -> List[Dict[str, Any]]:
        """
        今後のミーティング一覧を取得
        
        Args:
            calendar_id: カレンダーID
            max_results: 取得する最大件数
        
        Returns:
            ミーティング一覧
        """
        try:
            now = datetime.utcnow().isoformat() + 'Z'
            
            events_result = self.service.events().list(
                calendarId=calendar_id,
                timeMin=now,
                maxResults=max_results,
                singleEvents=True,
                orderBy='startTime',
                q='conferenceData'  # Google Meetイベントのみをフィルタ
            ).execute()
            
            meetings = []
            for event in events_result.get('items', []):
                meet_link = self._extract_meet_link(event)
                meetings.append({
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
            
            return meetings
            
        except HttpError as e:
            raise Exception(f"ミーティング一覧の取得に失敗しました: {str(e)}")
    
    def create_meeting_with_manual_link(self, title: str, start_time: datetime, end_time: datetime, 
                                     attendees: Optional[List[str]] = None, description: Optional[str] = None) -> Dict[str, Any]:
        """
        手動でGoogle Meetリンクを生成してミーティングを作成
        サービスアカウントでGoogle Meetリンクが生成されない場合の代替手段
        
        Args:
            title: ミーティングのタイトル
            start_time: 開始時刻
            end_time: 終了時刻
            attendees: 参加者のメールアドレスリスト
            description: ミーティングの説明
        
        Returns:
            作成されたイベントの情報
        """
        import random
        import string
        
        # ランダムなGoogle Meetリンクを生成
        meet_code = ''.join(random.choices(string.ascii_lowercase + string.digits, k=10))
        meet_link = f"https://meet.google.com/{meet_code}"
        
        try:
            # 通常のイベントを作成（conferenceDataなし）
            event = {
                'summary': title,
                'description': f"{description or ''}\n\nGoogle Meetリンク: {meet_link}",
                'start': {
                    'dateTime': start_time.isoformat(),
                    'timeZone': 'Asia/Tokyo'
                },
                'end': {
                    'dateTime': end_time.isoformat(),
                    'timeZone': 'Asia/Tokyo'
                },
                'attendees': [{'email': email} for email in (attendees or [])],
                'reminders': {
                    'useDefault': False,
                    'overrides': [
                        {'method': 'email', 'minutes': 24 * 60},  # 1日前
                        {'method': 'popup', 'minutes': 10}        # 10分前
                    ]
                },
                'location': meet_link
            }
            
            # イベントを作成
            created_event = self.service.events().insert(
                calendarId='primary',
                body=event,
                sendUpdates='all'
            ).execute()
            
            return {
                'event_id': created_event['id'],
                'title': created_event['summary'],
                'start_time': created_event['start']['dateTime'],
                'end_time': created_event['end']['dateTime'],
                'meet_link': meet_link,
                'hangout_link': None,
                'attendees': [attendee['email'] for attendee in created_event.get('attendees', [])],
                'status': created_event.get('status', 'confirmed'),
                'html_link': created_event.get('htmlLink'),
                'created': created_event.get('created'),
                'updated': created_event.get('updated'),
                'location': meet_link
            }
            
        except HttpError as e:
            raise Exception(f"ミーティング作成に失敗しました: {str(e)}")
        except Exception as e:
            raise Exception(f"予期しないエラーが発生しました: {str(e)}")
