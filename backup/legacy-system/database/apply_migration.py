#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""应用数据库迁移脚本"""

import sys
import psycopg2
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')

def apply_migration(sql_file):
    """应用 SQL 迁移文件"""
    try:
        # 读取 SQL 文件
        sql_path = Path(sql_file)
        if not sql_path.exists():
            print(f"❌ SQL 文件不存在: {sql_file}")
            return False
        
        with open(sql_path, 'r', encoding='utf-8') as f:
            sql_content = f.read()
        
        print(f"📄 读取迁移文件: {sql_path.name}")
        print("=" * 60)
        
        # 连接数据库
        conn = psycopg2.connect(
            host='127.0.0.1',
            port=5432,
            user='postgres',
            password='Hanatech@123',
            database='devicemonitorV3'
        )
        conn.autocommit = True
        cur = conn.cursor()
        
        print("🔗 已连接到数据库: devicemonitorV3")
        print("=" * 60)
        
        # 执行 SQL
        print("⚙️ 正在执行迁移...")
        cur.execute(sql_content)
        
        # 获取执行结果
        try:
            results = cur.fetchall()
            if results:
                print("\n📊 查询结果:")
                print("-" * 60)
                for row in results:
                    print(f"  {row}")
        except:
            pass
        
        # 验证字段
        print("\n" + "=" * 60)
        print("✅ 迁移执行成功！")
        print("=" * 60)
        
        # 显示最终表结构
        cur.execute("""
            SELECT column_name, data_type, is_nullable
            FROM information_schema.columns
            WHERE table_name = 't_device_type'
            ORDER BY ordinal_position
        """)
        
        print("\n📋 当前表结构:")
        print("-" * 60)
        fields = cur.fetchall()
        for field in fields:
            nullable = "可空" if field[2] == 'YES' else "必填"
            print(f"  {field[0]:<30} {field[1]:<25} {nullable}")
        
        print("-" * 60)
        print(f"总共 {len(fields)} 个字段")
        
        cur.close()
        conn.close()
        
        return True
        
    except Exception as e:
        print(f"\n❌ 迁移失败: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == '__main__':
    sql_file = 'database/migrations/add_missing_device_type_fields.sql'
    success = apply_migration(sql_file)
    sys.exit(0 if success else 1)

