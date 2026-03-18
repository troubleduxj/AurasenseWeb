#!/usr/bin/env python3
"""
数据库迁移执行脚本
执行卡片显示字段优化的数据库迁移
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


async def execute_migration():
    """执行数据库迁移"""
    try:
        # 导入数据库连接
        from app.core.database import get_database
        
        print("=" * 60)
        print("开始执行数据库迁移：添加卡片显示字段")
        print("=" * 60)
        
        # 读取迁移脚本
        migration_file = project_root / "database" / "migrations" / "add_card_display_fields.sql"
        
        if not migration_file.exists():
            print(f"[错误]: 迁移文件不存在: {migration_file}")
            return False
        
        print(f"\n[读取迁移脚本]: {migration_file}")
        
        with open(migration_file, 'r', encoding='utf-8') as f:
            sql_content = f.read()
        
        # 分割SQL语句（按分号分割，但忽略注释中的分号）
        sql_statements = []
        current_statement = []
        
        for line in sql_content.split('\n'):
            stripped = line.strip()
            
            # 跳过空行和注释
            if not stripped or stripped.startswith('--'):
                continue
            
            current_statement.append(line)
            
            # 如果行以分号结尾，表示一个完整的语句
            if stripped.endswith(';'):
                sql_statements.append('\n'.join(current_statement))
                current_statement = []
        
        # 如果还有未完成的语句
        if current_statement:
            sql_statements.append('\n'.join(current_statement))
        
        print(f"\n[SQL解析]: 共解析出 {len(sql_statements)} 条SQL语句")
        
        # 获取数据库管理器
        db_manager = await get_database()
        
        # 执行迁移
        async with db_manager.get_connection() as conn:
            # 开始事务
            trans = conn.transaction()
            await trans.start()
            
            try:
                executed_count = 0
                
                for i, sql in enumerate(sql_statements, 1):
                    sql = sql.strip()
                    if not sql:
                        continue
                    
                    # 显示正在执行的SQL（简化显示）
                    sql_preview = sql[:100].replace('\n', ' ')
                    if len(sql) > 100:
                        sql_preview += "..."
                    
                    print(f"\n[{i}/{len(sql_statements)}] 执行: {sql_preview}")
                    
                    try:
                        # 如果是SELECT语句
                        if sql.strip().upper().startswith('SELECT'):
                            rows = await conn.fetch(sql)
                            executed_count += 1
                            
                            if rows:
                                print(f"   [成功] 查询成功，返回 {len(rows)} 行")
                                # 显示前5行结果
                                for row in rows[:5]:
                                    print(f"      {dict(row)}")
                                if len(rows) > 5:
                                    print(f"      ... 还有 {len(rows) - 5} 行")
                            else:
                                print(f"   [成功] 查询成功，无结果")
                        else:
                            # 执行其他语句（INSERT, UPDATE, ALTER等）
                            result = await conn.execute(sql)
                            executed_count += 1
                            print(f"   [成功] 执行成功: {result}")
                    
                    except Exception as e:
                        error_msg = str(e)
                        
                        # 检查是否是字段已存在的错误（可以忽略）
                        if 'already exists' in error_msg.lower() or '已经存在' in error_msg:
                            print(f"   [警告]: {error_msg}")
                            print(f"   [信息]: 字段已存在，跳过此步骤")
                            continue
                        else:
                            print(f"   [错误]: {error_msg}")
                            raise
                
                # 提交事务
                await trans.commit()
                
                print("\n" + "=" * 60)
                print(f"[成功] 数据库迁移执行成功！")
                print(f"   共执行 {executed_count} 条SQL语句")
                print("=" * 60)
                
                return True
            
            except Exception as e:
                # 回滚事务
                await trans.rollback()
                print("\n" + "=" * 60)
                print(f"[失败] 数据库迁移失败，已回滚所有更改")
                print(f"   错误信息: {e}")
                print("=" * 60)
                return False
    
    except Exception as e:
        print("\n" + "=" * 60)
        print(f"[错误] 执行迁移时发生错误")
        print(f"   错误信息: {e}")
        print("=" * 60)
        import traceback
        traceback.print_exc()
        return False


async def verify_migration():
    """验证迁移是否成功"""
    try:
        from app.core.database import get_database
        
        print("\n" + "=" * 60)
        print("验证数据库迁移结果")
        print("=" * 60)
        
        db_manager = await get_database()
        
        async with db_manager.get_connection() as conn:
            # 检查字段是否存在
            check_sql = """
            SELECT column_name, data_type, column_default 
            FROM information_schema.columns 
            WHERE table_name = 't_device_field' 
              AND column_name IN ('is_card_visible', 'card_display_order')
            ORDER BY column_name;
            """
            
            print("\n[步骤1] 检查新字段是否存在...")
            columns = await conn.fetch(check_sql)
            
            if len(columns) == 2:
                print("   [成功] 新字段已成功添加:")
                for col in columns:
                    print(f"      - {col['column_name']}: {col['data_type']} (默认值: {col['column_default']})")
            else:
                print(f"   [错误]: 只找到 {len(columns)} 个字段，应该是2个")
                return False
            
            # 检查焊机类型的配置
            check_data_sql = """
            SELECT 
                field_code, 
                field_name, 
                is_monitoring_key, 
                is_card_visible, 
                card_display_order 
            FROM t_device_field 
            WHERE device_type_code = 'welding' 
            ORDER BY card_display_order, field_code;
            """
            
            print("\n[步骤2] 检查焊机类型的字段配置...")
            fields = await conn.fetch(check_data_sql)
            
            if fields:
                print(f"   [成功] 找到 {len(fields)} 个焊机字段:")
                visible_count = 0
                for field in fields:
                    is_visible = field['is_card_visible']
                    display_order = field['card_display_order']
                    if is_visible:
                        visible_count += 1
                        print(f"      [显示] {field['field_code']}: {field['field_name']} (显示顺序: {display_order})")
                    else:
                        print(f"      [隐藏] {field['field_code']}: {field['field_name']}")
                
                print(f"\n   [统计]: {visible_count} 个字段设置为卡片显示")
            else:
                print("   [警告]: 未找到焊机类型的字段配置")
            
            print("\n" + "=" * 60)
            print("[完成] 验证完成！")
            print("=" * 60)
            
            return True
    
    except Exception as e:
        print(f"\n[错误] 验证失败: {e}")
        import traceback
        traceback.print_exc()
        return False


async def main():
    """主函数"""
    print("\n[数据库迁移工具]")
    print("   功能: 添加卡片显示字段 (is_card_visible, card_display_order)")
    print()
    
    # 执行迁移
    success = await execute_migration()
    
    if success:
        # 验证迁移
        await verify_migration()
        
        print("\n" + "=" * 60)
        print("[下一步操作]:")
        print("   1. 重启后端服务")
        print("   2. 清除浏览器缓存 (Ctrl+Shift+R)")
        print("   3. 测试字段配置保存功能")
        print("   4. 验证设备卡片显示")
        print("=" * 60)
        
        return 0
    else:
        print("\n[失败] 迁移失败，请检查错误信息")
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
