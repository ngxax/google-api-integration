#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
セキュリティチェックスクリプト
GitHubにアップロードする前の機密情報漏洩をチェックします
"""

import os
import re
import json
from pathlib import Path
from typing import List, Dict, Tuple


class SecurityChecker:
    """セキュリティチェッククラス"""
    
    def __init__(self):
        """初期化"""
        self.sensitive_patterns = [
            # APIキー・トークン
            r'api[_-]?key["\']?\s*[:=]\s*["\'][^"\']+["\']',
            r'api[_-]?secret["\']?\s*[:=]\s*["\'][^"\']+["\']',
            r'access[_-]?token["\']?\s*[:=]\s*["\'][^"\']+["\']',
            r'bearer[_-]?token["\']?\s*[:=]\s*["\'][^"\']+["\']',
            
            # パスワード
            r'password["\']?\s*[:=]\s*["\'][^"\']+["\']',
            r'passwd["\']?\s*[:=]\s*["\'][^"\']+["\']',
            r'pwd["\']?\s*[:=]\s*["\'][^"\']+["\']',
            
            # データベース情報
            r'database[_-]?url["\']?\s*[:=]\s*["\'][^"\']+["\']',
            r'db[_-]?host["\']?\s*[:=]\s*["\'][^"\']+["\']',
            r'db[_-]?user["\']?\s*[:=]\s*["\'][^"\']+["\']',
            r'db[_-]?password["\']?\s*[:=]\s*["\'][^"\']+["\']',
            
            # メール情報
            r'email["\']?\s*[:=]\s*["\'][^"\']+@[^"\']+["\']',
            r'smtp[_-]?user["\']?\s*[:=]\s*["\'][^"\']+["\']',
            r'smtp[_-]?password["\']?\s*[:=]\s*["\'][^"\']+["\']',
            
            # 秘密鍵
            r'secret[_-]?key["\']?\s*[:=]\s*["\'][^"\']+["\']',
            r'private[_-]?key["\']?\s*[:=]\s*["\'][^"\']+["\']',
            r'encryption[_-]?key["\']?\s*[:=]\s*["\'][^"\']+["\']',
            
            # 認証ファイル
            r'service[_-]?account[_-]?file["\']?\s*[:=]\s*["\'][^"\']+\.json["\']',
            r'credentials[_-]?file["\']?\s*[:=]\s*["\'][^"\']+\.json["\']',
        ]
        
        self.excluded_files = [
            '.git',
            '.gitignore',
            'env.example',
            'README.md',
            'SECURITY_CHECKLIST.md',
            'security_check.py',
            '__pycache__',
            '.pytest_cache',
            'venv',
            '.venv',
            'node_modules',
            'SECURITY.md',
            'GMAIL_SETUP_GUIDE.md',
            'GMAIL_API_README.md',
            'GOOGLE_DRIVE_README.md',
            'INTERACTIVE_TOOLS_README.md',
        ]
        
        self.excluded_extensions = [
            '.pyc',
            '.pyo',
            '.pyd',
            '.so',
            '.dylib',
            '.dll',
            '.exe',
            '.log',
            '.tmp',
            '.temp',
        ]
    
    def check_sensitive_files(self) -> List[str]:
        """機密ファイルの存在をチェック"""
        sensitive_files = []
        
        # 機密ファイルのパターン
        sensitive_patterns = [
            '*.json',
            '.env',
            '.env.*',
            '*.key',
            '*.pem',
            '*.p12',
            '*.pfx',
            'credentials*',
            'service-account*',
            'secrets*',
            'tokens*',
        ]
        
        for pattern in sensitive_patterns:
            for file_path in Path('.').glob(pattern):
                if file_path.is_file() and not self._is_excluded_file(file_path.name):
                    sensitive_files.append(str(file_path))
        
        return sensitive_files
    
    def check_hardcoded_secrets(self) -> List[Tuple[str, str, int]]:
        """ハードコードされた機密情報をチェック"""
        issues = []
        
        for file_path in self._get_python_files():
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                    lines = content.split('\n')
                    
                    for i, line in enumerate(lines, 1):
                        for pattern in self.sensitive_patterns:
                            matches = re.finditer(pattern, line, re.IGNORECASE)
                            for match in matches:
                                issues.append((file_path, match.group(), i))
            except Exception as e:
                print(f"⚠️ ファイル読み込みエラー: {file_path} - {e}")
        
        return issues
    
    def check_env_usage(self) -> List[str]:
        """環境変数の使用状況をチェック"""
        issues = []
        
        for file_path in self._get_python_files():
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                    
                    # ハードコードされた値のパターン
                    hardcoded_patterns = [
                        r'["\'][a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}["\']',  # メール
                        r'["\'][a-zA-Z0-9]{20,}["\']',  # 長い文字列（APIキーなど）
                        r'["\']mongodb://[^"\']+["\']',  # MongoDB URL
                        r'["\']postgresql://[^"\']+["\']',  # PostgreSQL URL
                        r'["\']mysql://[^"\']+["\']',  # MySQL URL
                    ]
                    
                    for pattern in hardcoded_patterns:
                        matches = re.finditer(pattern, content)
                        for match in matches:
                            if not self._is_placeholder_value(match.group()):
                                issues.append(f"{file_path}: {match.group()}")
            except Exception as e:
                print(f"⚠️ ファイル読み込みエラー: {file_path} - {e}")
        
        return issues
    
    def check_gitignore(self) -> List[str]:
        """gitignoreファイルの設定をチェック"""
        issues = []
        
        gitignore_path = Path('.gitignore')
        if not gitignore_path.exists():
            issues.append(".gitignoreファイルが存在しません")
            return issues
        
        with open(gitignore_path, 'r', encoding='utf-8') as f:
            gitignore_content = f.read()
        
        # 必須の除外パターン
        required_patterns = [
            '*.json',
            '.env',
            '.env.*',
            '*.key',
            '*.pem',
            'credentials*',
            'service-account*',
        ]
        
        for pattern in required_patterns:
            if pattern not in gitignore_content:
                issues.append(f".gitignoreに '{pattern}' が含まれていません")
        
        return issues
    
    def check_env_example(self) -> List[str]:
        """env.exampleファイルの設定をチェック"""
        issues = []
        
        env_example_path = Path('env.example')
        if not env_example_path.exists():
            issues.append("env.exampleファイルが存在しません")
            return issues
        
        with open(env_example_path, 'r', encoding='utf-8') as f:
            env_content = f.read()
        
        # プレースホルダー値のチェック
        placeholder_patterns = [
            r'your_.*_here',
            r'your-.*@.*\.com',
            r'localhost',
            r'example\.com',
        ]
        
        # 実際の値が含まれていないかチェック
        sensitive_patterns = [
            r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}',  # メール
            r'[a-zA-Z0-9]{20,}',  # 長い文字列
        ]
        
        for pattern in sensitive_patterns:
            matches = re.finditer(pattern, env_content)
            for match in matches:
                if not self._is_placeholder_value(match.group()):
                    issues.append(f"env.exampleに実際の値が含まれている可能性: {match.group()}")
        
        return issues
    
    def _get_python_files(self) -> List[str]:
        """Pythonファイルのリストを取得"""
        python_files = []
        
        for file_path in Path('.').rglob('*.py'):
            # .venvディレクトリを除外
            if '.venv' in str(file_path) or 'venv' in str(file_path):
                continue
            # 除外ファイルをチェック
            if not self._is_excluded_file(file_path.name):
                python_files.append(str(file_path))
        
        return python_files
    
    def _is_excluded_file(self, filename: str) -> bool:
        """除外ファイルかどうかをチェック"""
        return any(filename.startswith(excluded) for excluded in self.excluded_files)
    
    def _is_placeholder_value(self, value: str) -> bool:
        """プレースホルダー値かどうかをチェック"""
        placeholder_indicators = [
            'your_',
            'example',
            'placeholder',
            'localhost',
            'test',
            'demo',
            'sample',
        ]
        
        return any(indicator in value.lower() for indicator in placeholder_indicators)
    
    def run_full_check(self) -> Dict[str, any]:
        """完全なセキュリティチェックを実行"""
        print("🔒 セキュリティチェックを開始します...")
        print("=" * 50)
        
        results = {
            'sensitive_files': self.check_sensitive_files(),
            'hardcoded_secrets': self.check_hardcoded_secrets(),
            'env_usage': self.check_env_usage(),
            'gitignore': self.check_gitignore(),
            'env_example': self.check_env_example(),
        }
        
        # 結果の表示
        self._display_results(results)
        
        # 総合評価
        total_issues = sum(len(issues) for issues in results.values())
        self._display_summary(total_issues)
        
        return results
    
    def _display_results(self, results: Dict[str, any]):
        """結果を表示"""
        # 機密ファイル
        if results['sensitive_files']:
            print("❌ 機密ファイルが検出されました:")
            for file_path in results['sensitive_files']:
                print(f"  - {file_path}")
        else:
            print("✅ 機密ファイルは検出されませんでした")
        
        print()
        
        # ハードコードされた機密情報
        if results['hardcoded_secrets']:
            print("❌ ハードコードされた機密情報が検出されました:")
            for file_path, match, line_num in results['hardcoded_secrets']:
                print(f"  - {file_path}:{line_num} - {match}")
        else:
            print("✅ ハードコードされた機密情報は検出されませんでした")
        
        print()
        
        # 環境変数の使用
        if results['env_usage']:
            print("⚠️ 環境変数の使用に関する問題:")
            for issue in results['env_usage']:
                print(f"  - {issue}")
        else:
            print("✅ 環境変数の使用に問題はありません")
        
        print()
        
        # gitignore
        if results['gitignore']:
            print("❌ .gitignoreの設定に問題があります:")
            for issue in results['gitignore']:
                print(f"  - {issue}")
        else:
            print("✅ .gitignoreの設定は適切です")
        
        print()
        
        # env.example
        if results['env_example']:
            print("❌ env.exampleの設定に問題があります:")
            for issue in results['env_example']:
                print(f"  - {issue}")
        else:
            print("✅ env.exampleの設定は適切です")
    
    def _display_summary(self, total_issues: int):
        """総合評価を表示"""
        print("=" * 50)
        if total_issues == 0:
            print("🎉 セキュリティチェック完了: 問題は検出されませんでした")
            print("✅ GitHubにアップロードしても安全です")
        else:
            print(f"⚠️ セキュリティチェック完了: {total_issues}個の問題が検出されました")
            print("❌ 問題を解決してからGitHubにアップロードしてください")
        
        print("=" * 50)


def main():
    """メイン関数"""
    checker = SecurityChecker()
    results = checker.run_full_check()
    
    # 終了コード
    total_issues = sum(len(issues) for issues in results.values())
    exit_code = 1 if total_issues > 0 else 0
    
    print(f"\n終了コード: {exit_code}")
    return exit_code


if __name__ == "__main__":
    exit(main())
