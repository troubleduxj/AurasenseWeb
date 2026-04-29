#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""检查数据源配置"""

import sys
import psycopg2

sys.stdout.reconfigure(encoding='utf-8')

try:
    conn = psycopg2.connect(
        host='127.0.0.1',
        port=5432,
        user='postgres',
        password='Hanatech@123',
        database='devicemonitorV3'
    )
    cur = conn.cursor()
    
    # 检查数据源表是否存在
    cur.execute("""
        SELECT table_name 
        FROM information_schema.tables 
        WHERE table_schema = 'public' 
        AND table_name LIKE '%datasource%'
    """)
    
    tables = [row[0] for row in cur.fetchall()]
    print("=" * 60)
    print("数据源相关表:")
    print("=" * 60)
    if tables:
        for t in tables:
            print(f"  ✅ {t}")
    else:
        print("  ❌ 未找到数据源表")
    
    # 如果表存在，查询数据
    if 't_datasource' in tables:
        print("\n" + "=" * 60)
        print("数据源数据:")
        print("=" * 60)
        
        # 查询总数
        cur.execute("SELECT COUNT(*) FROM t_datasource")
        total = cur.fetchone()[0]
        print(f"总数据源数量: {total}")
        
        # 查询 TDengine 类型的数据源
        cur.execute("""
            SELECT COUNT(*) FROM t_datasource 
            WHERE datasource_type = 'tdengine' AND is_active = true
        """)
        tdengine_count = cur.fetchone()[0]
        print(f"激活的 TDengine 数据源: {tdengine_count}")
        
        # 查询前3条数据
        cur.execute("""
            SELECT datasource_code, name, datasource_type, is_active 
            FROM t_datasource 
            LIMIT 5
        """)
        
        print("\n前5个数据源:")
        print("-" * 60)
        rows = cur.fetchall()
        if rows:
            for row in rows:
                status = "✅ 激活" if row[3] else "❌ 禁用"
                print(f"  编码: {row[0]:<20} 名称: {row[1]:<15} 类型: {row[2]:<12} {status}")
        else:
            print("  ⚠️ 暂无数据源")
    
    cur.close()
    conn.close()
    
except Exception as e:
    print(f"错误: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

