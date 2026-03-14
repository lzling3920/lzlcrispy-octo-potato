#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
个人微习惯追踪器 (Micro-Habit Tracker)

一个简洁的命令行习惯追踪工具，帮助用户记录和管理日常微习惯。
使用 JSON 文件进行数据持久化存储。
"""

import json
import os
import sys
from datetime import datetime, timedelta
from typing import Dict, List, Optional


# 常量定义
DATA_FILE = "habits.json"


def load_data() -> Dict:
    """
    从 JSON 文件加载习惯数据。
    
    Returns:
        Dict: 包含所有习惯数据的字典
    """
    if not os.path.exists(DATA_FILE):
        return {"habits": {}}
    
    try:
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError) as e:
        print(f"⚠️  数据文件读取错误: {e}")
        print("🔄 创建新的数据文件...")
        return {"habits": {}}


def save_data(data: Dict) -> None:
    """
    将习惯数据保存到 JSON 文件。
    
    Args:
        data: 要保存的习惯数据字典
    """
    try:
        with open(DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except IOError as e:
        print(f"❌ 保存数据失败: {e}")


def add_habit(data: Dict, habit_name: str) -> bool:
    """
    添加新习惯。
    
    Args:
        data: 习惯数据字典
        habit_name: 习惯名称
    
    Returns:
        bool: 添加成功返回 True，已存在返回 False
    """
    if habit_name in data["habits"]:
        return False
    
    data["habits"][habit_name] = {
        "created_at": datetime.now().isoformat(),
        "check_ins": []
    }
    return True


def check_in(data: Dict, habit_name: str, allow_multiple_per_day: bool = False) -> bool:
    """
    为指定习惯打卡。
    
    Args:
        data: 习惯数据字典
        habit_name: 习惯名称
        allow_multiple_per_day: 是否允许同一天多次打卡，默认为 False
    
    Returns:
        bool: 打卡成功返回 True，已打卡或习惯不存在返回 False
    """
    if habit_name not in data["habits"]:
        return False
    
    today = datetime.now().date()
    check_ins = data["habits"][habit_name]["check_ins"]
    
    # 检查今天是否已经打卡（如果不允许多次打卡）
    if not allow_multiple_per_day:
        for check_in in check_ins:
            check_date = datetime.fromisoformat(check_in).date()
            if check_date == today:
                return False  # 今天已经打过卡了
    
    # 添加打卡记录
    check_ins.append(datetime.now().isoformat())
    return True


def calculate_streak(check_ins: List[str]) -> int:
    """
    计算当前连续打卡天数。
    
    Args:
        check_ins: 打卡记录列表（ISO 格式时间字符串）
    
    Returns:
        int: 当前连续打卡天数
    """
    if not check_ins:
        return 0
    
    # 提取所有打卡日期并去重
    dates = set()
    for check_in in check_ins:
        date = datetime.fromisoformat(check_in).date()
        dates.add(date)
    
    # 按日期排序
    sorted_dates = sorted(dates, reverse=True)
    
    if not sorted_dates:
        return 0
    
    # 计算连续天数
    streak = 0
    today = datetime.now().date()
    
    # 如果今天没有打卡，从昨天开始计算
    check_date = today if today in sorted_dates else today - timedelta(days=1)
    
    for date in sorted_dates:
        if date == check_date:
            streak += 1
            check_date -= timedelta(days=1)
        elif date < check_date:
            break
    
    return streak


def delete_habit(data: Dict, habit_name: str) -> bool:
    """
    删除习惯及其所有记录。
    
    Args:
        data: 习惯数据字典
        habit_name: 习惯名称
    
    Returns:
        bool: 删除成功返回 True，不存在返回 False
    """
    if habit_name not in data["habits"]:
        return False
    
    del data["habits"][habit_name]
    return True


def show_statistics(data: Dict) -> None:
    """
    显示所有习惯的统计信息。
    
    Args:
        data: 习惯数据字典
    """
    if not data["habits"]:
        print("\n📭 还没有任何习惯记录。")
        return
    
    print("\n" + "=" * 50)
    print("📊 习惯统计")
    print("=" * 50)
    
    for habit_name, habit_data in data["habits"].items():
        check_ins = habit_data["check_ins"]
        total_count = len(check_ins)
        streak = calculate_streak(check_ins)
        
        print(f"\n📝 {habit_name}")
        print(f"   总打卡次数: {total_count}")
        print(f"   当前连续: {streak} 天 🔥")
        
        if check_ins:
            last_check = max(datetime.fromisoformat(c) for c in check_ins)
            print(f"   上次打卡: {last_check.strftime('%Y-%m-%d %H:%M')}")
    
    print("\n" + "=" * 50)


def show_menu() -> None:
    """显示主菜单。"""
    print("\n" + "=" * 50)
    print("🐍 个人微习惯追踪器")
    print("=" * 50)
    print("1. ➕ 添加习惯")
    print("2. ✅ 今日打卡")
    print("3. 📊 查看统计")
    print("4. 🗑️  删除习惯")
    print("5. 🚪 退出程序")
    print("=" * 50)


def get_habit_choice(data: Dict, prompt: str) -> Optional[str]:
    """
    显示习惯列表并获取用户选择。
    
    Args:
        data: 习惯数据字典
        prompt: 提示信息
    
    Returns:
        Optional[str]: 选中的习惯名称，取消则返回 None
    """
    habits = list(data["habits"].keys())
    
    if not habits:
        print("\n📭 还没有任何习惯。请先添加一个习惯！")
        return None
    
    print(f"\n{prompt}")
    print("-" * 30)
    for i, habit in enumerate(habits, 1):
        print(f"{i}. {habit}")
    print("0. 取消")
    print("-" * 30)
    
    try:
        choice = input("请选择: ").strip()
        if choice == "0":
            return None
        
        index = int(choice) - 1
        if 0 <= index < len(habits):
            return habits[index]
        else:
            print("❌ 无效的选择！")
            return None
    except ValueError:
        print("❌ 请输入有效的数字！")
        return None


def main():
    """主程序入口。"""
    data = load_data()
    
    print("\n🎉 欢迎使用个人微习惯追踪器！")
    print("💡 小提示：每天坚持一点点，积少成多！")
    
    while True:
        show_menu()
        choice = input("请选择操作 (1-5): ").strip()
        
        if choice == "1":
            # 添加习惯
            habit_name = input("\n请输入习惯名称: ").strip()
            if not habit_name:
                print("❌ 习惯名称不能为空！")
                continue
            
            if add_habit(data, habit_name):
                save_data(data)
                print(f"✅ 习惯 '{habit_name}' 添加成功！")
            else:
                print(f"⚠️  习惯 '{habit_name}' 已存在！")
        
        elif choice == "2":
            # 打卡
            habit_name = get_habit_choice(data, "选择要打卡的习惯:")
            if habit_name:
                # 注意：这里设置 allow_multiple_per_day=False 表示每天只能打卡一次
                # 如果需要允许多次打卡，可以改为 True
                if check_in(data, habit_name, allow_multiple_per_day=False):
                    save_data(data)
                    print(f"✅ '{habit_name}' 打卡成功！")
                    streak = calculate_streak(data["habits"][habit_name]["check_ins"])
                    if streak > 1:
                        print(f"🔥 连续打卡 {streak} 天，继续保持！")
                else:
                    print(f"⚠️  '{habit_name}' 今天已经打过卡了！")
        
        elif choice == "3":
            # 查看统计
            show_statistics(data)
        
        elif choice == "4":
            # 删除习惯
            habit_name = get_habit_choice(data, "选择要删除的习惯:")
            if habit_name:
                confirm = input(f"确定要删除 '{habit_name}' 吗？此操作不可恢复！(y/n): ").strip().lower()
                if confirm == 'y':
                    if delete_habit(data, habit_name):
                        save_data(data)
                        print(f"✅ 习惯 '{habit_name}' 已删除！")
                    else:
                        print(f"❌ 删除失败！")
                else:
                    print("已取消删除操作。")
        
        elif choice == "5":
            # 退出
            print("\n👋 感谢使用，再见！")
            print("💪 坚持就是胜利！")
            sys.exit(0)
        
        else:
            print("❌ 无效的选择，请输入 1-5 之间的数字！")


if __name__ == "__main__":
    main()
