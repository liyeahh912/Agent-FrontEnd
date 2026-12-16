#!/usr/bin/env python3
"""
市场报告生成工具
"""

import random
from datetime import datetime
from typing import Dict, Any

def generate_market_report(report_type: str = "daily", include_visualizations: bool = True) -> Dict[str, Any]:
    """
    生成电力市场日报，包含价格和成交量分析
    
    Args:
        report_type: 报告类型：daily（日报）、weekly（周报）、monthly（月报）
        include_visualizations: 是否包含可视化图表
    
    Returns:
        包含市场报告、总结、建议和可视化图表的字典
    """
    print(f"🛠️  调用工具: generate_market_report - report_type={report_type}, include_visualizations={include_visualizations}")
    
    # 根据报告类型确定时间范围和数据点数
    if report_type == "daily":
        time_label = "日报"
        data_points = 24
        time_range = "24h"
    elif report_type == "weekly":
        time_label = "周报"
        data_points = 168  # 7天 * 24小时
        time_range = "7d"
    else:  # monthly
        time_label = "月报"
        data_points = 720  # 30天 * 24小时
        time_range = "30d"
    
    # 生成模拟数据
    day_ahead_prices = [random.uniform(-100, 100) for _ in range(data_points)]
    real_time_prices = [random.uniform(-150, 150) for _ in range(data_points)]
    volumes = [random.uniform(1000, 5000) for _ in range(data_points)]
    
    # 计算价格统计
    min_day_ahead = min(day_ahead_prices)
    max_day_ahead = max(day_ahead_prices)
    avg_day_ahead = sum(day_ahead_prices) / len(day_ahead_prices)
    
    min_real_time = min(real_time_prices)
    max_real_time = max(real_time_prices)
    avg_real_time = sum(real_time_prices) / len(real_time_prices)
    
    # 计算成交量统计
    min_volume = min(volumes)
    max_volume = max(volumes)
    avg_volume = sum(volumes) / len(volumes)
    total_volume = sum(volumes)
    
    # 创建报告
    report_date = datetime.now().strftime('%Y-%m-%d')
    
    report = f"""
🏭 电力市场{time_label}
{'='*60}
📅 报告日期: {report_date}
⏰ 生成时间: {datetime.now().strftime('%H:%M:%S')}
📊 报告类型: {time_label}
📈 分析周期: {time_range}

📊 价格分析:
  • 日前价格范围: {min_day_ahead:.1f} 到 {max_day_ahead:.1f} 元/MWh
  • 日前平均价格: {avg_day_ahead:.1f} 元/MWh
  • 实时价格范围: {min_real_time:.1f} 到 {max_real_time:.1f} 元/MWh
  • 实时平均价格: {avg_real_time:.1f} 元/MWh
  • 价差分析: 实时价格比日前价格{'高' if avg_real_time > avg_day_ahead else '低'} {abs(avg_real_time - avg_day_ahead):.1f} 元/MWh

📊 成交量分析:
  • 成交量范围: {min_volume:.0f} 到 {max_volume:.0f} MWh
  • 平均成交量: {avg_volume:.0f} MWh
  • 总成交量: {total_volume:.0f} MWh
  • 市场活跃度: {'高' if avg_volume > 3000 else ('中' if avg_volume > 2000 else '低')}

📈 市场趋势:
  • 价格趋势: {'上涨' if avg_real_time > avg_day_ahead else ('下跌' if avg_real_time < avg_day_ahead else '平稳')}
  • 成交量趋势: {'增加' if avg_volume > 3000 else ('稳定' if avg_volume > 2000 else '减少')}
  • 市场情绪: {'乐观' if avg_real_time > 0 and avg_volume > 3000 else ('谨慎' if avg_real_time < 0 or avg_volume < 2000 else '中性')}

🔍 关键发现:
  1. 价格波动性: {'高' if (max_real_time - min_real_time) > 100 else ('中' if (max_real_time - min_real_time) > 50 else '低')}
  2. 成交量稳定性: {'稳定' if (max_volume - min_volume) < 1000 else ('一般' if (max_volume - min_volume) < 2000 else '不稳定')}
  3. 市场效率: {'高效' if abs(avg_real_time - avg_day_ahead) < 20 else ('一般' if abs(avg_real_time - avg_day_ahead) < 40 else '低效')}
"""
    
    # 添加总结
    summary = f"""
📋 市场总结:
  • 整体表现: {'良好' if avg_real_time > 0 and avg_volume > 3000 else ('一般' if avg_real_time > -20 and avg_volume > 2000 else '疲软')}
  • 价格水平: {'合理' if -20 < avg_real_time < 80 else ('偏高' if avg_real_time >= 80 else '偏低')}
  • 交易活跃度: {'活跃' if avg_volume > 3000 else ('正常' if avg_volume > 2000 else '清淡')}
  • 市场风险: {'低风险' if (max_real_time - min_real_time) < 100 and (max_volume - min_volume) < 1500 else ('中风险' if (max_real_time - min_real_time) < 200 else '高风险')}
"""
    
    # 添加建议
    recommendations = f"""
💡 交易建议:
  1. 交易时机: {'适合买入' if avg_real_time < 0 else ('适合卖出' if avg_real_time > 50 else '适合观望')}
  2. 交易策略: {'积极交易' if avg_volume > 3000 and (max_real_time - min_real_time) > 50 else ('稳健交易' if avg_volume > 2000 else '保守交易')}
  3. 风险控制: 单笔交易不超过总资金的{'5%' if (max_real_time - min_real_time) > 100 else ('10%' if (max_real_time - min_real_time) > 50 else '15%')}
  4. 持仓建议: {'短线持仓' if (max_real_time - min_real_time) > 100 else ('中线持仓' if (max_real_time - min_real_time) > 50 else '长线持仓')}
"""
    
    # 构建返回结果
    result = {
        "report": report,
        "date": report_date,
        "summary": summary,
        "recommendations": recommendations,
        "statistics": {
            "prices": {
                "day_ahead": {
                    "min": min_day_ahead,
                    "max": max_day_ahead,
                    "avg": avg_day_ahead,
                    "range": max_day_ahead - min_day_ahead
                },
                "real_time": {
                    "min": min_real_time,
                    "max": max_real_time,
                    "avg": avg_real_time,
                    "range": max_real_time - min_real_time
                },
                "price_difference": avg_real_time - avg_day_ahead
            },
            "volumes": {
                "min": min_volume,
                "max": max_volume,
                "avg": avg_volume,
                "total": total_volume,
                "range": max_volume - min_volume
            }
        },
        "metadata": {
            "tool_name": "generate_market_report",
            "execution_time": datetime.now().isoformat(),
            "parameters": {
                "report_type": report_type,
                "include_visualizations": include_visualizations
            }
        }
    }
    
    # 如果包含可视化，添加简单的文本可视化
    if include_visualizations:
        # 简单的文本可视化
        visualizations = f"""
📉 简单可视化:
  价格分布: {'●' * int((avg_real_time + 150) / 300 * 20)} (实时价格: {avg_real_time:.1f})
  成交量分布: {'●' * int(avg_volume / 5000 * 20)} (平均成交量: {avg_volume:.0f})
  市场热度: {'🔥' * int(avg_volume / 1000)} (热度: {int(avg_volume / 1000)}/5)
"""
        result["visualizations"] = visualizations
    
    return result

if __name__ == "__main__":
    # 测试工具
    result = generate_market_report()
    print(result["report"])
    print(result["summary"])
    print(result["recommendations"])
    if "visualizations" in result:
        print(result["visualizations"])
    print("\n📊 详细统计:", result["statistics"])
