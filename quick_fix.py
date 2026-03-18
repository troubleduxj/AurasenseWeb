#!/usr/bin/env python3
"""
快速修复脚本
1. 为切割机类型配置卡片显示字段
2. 验证配置
"""

import os
import sys
import asyncio
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# 设置Windows控制台编码
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')


async def fix_cutter_display():
    """为切割机类型配置卡片显示字段"""
    try:
        from app.core.database import get_database
        
        print("=" * 60)
        print("快速修复：为切割机类型配置卡片显示字段")
        print("=" * 60)
        
        # 读取SQL脚本
        sql_file = project_root / "database" / "migrations" / "add_cutter_card_display.sql"
        
        if not sql_file.exists():
            print(f"[错误]: SQL文件不存在: {sql_file}")
            return False
        
        print(f"\n[读取SQL脚本]: {sql_file}")
        
        with open(sql_file, 'r', encoding='utf-8') as f:
            sql_content = f.read()
        
        # 分割SQL语句
        sql_statements = []
        current_statement = []
        
        for line in sql_content.split('\n'):
            stripped = line.strip()
            
            if not stripped or stripped.startswith('--'):
                continue
            
            current_statement.append(line)
            
            if stripped.endswith(';'):
                sql_statements.append('\n'.join(current_statement))
                current_statement = []
        
        if current_statement:
            sql_statements.append('\n'.join(current_statement))
        
        print(f"\n[SQL解析]: 共解析出 {len(sql_statements)} 条SQL语句")
        
        # 获取数据库管理器
        db_manager = await get_database()
        
        # 执行SQL
        async with db_manager.get_connection() as conn:
            trans = conn.transaction()
            await trans.start()
            
            try:
                for i, sql in enumerate(sql_statements, 1):
                    sql = sql.strip()
                    if not sql:
                        continue
                    
                    sql_preview = sql[:80].replace('\n', ' ')
                    if len(sql) > 80:
                        sql_preview += "..."
                    
                    print(f"\n[{i}/{len(sql_statements)}] 执行: {sql_preview}")
                    
                    if sql.strip().upper().startswith('SELECT'):
                        rows = await conn.fetch(sql)
                        if rows:
                            print(f"   [成功] 查询返回 {len(rows)} 行")
                            for row in rows[:10]:
                                print(f"      {dict(row)}")
                            if len(rows) > 10:
                                print(f"      ... 还有 {len(rows) - 10} 行")
                        else:
                            print(f"   [成功] 查询无结果")
                    else:
                        result = await conn.execute(sql)
                        print(f"   [成功] {result}")
                
                await trans.commit()
                
                print("\n" + "=" * 60)
                print("[成功] 切割机类型卡片显示字段配置完成！")
                print("=" * 60)
                
                return True
            
            except Exception as e:
                await trans.rollback()
                print("\n" + "=" * 60)
                print(f"[失败] 配置失败，已回滚")
                print(f"   错误: {e}")
                print("=" * 60)
                return False
    
    except Exception as e:
        print(f"\n[错误] {e}")
        import traceback
        traceback.print_exc()
        return False


async def main():
    print("\n[快速修复工具]")
    print("   功能: 为切割机类型配置卡片显示字段")
    print()
    
    success = await fix_cutter_display()
    
    if success:
        print("\n" + "=" * 60)
        print("[下一步]:")
        print("   1. 后端代码已修复 tag_col 变量作用域问题")
        print("   2. 切割机类型已配置4个卡片显示字段")
        print("   3. 重启后端服务")
        print("   4. 刷新浏览器 (Ctrl+Shift+R)")
        print("=" * 60)
        return 0
    else:
        print("\n[失败] 修复失败")
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)

