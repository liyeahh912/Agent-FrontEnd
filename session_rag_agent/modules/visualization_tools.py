#!/usr/bin/env python3
"""
可视化工具模块
提供价格波动可视化、成交量可视化、市场报告生成等功能
"""

import random
from datetime import datetime
from typing import List


class VisualizationTools:
    """可视化工具集"""
    
    @staticmethod
    def generate_price_chart(prices: List[float], title: str = "电力市场价格波动图") -> str:
        """生成价格波动图表（文本形式）"""
        if not prices:
            return "❌ 没有价格数据可生成图表"
        
        # 计算统计信息
        min_price = min(prices)
        max_price = max(prices)
        avg_price = sum(prices) / len(prices)
        price_range = max_price - min_price
        
        # 创建更友好的文本图表
        chart = f"""
📈 {title}
{'='*60}
📊 统计信息:
  • 最低价格: {min_price:.2f} 元/MWh
  • 最高价格: {max_price:.2f} 元/MWh
  • 平均价格: {avg_price:.2f} 元/MWh
  • 波动范围: {price_range:.2f} 元/MWh
  • 数据点数: {len(prices)} 个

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
        chart += f"\n💡 市场分析:\n"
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
        
        return chart
    
    @staticmethod
    def generate_volume_chart(volumes: List[float], title: str = "电力市场成交量图") -> str:
        """生成成交量图表（文本形式）"""
        if not volumes:
            return "❌ 没有成交量数据可生成图表"
        
        # 计算统计信息
        min_volume = min(volumes)
        max_volume = max(volumes)
        avg_volume = sum(volumes) / len(volumes)
        total_volume = sum(volumes)
        
        # 创建文本图表
        chart = f"""
📊 {title}
{'='*60}
统计信息:
  - 最低成交量: {min_volume:.0f} MWh
  - 最高成交量: {max_volume:.0f} MWh
  - 平均成交量: {avg_volume:.0f} MWh
  - 总成交量: {total_volume:.0f} MWh

成交量趋势图:
"""
        
        # 简化文本图表
        for i, volume in enumerate(volumes[:15]):  # 只显示前15个点
            normalized = int((volume - min_volume) / (max_volume - min_volume) * 40) if max_volume > min_volume else 20
            chart += f"  时段{i+1:2d}: {'▓' * normalized} {volume:8.0f} MWh\n"
        
        chart += f"\n💡 分析: 成交量在 {min_volume:.0f} 到 {max_volume:.0f} MWh 之间波动，日均 {avg_volume:.0f} MWh"
        
        return chart
    
    @staticmethod
    def generate_market_summary() -> str:
        """生成市场总结报告"""
        # 模拟市场数据
        prices = [random.uniform(-80, 120) for _ in range(24)]  # 24小时价格
        volumes = [random.uniform(1000, 5000) for _ in range(24)]  # 24小时成交量
        
        price_chart = VisualizationTools.generate_price_chart(prices, "24小时电力市场价格波动")
        volume_chart = VisualizationTools.generate_volume_chart(volumes, "24小时电力市场成交量")
        
        summary = f"""
🏭 电力市场日报
{'='*60}
📅 日期: {datetime.now().strftime('%Y-%m-%d')}
⏰ 时间: {datetime.now().strftime('%H:%M:%S')}

{price_chart}

{volume_chart}

📋 市场建议:
  1. 高峰时段 (08:00-12:00, 18:00-22:00): 价格较高，适合卖出
  2. 低谷时段 (00:00-06:00): 价格较低，适合买入
  3. 建议交易量: 单笔不超过总资金的5%
  4. 风险提示: 实时价格波动较大，注意风险控制
"""
        
        return summary
    
    @staticmethod
    def visualize_price_trend(query: str = "") -> str:
        """可视化价格趋势 - 调用工具池中的工具"""
        print("🛠️  调用工具: visualize_price_trend")
        
        try:
            # 导入工具池中的工具
            from 工具池.visualize_price_trend import visualize_price_trend_simple
            return visualize_price_trend_simple(query)
        except ImportError as e:
            print(f"❌ 无法导入工具: {e}")
            # 回退到旧版本
            prices = [random.uniform(-80, 120) for _ in range(24)]
            title = "电力市场价格波动图"
            return VisualizationTools.generate_price_chart(prices, title)
    
    @staticmethod
    def visualize_volume_trend(query: str = "") -> str:
        """可视化成交量趋势"""
        print("🛠️  调用工具: visualize_volume_trend")
        
        # 模拟成交量数据
        volumes = [random.uniform(1000, 5000) for _ in range(24)]
        
        return VisualizationTools.generate_volume_chart(volumes, "电力市场成交量图")
    
    @staticmethod
    def generate_market_report(query: str = "") -> str:
        """生成市场报告"""
        print("🛠️  调用工具: generate_market_report")
        
        return VisualizationTools.generate_market_summary()
