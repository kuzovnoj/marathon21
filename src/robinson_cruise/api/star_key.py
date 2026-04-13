# src/api/star_key.py
import math

class StarKey:
    """Порт Rust-модуля star_key.rs"""
    
    def __init__(self, fuel_amount=0):
        self.fuel_amount = fuel_amount
    
    @classmethod
    def new(cls):
        return cls(0)
    
    def with_fuel(self, amount):
        return StarKey(amount)
    
    def engage(self):
        """Рассчитать массу, выводимую на орбиту местными жителями"""
        limit = 70
        first_part = min(self.fuel_amount, limit) / 1.234
        
        second_part = 0.0
        if self.fuel_amount > limit:
            excess = self.fuel_amount - limit
            second_part = 8.0 * math.sqrt(excess)
        
        return first_part + second_part