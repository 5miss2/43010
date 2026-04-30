#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
数据库连接和初始化模块
"""

import os
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from .config import DATABASE_CONFIG, DEFAULT_DATABASE, BASE_DIR

# 确保数据目录存在
data_dir = os.path.join(BASE_DIR, 'data')
if not os.path.exists(data_dir):
    os.makedirs(data_dir)

# 确保日志目录存在
logs_dir = os.path.join(BASE_DIR, 'logs')
if not os.path.exists(logs_dir):
    os.makedirs(logs_dir)

# 数据库配置
db_config = DATABASE_CONFIG[DEFAULT_DATABASE]

# 创建数据库引擎
engine = create_engine(
    db_config['url'],
    connect_args=db_config.get('connect_args', {})
)

# 创建会话工厂
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 创建基础模型类
Base = declarative_base()


def get_db():
    """获取数据库会话"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """初始化数据库，创建所有表"""
    Base.metadata.create_all(bind=engine)
    print("数据库初始化完成！")
