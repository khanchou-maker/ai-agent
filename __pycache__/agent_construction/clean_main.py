#!/usr/bin/env python3
"""
查找所有使用proxies参数的代码
"""

import os
import re

def find_proxies_usage():
    """查找所有使用proxies的代码"""
    print("🔍 查找proxies参数使用")
    print("=" * 50)
    
    current_dir = os.getcwd()
    proxies_patterns = [
        r'proxies=',
        r'OpenAI\(.*proxies',
        r'client.*proxies',
        r'\.proxies\s*='
    ]
    
    found_files = []
    
    for root, dirs, files in os.walk(current_dir):
        # 跳过缓存目录
        if '__pycache__' in root or '.git' in root:
            continue
            
        for file in files:
            if file.endswith('.py'):
                file_path = os.path.join(root, file)
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                    
                    for pattern in proxies_patterns:
                        if re.search(pattern, content):
                            found_files.append(file_path)
                            print(f"❌ 发现proxies使用: {file_path}")
                            # 显示相关代码行
                            lines = content.split('\n')
                            for i, line in enumerate(lines, 1):
                                if 'proxies' in line:
                                    print(f"   第{i}行: {line.strip()}")
                            break
                            
                except Exception as e:
                    print(f"⚠️  读取文件失败 {file_path}: {e}")
    
    if not found_files:
        print("✅ 未发现明显的proxies参数使用")
    else:
        print(f"\n📋 发现 {len(found_files)} 个文件使用proxies")
    
    return found_files

def check_imports():
    """检查导入语句"""
    print("\n📦 检查导入语句")
    print("=" * 30)
    
    current_dir = os.getcwd()
    for root, dirs, files in os.walk(current_dir):
        for file in files:
            if file.endswith('.py'):
                file_path = os.path.join(root, file)
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                    
                    if 'from openai import' in content or 'import openai' in content:
                        print(f"📄 {file_path} 导入了openai")
                        
                except Exception as e:
                    continue

if __name__ == "__main__":
    find_proxies_usage()
    check_imports()