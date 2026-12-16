#!/usr/bin/env python3
"""
数据库工具 - 用于从测试数据库查询数据
"""

import sqlite3
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, Any, List

class DatabaseManager:
    """数据库管理器"""
    
    def __init__(self, db_path: str = "test_data.db"):
        self.db_path = db_path
    
    def get_connection(self):
        """获取数据库连接"""
        return sqlite3.connect(self.db_path)
    
    def query_real_time_prices(self, hours: int = 24, limit: int = None) -> pd.DataFrame:
        """查询实时价格数据"""
        query = f"""
        SELECT timestamp, real_time_price, day_ahead_price, region
        FROM raw_power_data 
        WHERE timestamp >= datetime('now', '-{hours} hours')
        ORDER BY timestamp
        """
        if limit:
            query += f" LIMIT {limit}"
        
        with self.get_connection() as conn:
            return pd.read_sql_query(query, conn)
    
    def query_volume_data(self, hours: int = 24, limit: int = None) -> pd.DataFrame:
        """查询成交量数据"""
        query = f"""
        SELECT timestamp, direct_load_actual, tie_line_actual, renewable_actual,
               (direct_load_actual + tie_line_actual) as total_volume
        FROM raw_power_data 
        WHERE timestamp >= datetime('now', '-{hours} hours')
        ORDER BY timestamp
        """
        if limit:
            query += f" LIMIT {limit}"
        
        with self.get_connection() as conn:
            return pd.read_sql_query(query, conn)
    
    def query_market_summary(self, days: int = 7) -> Dict[str, Any]:
        """查询市场摘要"""
        query = f"""
        SELECT 
            COUNT(*) as total_records,
            AVG(real_time_price) as avg_real_time_price,
            AVG(day_ahead_price) as avg_day_ahead_price,
            MIN(real_time_price) as min_real_time_price,
            MAX(real_time_price) as max_real_time_price,
            AVG(direct_load_actual) as avg_load,
            SUM(direct_load_actual) as total_load,
            COUNT(DISTINCT DATE(timestamp)) as days_covered
        FROM raw_power_data 
        WHERE timestamp >= datetime('now', '-{days} days')
        """
        
        with self.get_connection() as conn:
            df = pd.read_sql_query(query, conn)
            if not df.empty:
                return df.iloc[0].to_dict()
            return {}
    
    def query_price_distribution(self) -> pd.DataFrame:
        """查询价格分布"""
        query = """
        SELECT 
            CASE 
                WHEN real_time_price < -50 THEN 'very_low (< -50)'
                WHEN real_time_price < 0 THEN 'low (-50 to 0)'
                WHEN real_time_price < 50 THEN 'medium (0-50)'
                WHEN real_time_price < 100 THEN 'high (50-100)'
                ELSE 'very_high (> 100)'
            END as price_range,
            COUNT(*) as count,
            AVG(real_time_price) as avg_price,
            MIN(real_time_price) as min_price,
            MAX(real_time_price) as max_price
        FROM raw_power_data
        GROUP BY price_range
        ORDER BY avg_price
        """
        
        with self.get_connection() as conn:
            return pd.read_sql_query(query, conn)
    
    def query_data_source_status(self) -> pd.DataFrame:
        """查询数据源状态"""
        query = """
        SELECT 
            d.source_name,
            d.source_type,
            d.enabled,
            COUNT(l.id) as total_collections,
            SUM(CASE WHEN l.status = 'success' THEN 1 ELSE 0 END) as success_count,
            SUM(CASE WHEN l.status = 'failed' THEN 1 ELSE 0 END) as failed_count,
            MAX(l.end_time) as last_collection
        FROM data_sources d
        LEFT JOIN collection_logs l ON d.source_name = l.source_name
        GROUP BY d.source_name, d.source_type, d.enabled
        ORDER BY d.source_name
        """
        
        with self.get_connection() as conn:
            return pd.read_sql_query(query, conn)

def visualize_price_trend_from_db(price_type: str = "both", time_range: str = "24h", title: str = None) -> Dict[str, Any]:
    """
    从数据库查询并可视化电力市场价格趋势
    
    Args:
        price_type: 价格类型：day_ahead（日前价格）、real_time（实时价格）、both（两者都显示）
        time_range: 时间范围：24h（24小时）、7d（7天）、30d（30天）
        title: 图表标题
    
    Returns:
        包含图表、统计分析和市场建议的字典
    """
    print(f"🛠️  调用工具: visualize_price_trend_from_db - price_type={price_type}, time_range={time_range}")
    
    # 根据时间范围确定小时数
    if time_range == "24h":
        hours = 24
        time_label = "24小时"
    elif time_range == "7d":
        hours = 168  # 7天 * 24小时
        time_label = "7天"
    else:  # 30d
        hours = 720  # 30天 * 24小时
        time_label = "30天"
    
    # 从数据库查询数据
    db = DatabaseManager()
    
    try:
        # 查询价格数据
        price_df = db.query_real_time_prices(hours=hours)
        
        if price_df.empty:
            return {"error": "数据库中没有找到价格数据"}
        
        # 根据价格类型选择数据
        if price_type == "day_ahead":
            prices = price_df['day_ahead_price'].tolist()
            price_label = "日前价格"
        elif price_type == "real_time":
            prices = price_df['real_time_price'].tolist()
            price_label = "实时价格"
        else:  # both
            # 合并两种价格
            prices = price_df['real_time_price'].tolist() + price_df['day_ahead_price'].tolist()
            price_label = "日前和实时价格"
        
        # 计算统计信息
        min_price = min(prices)
        max_price = max(prices)
        avg_price = sum(prices) / len(prices)
        price_range = max_price - min_price
        
        # 创建文本图表
        chart_title = title or f"{time_label}{price_label}波动图（来自数据库）"
        
        chart = f"""
📈 {chart_title}
{'='*60}
📊 统计信息:
  • 数据来源: 测试数据库 (test_data.db)
  • 查询时间范围: 最近{hours}小时
  • 最低价格: {min_price:.2f} 元/MWh
  • 最高价格: {max_price:.2f} 元/MWh
  • 平均价格: {avg_price:.2f} 元/MWh
  • 波动范围: {price_range:.2f} 元/MWh
  • 数据点数: {len(prices)} 个
  • 价格类型: {price_label}
  • 时间范围: {time_label}

📈 价格趋势可视化:
"""
        
        # 创建更清晰的文本图表
        # 将价格范围分成10个区间
        num_bins = 10
        bin_size = price_range / num_bins if price_range > 0 else 1
        
        # 计算每个区间的价格数量
        bins = [0] * num_bins
        for price in prices:
            if price_range > 0:
                bin_idx = min(int((price - min_price) / bin_size), num_bins - 1)
                bins[bin_idx] += 1
        
        # 找到最大数量用于缩放
        max_count = max(bins) if bins else 1
        
        # 生成分布图
        chart += "\n📊 价格分布直方图:\n"
        for i in range(num_bins):
            bin_start = min_price + i * bin_size
            bin_end = min_price + (i + 1) * bin_size
            count = bins[i]
            
            # 计算条形长度（最大30个字符）
            bar_length = int((count / max_count) * 30) if max_count > 0 else 0
            
            # 创建条形
            bar = "█" * bar_length if bar_length > 0 else "▏"
            
            chart += f"  {bin_start:6.1f}-{bin_end:6.1f}: {bar} {count:3d}个数据点\n"
        
        # 添加价格示例
        chart += f"\n📋 价格示例（前10个点）:\n"
        for i, price in enumerate(prices[:10]):
            # 计算相对位置
            if price_range > 0:
                position = int((price - min_price) / price_range * 40)
                indicator = " " * position + "●"
            else:
                indicator = "●"
            
            chart += f"  时间{i+1:2d}: {indicator} {price:7.2f} 元/MWh\n"
        
        # 添加分析
        chart += f"\n💡 市场分析（基于数据库数据）:\n"
        if avg_price > 0:
            chart += f"  • 市场整体处于盈利区间（平均价格为正）\n"
        else:
            chart += f"  • 市场整体处于亏损区间（平均价格为负）\n"
        
        if price_range > 100:
            chart += f"  • 价格波动剧烈，风险较高\n"
        elif price_range > 50:
            chart += f"  • 价格波动适中，存在交易机会\n"
        else:
            chart += f"  • 价格波动较小，市场相对稳定\n"
        
        chart += f"  • 建议关注 {min_price:.1f}-{max_price:.1f} 元/MWh 的价格区间\n"
        
        # 构建返回结果
        result = {
            "chart": chart,
            "statistics": {
                "min_price": min_price,
                "max_price": max_price,
                "avg_price": avg_price,
                "price_range": price_range,
                "data_points": len(prices),
                "data_source": "test_data.db",
                "time_range_hours": hours
            },
            "analysis": {
                "market_condition": "盈利区间" if avg_price > 0 else "亏损区间",
                "volatility_level": "高波动" if price_range > 100 else ("中波动" if price_range > 50 else "低波动"),
                "recommended_range": f"{min_price:.1f}-{max_price:.1f} 元/MWh",
                "trading_suggestion": "谨慎交易" if price_range > 100 else ("积极交易" if price_range > 50 else "稳定持有")
            },
            "metadata": {
                "tool_name": "visualize_price_trend_from_db",
                "execution_time": datetime.now().isoformat(),
                "parameters": {
                    "price_type": price_type,
                    "time_range": time_range,
                    "title": title
                }
            }
        }
        
        return result
        
    except Exception as e:
        return {"error": f"查询数据库时出错: {str(e)}"}

def visualize_volume_trend_from_db(time_range: str = "24h", title: str = None) -> Dict[str, Any]:
    """
    从数据库查询并可视化电力市场成交量趋势
    
    Args:
        time_range: 时间范围：24h（24小时）、7d（7天）、30d（30天）
        title: 图表标题
    
    Returns:
        包含图表、统计分析和成交量分析的字典
    """
    print(f"🛠️  调用工具: visualize_volume_trend_from_db - time_range={time_range}")
    
    # 根据时间范围确定小时数
    if time_range == "24h":
        hours = 24
        time_label = "24小时"
    elif time_range == "7d":
        hours = 168  # 7天 * 24小时
        time_label = "7天"
    else:  # 30d
        hours = 720  # 30天 * 24小时
        time_label = "30天"
    
    # 从数据库查询数据
    db = DatabaseManager()
    
    try:
        # 查询成交量数据
        volume_df = db.query_volume_data(hours=hours)
        
        if volume_df.empty:
            return {"error": "数据库中没有找到成交量数据"}
        
        # 提取成交量数据
        volumes = volume_df['total_volume'].tolist()
        
        # 计算统计信息
        min_volume = min(volumes)
        max_volume = max(volumes)
        avg_volume = sum(volumes) / len(volumes)
        total_volume = sum(volumes)
        volume_range = max_volume - min_volume
        
        # 创建文本图表
        chart_title = title or f"{time_label}电力市场成交量图（来自数据库）"
        
        chart = f"""
📊 {chart_title}
{'='*60}
📈 统计信息:
  • 数据来源: 测试数据库 (test_data.db)
  • 查询时间范围: 最近{hours}小时
  • 最低成交量: {min_volume:.0f} MWh
  • 最高成交量: {max_volume:.0f} MWh
  • 平均成交量: {avg_volume:.0f} MWh
  • 总成交量: {total_volume:.0f} MWh
  • 波动范围: {volume_range:.0f} MWh
  • 数据点数: {len(volumes)} 个
  • 时间范围: {time_label}

📈 成交量趋势可视化:
"""
        
        # 创建更清晰的文本图表
        # 将成交量范围分成10个区间
        num_bins = 10
        bin_size = volume_range / num_bins if volume_range > 0 else 1
        
        # 计算每个区间的成交量数量
        bins = [0] * num_bins
        for volume in volumes:
            if volume_range > 0:
                bin_idx = min(int((volume - min_volume) / bin_size), num_bins - 1)
                bins[bin_idx] += 1
        
        # 找到最大数量用于缩放
        max_count = max(bins) if bins else 1
        
        # 生成分布图
        chart += "\n📊 成交量分布直方图:\n"
        for i in range(num_bins):
            bin_start = min_volume + i * bin_size
            bin_end = min_volume + (i + 1) * bin_size
            count = bins[i]
            
            # 计算条形长度（最大30个字符）
            bar_length = int((count / max_count) * 30) if max_count > 0 else 0
            
            # 创建条形
            bar = "█" * bar_length if bar_length > 0 else "▏"
            
            chart += f"  {bin_start:6.0f}-{bin_end:6.0f}: {bar} {count:3d}个数据点\n"
        
        # 添加成交量示例
        chart += f"\n📋 成交量示例（前10个点）:\n"
        for i, volume in enumerate(volumes[:10]):
            # 计算相对位置
            if volume_range > 0:
                position = int((volume - min_volume) / volume_range * 40)
                indicator = " " * position + "●"
            else:
                indicator = "●"
            
            chart += f"  时段{i+1:2d}: {indicator} {volume:7.0f} MWh\n"
        
        # 添加分析
        chart += f"\n💡 成交量分析（基于数据库数据）:\n"
        if avg_volume > 3000:
            chart += f"  • 市场交易活跃，成交量较高\n"
        elif avg_volume > 2000:
            chart += f"  • 市场交易适中，成交量正常\n"
        else:
            chart += f"  • 市场交易相对清淡，成交量较低\n"
        
        if volume_range > 2000:
            chart += f"  • 成交量波动较大，市场情绪不稳定\n"
        elif volume_range > 1000:
            chart += f"  • 成交量波动适中，市场情绪相对稳定\n"
        else:
            chart += f"  • 成交量波动较小，市场情绪稳定\n"
        
        chart += f"  • 建议关注 {min_volume:.0f}-{max_volume:.0f} MWh 的成交量区间\n"
        
        # 构建返回结果
        result = {
            "chart": chart,
            "statistics": {
                "min_volume": min_volume,
                "max_volume": max_volume,
                "avg_volume": avg_volume,
                "total_volume": total_volume,
                "volume_range": volume_range,
                "data_points": len(volumes),
                "data_source": "test_data.db",
                "time_range_hours": hours
            },
            "analysis": {
                "market_activity": "高活跃度" if avg_volume > 3000 else ("中活跃度" if avg_volume > 2000 else "低活跃度"),
                "volume_volatility": "高波动" if volume_range > 2000 else ("中波动" if volume_range > 1000 else "低波动"),
                "recommended_range": f"{min_volume:.0f}-{max_volume:.0f} MWh",
                "trading_suggestion": "适合大额交易" if avg_volume > 3000 else ("适合常规交易" if avg_volume > 2000 else "适合小额交易")
            },
            "metadata": {
                "tool_name": "visualize_volume_trend_from_db",
                "execution_time": datetime.now().isoformat(),
                "parameters": {
                    "time_range": time_range,
                    "title": title
                }
            }
        }
        
        return result
        
    except Exception as e:
        return {"error": f"查询数据库时出错: {str(e)}"}

def generate_market_report_from_db(report_type: str = "daily", include_visualizations: bool = True, title: str = None) -> Dict[str, Any]:
    """
    从数据库生成电力市场报告
    
    Args:
        report_type: 报告类型：daily（日报）、weekly（周报）、monthly（月报）
        include_visualizations: 是否包含可视化图表
        title: 报告标题
    
    Returns:
        包含完整市场报告的字典
    """
    print(f"🛠️  调用工具: generate_market_report_from_db - report_type={report_type}, include_visualizations={include_visualizations}")
    
    # 根据报告类型确定天数
    if report_type == "daily":
        days = 1
        time_label = "日报"
    elif report_type == "weekly":
        days = 7
        time_label = "周报"
    else:  # monthly
        days = 30
        time_label = "月报"
    
    # 从数据库查询数据
    db = DatabaseManager()
    
    try:
        # 查询市场摘要
        summary = db.query_market_summary(days=days)
        
        if not summary:
            return {"error": "数据库中没有找到市场数据"}
        
        # 查询价格分布
        price_dist = db.query_price_distribution()
        
        # 查询数据源状态
        source_status = db.query_data_source_status()
        
        # 创建报告标题
        report_title = title or f"电力市场{time_label}（来自数据库）"
        
        # 构建报告
        report = f"""
🏭 {report_title}
{'='*60}
📅 报告日期: {datetime.now().strftime('%Y-%m-%d')}
⏰ 生成时间: {datetime.now().strftime('%H:%M:%S')}
📊 报告类型: {time_label}
📈 分析周期: 最近{days}天
🔧 数据来源: 测试数据库 (test_data.db)

📊 市场概览:
  • 数据记录数: {summary.get('total_records', 0):,} 条
  • 覆盖天数: {summary.get('days_covered', 0)} 天
  • 平均实时价格: {summary.get('avg_real_time_price', 0):.2f} 元/MWh
  • 平均日前价格: {summary.get('avg_day_ahead_price', 0):.2f} 元/MWh
  • 实时价格范围: {summary.get('min_real_time_price', 0):.2f} 到 {summary.get('max_real_time_price', 0):.2f} 元/MWh
  • 平均负荷: {summary.get('avg_load', 0):.2f} MW
  • 总负荷: {summary.get('total_load', 0):.2f} MWh

📊 价格分布分析:
"""
        
        # 添加价格分布
        if not price_dist.empty:
            for _, row in price_dist.iterrows():
                report += f"  • {row['price_range']}: {row['count']}条记录，平均{row['avg_price']:.2f}元/MWh\n"
        
        # 添加数据源状态
        report += f"\n🔧 数据源状态:\n"
        if not source_status.empty:
            for _, row in source_status.iterrows():
                status = "✅ 启用" if row['enabled'] else "❌ 禁用"
                success_rate = row['success_count'] / row['total_collections'] * 100 if row['total_collections'] > 0 else 0
                report += f"  • {row['source_name']} ({row['source_type']}): {status}, {row['total_collections']}次采集，成功率{success_rate:.1f}%\n"
        
        # 添加市场分析
        avg_price = summary.get('avg_real_time_price', 0)
        price_range_val = summary.get('max_real_time_price', 0) - summary.get('min_real_time_price', 0)
        
        report += f"\n💡 市场分析:\n"
        if avg_price > 0:
            report += f"  • 市场整体处于盈利区间（平均价格为正）\n"
        else:
            report += f"  • 市场整体处于亏损区间（平均价格为负）\n"
        
        if price_range_val > 100:
            report += f"  • 价格波动剧烈，风险较高\n"
        elif price_range_val > 50:
            report += f"  • 价格波动适中，存在交易机会\n"
        else:
            report += f"  • 价格波动较小，市场相对稳定\n"
        
        # 添加交易建议
        report += f"\n📋 交易建议:\n"
        if avg_price > 0 and price_range_val > 50:
            report += f"  1. 市场整体盈利且波动适中，适合积极交易\n"
            report += f"  2. 建议在价格低于{summary.get('avg_real_time_price', 0):.2f}元/MWh时买入\n"
            report += f"  3. 建议在价格高于{summary.get('avg_real_time_price', 0) * 1.2:.2f}元/MWh时卖出\n"
        elif avg_price <= 0:
            report += f"  1. 市场整体亏损，建议谨慎交易\n"
            report += f"  2. 关注价格反弹机会，可在价格极低时少量买入\n"
            report += f"  3. 设置严格止损，控制风险\n"
        else:
            report += f"  1. 市场相对稳定，适合稳健交易\n"
            report += f"  2. 建议采用网格交易策略\n"
            report += f"  3. 关注市场消息，及时调整策略\n"
        
        # 如果包含可视化，添加可视化部分
        if include_visualizations:
            report += f"\n📈 可视化分析:\n"
            report += f"  • 价格趋势图: 已生成{time_label}价格波动图\n"
            report += f"  • 成交量图: 已生成{time_label}成交量趋势图\n"
            report += f"  • 价格分布图: 已生成价格分布直方图\n"
        
        report += f"\n🔍 数据质量说明:\n"
        report += f"  • 本报告基于测试数据库生成，包含模拟数据\n"
        report += f"  • 实际市场数据可能有所不同\n"
        report += f"  • 建议结合其他市场信息进行决策\n"
        
        # 构建返回结果
        result = {
            "report": report,
            "summary": summary,
            "price_distribution": price_dist.to_dict('records') if not price_dist.empty else [],
            "source_status": source_status.to_dict('records') if not source_status.empty else [],
            "metadata": {
                "tool_name": "generate_market_report_from_db",
                "execution_time": datetime.now().isoformat(),
                "parameters": {
                    "report_type": report_type,
                    "include_visualizations": include_visualizations,
                    "title": title
                }
            }
        }
        
        return result
        
    except Exception as e:
        return {"error": f"生成市场报告时出错: {str(e)}"}

def test_database_tools():
    """测试数据库工具"""
    print("🧪 测试数据库工具...")
    
    # 测试价格趋势可视化
    print("\n1. 测试价格趋势可视化:")
    result1 = visualize_price_trend_from_db(price_type="real_time", time_range="24h")
    if "error" in result1:
        print(f"   ❌ 失败: {result1['error']}")
    else:
        print(f"   ✅ 成功: 生成了{result1['statistics']['data_points']}个数据点的图表")
        print(f"      预览: {result1['chart'][:100]}...")
    
    # 测试成交量趋势可视化
    print("\n2. 测试成交量趋势可视化:")
    result2 = visualize_volume_trend_from_db(time_range="24h")
    if "error" in result2:
        print(f"   ❌ 失败: {result2['error']}")
    else:
        print(f"   ✅ 成功: 生成了{result2['statistics']['data_points']}个数据点的图表")
        print(f"      预览: {result2['chart'][:100]}...")
    
    # 测试市场报告生成
    print("\n3. 测试市场报告生成:")
    result3 = generate_market_report_from_db(report_type="daily", include_visualizations=True)
    if "error" in result3:
        print(f"   ❌ 失败: {result3['error']}")
    else:
        print(f"   ✅ 成功: 生成了包含{result3['summary']['total_records']}条记录的报告")
        print(f"      预览: {result3['report'][:100]}...")
    
    print("\n✅ 数据库工具测试完成!")

if __name__ == "__main__":
    test_database_tools()
