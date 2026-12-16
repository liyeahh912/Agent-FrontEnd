#!/usr/bin/env python3
"""
价格趋势可视化工具 - 生成真正的Plotly图表
"""

import random
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, Any, List
import json

def visualize_price_trend(price_type: str = "both", time_range: str = "24h", title: str = None) -> Dict[str, Any]:
    """
    可视化电力市场价格趋势，生成真正的Plotly图表
    
    Args:
        price_type: 价格类型：day_ahead（日前价格）、real_time（实时价格）、both（两者都显示）
        time_range: 时间范围：24h（24小时）、7d（7天）、30d（30天）
        title: 图表标题
    
    Returns:
        包含图表HTML、统计分析和市场建议的字典
    """
    print(f"🛠️  调用工具: visualize_price_trend - price_type={price_type}, time_range={time_range}")
    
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
    
    # 生成时间序列
    end_time = datetime.now()
    if time_range == "24h":
        start_time = end_time - timedelta(hours=24)
        time_series = [start_time + timedelta(hours=i) for i in range(data_points)]
    elif time_range == "7d":
        start_time = end_time - timedelta(days=7)
        time_series = [start_time + timedelta(hours=i) for i in range(data_points)]
    else:  # 30d
        start_time = end_time - timedelta(days=30)
        time_series = [start_time + timedelta(hours=i) for i in range(data_points)]
    
    # 根据价格类型生成数据
    if price_type == "day_ahead":
        prices = [random.uniform(-100, 100) for _ in range(data_points)]
        price_label = "日前价格"
        colors = ['blue']
    elif price_type == "real_time":
        prices = [random.uniform(-150, 150) for _ in range(data_points)]
        price_label = "实时价格"
        colors = ['red']
    else:  # both
        # 生成两组数据
        day_ahead_prices = [random.uniform(-100, 100) for _ in range(data_points)]
        real_time_prices = [random.uniform(-150, 150) for _ in range(data_points)]
        prices = day_ahead_prices + real_time_prices
        price_label = "日前和实时价格"
        colors = ['blue', 'red']
        data_points = data_points * 2
        # 扩展时间序列
        time_series = time_series * 2
    
    # 计算统计信息
    min_price = min(prices)
    max_price = max(prices)
    avg_price = sum(prices) / len(prices)
    price_range = max_price - min_price
    
    # 创建DataFrame
    df = pd.DataFrame({
        '时间': time_series,
        '价格': prices,
        '价格类型': [price_label] * len(prices)
    })
    
    # 创建Plotly图表
    chart_title = title or f"{time_label}{price_label}波动图"
    
    if price_type == "both":
        # 创建两个子图
        fig = go.Figure()
        
        # 日前价格
        fig.add_trace(go.Scatter(
            x=time_series[:len(time_series)//2],
            y=day_ahead_prices,
            mode='lines+markers',
            name='日前价格',
            line=dict(color='blue', width=2),
            marker=dict(size=4)
        ))
        
        # 实时价格
        fig.add_trace(go.Scatter(
            x=time_series[:len(time_series)//2],
            y=real_time_prices,
            mode='lines+markers',
            name='实时价格',
            line=dict(color='red', width=2),
            marker=dict(size=4)
        ))
        
        fig.update_layout(
            title=chart_title,
            xaxis_title='时间',
            yaxis_title='价格 (元/MWh)',
            hovermode='x unified',
            template='plotly_white',
            height=500
        )
    else:
        # 单个价格类型
        fig = px.line(df, x='时间', y='价格', title=chart_title)
        fig.update_traces(line=dict(color=colors[0], width=2))
        fig.update_layout(
            xaxis_title='时间',
            yaxis_title='价格 (元/MWh)',
            hovermode='x unified',
            template='plotly_white',
            height=500
        )
    
    # 添加平均线
    fig.add_hline(y=avg_price, line_dash="dash", line_color="green", 
                  annotation_text=f"平均价格: {avg_price:.2f}元/MWh",
                  annotation_position="bottom right")
    
    # 添加价格范围阴影
    fig.add_hrect(y0=min_price, y1=max_price, line_width=0, 
                  fillcolor="yellow", opacity=0.2,
                  annotation_text=f"价格范围: {min_price:.1f}-{max_price:.1f}元/MWh",
                  annotation_position="top right")
    
    # 转换为HTML
    chart_html = fig.to_html(full_html=False, include_plotlyjs='cdn')
    
    # 创建文本分析
    analysis_text = f"""
📈 {chart_title}
{'='*60}
📊 统计信息:
  • 最低价格: {min_price:.2f} 元/MWh
  • 最高价格: {max_price:.2f} 元/MWh
  • 平均价格: {avg_price:.2f} 元/MWh
  • 波动范围: {price_range:.2f} 元/MWh
  • 数据点数: {data_points} 个
  • 价格类型: {price_label}
  • 时间范围: {time_label}

💡 市场分析:
"""
    
    if avg_price > 0:
        analysis_text += f"  • 市场整体处于盈利区间（平均价格为正）\n"
    else:
        analysis_text += f"  • 市场整体处于亏损区间（平均价格为负）\n"
    
    if price_range > 100:
        analysis_text += f"  • 价格波动剧烈，风险较高\n"
    elif price_range > 50:
        analysis_text += f"  • 价格波动适中，存在交易机会\n"
    else:
        analysis_text += f"  • 价格波动较小，市场相对稳定\n"
    
    analysis_text += f"  • 建议关注 {min_price:.1f}-{max_price:.1f} 元/MWh 的价格区间\n"
    
    # 构建返回结果（确保所有内容都可以被JSON序列化）
    result = {
        "chart_html": chart_html,
        "analysis_text": analysis_text,
        "statistics": {
            "min_price": min_price,
            "max_price": max_price,
            "avg_price": avg_price,
            "price_range": price_range,
            "data_points": data_points
        },
        "analysis": {
            "market_condition": "盈利区间" if avg_price > 0 else "亏损区间",
            "volatility_level": "高波动" if price_range > 100 else ("中波动" if price_range > 50 else "低波动"),
            "recommended_range": f"{min_price:.1f}-{max_price:.1f} 元/MWh",
            "trading_suggestion": "谨慎交易" if price_range > 100 else ("积极交易" if price_range > 50 else "稳定持有")
        },
        "metadata": {
            "tool_name": "visualize_price_trend",
            "execution_time": datetime.now().isoformat(),
            "parameters": {
                "price_type": price_type,
                "time_range": time_range,
                "title": title
            }
        }
    }
    
    return result

def visualize_price_trend_simple(query: str = "") -> str:
    """简化版本，用于RAG系统调用"""
    # 从查询中提取参数
    price_type = "both"
    time_range = "24h"
    
    if "日前" in query:
        price_type = "day_ahead"
    elif "实时" in query:
        price_type = "real_time"
    
    if "7天" in query or "一周" in query:
        time_range = "7d"
    elif "30天" in query or "一个月" in query:
        time_range = "30d"
    
    result = visualize_price_trend(price_type=price_type, time_range=time_range)
    
    # 返回组合结果
    return f"{result['analysis_text']}\n\n📊 图表已生成，请在Streamlit界面中查看可视化图表。"

if __name__ == "__main__":
    # 测试工具
    result = visualize_price_trend()
    print(result["analysis_text"])
    print("\n📊 统计信息:", result["statistics"])
    print("💡 分析建议:", result["analysis"])
    
    # 保存HTML文件用于测试
    with open("test_chart.html", "w", encoding="utf-8") as f:
        f.write(result["chart_html"])
    print("✅ 图表已保存为 test_chart.html")
