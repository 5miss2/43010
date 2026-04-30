#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
配方管理服务
"""

from datetime import datetime
from typing import List, Optional
from sqlalchemy.orm import Session
from ..models import Recipe, RecipeIngredient, Ingredient
from ..database import SessionLocal


class RecipeService:
    """配方管理服务类"""
    
    def __init__(self):
        self.db: Session = SessionLocal()
    
    def create_recipe(self, name: str, description: str = None, 
                      preparation_time: int = 0, baking_time: int = 0,
                      servings: int = 1, difficulty: str = '中等',
                      instructions: str = None) -> Recipe:
        """创建新配方"""
        try:
            # 检查配方是否已存在
            existing = self.db.query(Recipe).filter(Recipe.name == name).first()
            if existing:
                raise ValueError(f"配方 '{name}' 已存在")
            
            recipe = Recipe(
                name=name,
                description=description,
                preparation_time=preparation_time,
                baking_time=baking_time,
                servings=servings,
                difficulty=difficulty,
                instructions=instructions
            )
            
            self.db.add(recipe)
            self.db.commit()
            self.db.refresh(recipe)
            return recipe
        except Exception as e:
            self.db.rollback()
            raise e
    
    def add_ingredient_to_recipe(self, recipe_id: int, ingredient_id: int, 
                                  quantity: float) -> RecipeIngredient:
        """向配方中添加原料"""
        try:
            # 检查配方和原料是否存在
            recipe = self.db.query(Recipe).filter(Recipe.id == recipe_id).first()
            if not recipe:
                raise ValueError(f"配方ID {recipe_id} 不存在")
            
            ingredient = self.db.query(Ingredient).filter(Ingredient.id == ingredient_id).first()
            if not ingredient:
                raise ValueError(f"原料ID {ingredient_id} 不存在")
            
            # 检查是否已添加
            existing = self.db.query(RecipeIngredient).filter(
                RecipeIngredient.recipe_id == recipe_id,
                RecipeIngredient.ingredient_id == ingredient_id
            ).first()
            
            if existing:
                # 更新数量
                existing.quantity = quantity
                self.db.commit()
                self.db.refresh(existing)
                return existing
            
            recipe_ingredient = RecipeIngredient(
                recipe_id=recipe_id,
                ingredient_id=ingredient_id,
                quantity=quantity
            )
            
            self.db.add(recipe_ingredient)
            self.db.commit()
            self.db.refresh(recipe_ingredient)
            return recipe_ingredient
        except Exception as e:
            self.db.rollback()
            raise e
    
    def get_recipe_by_id(self, recipe_id: int) -> Optional[Recipe]:
        """根据ID获取配方"""
        return self.db.query(Recipe).filter(Recipe.id == recipe_id).first()
    
    def get_recipe_by_name(self, name: str) -> Optional[Recipe]:
        """根据名称获取配方"""
        return self.db.query(Recipe).filter(Recipe.name == name).first()
    
    def get_all_recipes(self) -> List[Recipe]:
        """获取所有配方"""
        return self.db.query(Recipe).order_by(Recipe.created_at.desc()).all()
    
    def update_recipe(self, recipe_id: int, **kwargs) -> Optional[Recipe]:
        """更新配方信息"""
        try:
            recipe = self.db.query(Recipe).filter(Recipe.id == recipe_id).first()
            if not recipe:
                return None
            
            # 更新允许的字段
            allowed_fields = ['name', 'description', 'preparation_time', 
                             'baking_time', 'servings', 'difficulty', 'instructions']
            
            for key, value in kwargs.items():
                if key in allowed_fields:
                    setattr(recipe, key, value)
            
            self.db.commit()
            self.db.refresh(recipe)
            return recipe
        except Exception as e:
            self.db.rollback()
            raise e
    
    def delete_recipe(self, recipe_id: int) -> bool:
        """删除配方"""
        try:
            recipe = self.db.query(Recipe).filter(Recipe.id == recipe_id).first()
            if not recipe:
                return False
            
            self.db.delete(recipe)
            self.db.commit()
            return True
        except Exception as e:
            self.db.rollback()
            raise e
    
    def remove_ingredient_from_recipe(self, recipe_id: int, ingredient_id: int) -> bool:
        """从配方中移除原料"""
        try:
            recipe_ingredient = self.db.query(RecipeIngredient).filter(
                RecipeIngredient.recipe_id == recipe_id,
                RecipeIngredient.ingredient_id == ingredient_id
            ).first()
            
            if not recipe_ingredient:
                return False
            
            self.db.delete(recipe_ingredient)
            self.db.commit()
            return True
        except Exception as e:
            self.db.rollback()
            raise e
    
    def calculate_recipe_cost(self, recipe_id: int, quantity: int = 1) -> float:
        """计算配方成本"""
        recipe = self.db.query(Recipe).filter(Recipe.id == recipe_id).first()
        if not recipe:
            raise ValueError(f"配方ID {recipe_id} 不存在")
        
        total_cost = 0.0
        
        for ri in recipe.recipe_ingredients:
            ingredient = ri.ingredient
            # 计算该原料的成本：用量 * 单价
            # 注意：需要考虑单位转换，这里假设单位一致
            cost = ri.quantity * ingredient.unit_price
            total_cost += cost
        
        return total_cost * quantity
    
    def close(self):
        """关闭数据库会话"""
        self.db.close()
