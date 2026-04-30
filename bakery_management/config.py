#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
系统配置文件
"""

import os
from datetime import datetime

# 项目基础路径
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# 数据库配置
DATABASE_CONFIG = {
    'sqlite': {
        'url': f'sqlite:///{os.path.join(BASE_DIR, "data", "bakery.db")}',
        'connect_args': {'check_same_thread': False}
    }
}

# 默认数据库
DEFAULT_DATABASE = 'sqlite'

# 日志配置
LOG_CONFIG = {
    'level': 'INFO',
    'format': '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    'file': os.path.join(BASE_DIR, 'logs', 'bakery.log')
}

# 系统配置
SYSTEM_CONFIG = {
    'company_name': '烘焙店生产管理系统',
    'version': '1.0.0',
    'date_format': '%Y-%m-%d',
    'datetime_format': '%Y-%m-%d %H:%M:%S'
}
