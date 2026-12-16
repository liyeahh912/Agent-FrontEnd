#!/usr/bin/env python3
"""
成交量趋势可视化工具
"""

import random
from datetime import datetime
from typing import Dict, Any

def visualize_volume_trend(time_range: str = "24h", title: str = None) -> Dict[str, Any]:
    """
    可视化电力市场成交量趋势，生成成交量图表
    
    Args:
        time_range: 时间范围：24h（24小时）、7d（7天）、30d（30天）
        title: 图表标题
    
    Returns:
        包含图表、统计分析和成交量分析的字典
    """
    print(f"🛠️  调用工具: visualize_volume_trend - time_range={time_range}")
    
    # 根据时间范围确定数据点数
    if time_range == "24h":
        data_points = 24
        time_label = "24小时"
    elif time_range == "7d":
        data_points = 168  # 7天 * 24小时
        time_label = "7天"
    else:  # 30d
        data_points = 720  # 30天 * 24小时
        time_label = "30天"
    
    # 生成成交量数据
    volumes = [random.uniform(1000, 5000) for _ in range(data_points)]
    
    # 计算统计信息
    min_volume = min(volumes)
    max_volume = max(volumes)
    avg_volume = sum(volumes) / len(volumes)
    total_volume = sum(volumes)
    volume_range = max_volume - min_volume
    
    # 创建文本图表
    chart_title = title or f"{time_label}电力市场成交量图"
    
    chart = f"""
📊 {chart_title}
{'='*60}
📈 统计信息:
  • 最低成交量: {min_volume:.0f} MWh
  • 最高成交量: {max_volume:.0f} MWh
  • 平均成交量: {avg_volume:.0f} MWh
  • 总成交量: {total_volume:.0f} MWh
  • 波动范围: {volume_range:.0f} MWh
  • 数据点数: {data_points} 个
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
    chart += f"\n💡 成交量分析:\n"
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
            "data_points": data_points
        },
        "analysis": {
            "market_activity": "高活跃度" if avg_volume > 3000 else ("中活跃度" if avg_volume > 2000 else "低活跃度"),
            "volume_volatility": "高波动" if volume_range > 2000 else ("中波动" if volume_range > 1000 else "低波动"),
            "recommended_range": f"{min_volume:.0f}-{max_volume:.0f} MWh",
            "trading_suggestion": "适合大额交易" if avg_volume > 3000 else ("适合常规交易" if avg_volume > 2000 else "适合小额交易")
        },
        "metadata": {
            "tool_name": "visualize_volume_trend",
            "execution_time": datetime.now().isoformat(),
            "parameters": {
                "time_range": time_range,
                "title": title
            }
        }
    }
    
    return result

if __name__ == "__main__":
    # 测试工具
    result = visualize_volume_trend()
    print(result["chart"])
    print("\n📊 统计信息:", result["statistics"])
    print("💡 分析建议:", result["analysis"])
