# news_tracker/tools/finance_api.py
import os
import requests
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import tushare as ts  # 如果需要真实数据

class FinanceDataAPI:
    """金融数据API工具类"""
    
    def __init__(self):
        self.tushare_token = os.getenv("TUSHARE_TOKEN", "")
        if self.tushare_token:
            ts.set_token(self.tushare_token)
            self.pro = ts.pro_api()
    
    async def get_stock_data(self, symbol: str, days: int = 30) -> Optional[pd.DataFrame]:
        """获取股票数据"""
        try:
            end_date = datetime.now().strftime("%Y%m%d")
            start_date = (datetime.now() - timedelta(days=days)).strftime("%Y%m%d")
            
            # 使用tushare获取真实数据
            if self.tushare_token:
                df = self.pro.daily(ts_code=symbol, start_date=start_date, end_date=end_date)
                return df
            else:
                # 模拟数据
                return self._generate_mock_data(symbol, days)
        except Exception as e:
            print(f"获取股票数据失败: {e}")
            return None
    
    def _generate_mock_data(self, symbol: str, days: int) -> pd.DataFrame:
        """生成模拟股票数据"""
        dates = pd.date_range(end=datetime.now(), periods=days, freq='D')
        data = {
            'date': dates,
            'open': np.random.uniform(100, 200, days),
            'high': np.random.uniform(110, 210, days),
            'low': np.random.uniform(90, 190, days),
            'close': np.random.uniform(105, 205, days),
            'volume': np.random.randint(1000000, 10000000, days)
        }
        return pd.DataFrame(data)
    
    async def get_economic_indicators(self) -> Dict:
        """获取经济指标"""
        # 这里可以接入真实的经济数据API
        return {
            "cpi": 2.5,  # 消费者价格指数
            "gdp_growth": 5.2,  # GDP增长率
            "unemployment": 5.0,  # 失业率
            "interest_rate": 3.5,  # 利率
            "update_time": datetime.now().strftime("%Y-%m-%d")
        }