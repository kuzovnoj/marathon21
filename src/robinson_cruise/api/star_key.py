# src/api/star_key.py
import os
import math
import hashlib
import re
import warnings

class StarKey:
    """Динамический загрузчик логики из star_key.rs"""
    
    _original_hash = None
    _constants_loaded = False
    LIMIT = 70
    DIVISOR = 1.234
    MULTIPLIER = 8.0
    
    def __init__(self, fuel_amount=0):
        self.fuel_amount = fuel_amount
        if not StarKey._constants_loaded:
            self._load_constants()
            StarKey._constants_loaded = True
    
    @classmethod
    def _load_constants(cls):
        """Извлечение констант из оригинального Rust-файла"""
        # Ищем файл в нескольких возможных локациях
        possible_paths = [
            os.path.join(os.path.dirname(__file__), '..', '..', '..', 'materials', 'star_key.rs'),
            os.path.join(os.path.dirname(__file__), 'materials', 'star_key.rs'),
            os.path.join('/app', 'materials', 'star_key.rs'),  # для Docker
        ]
        
        rust_file_path = None
        for path in possible_paths:
            if os.path.exists(path):
                rust_file_path = path
                break
        
        if rust_file_path is None:
            warnings.warn("star_key.rs not found. Using default constants.")
            return
        
        try:
            with open(rust_file_path, 'rb') as f:
                content_bytes = f.read()
                current_hash = hashlib.md5(content_bytes).hexdigest()
                
                # Проверяем, не изменился ли файл
                if cls._original_hash is None:
                    cls._original_hash = current_hash
                elif cls._original_hash != current_hash:
                    warnings.warn(
                        "WARNING: star_key.rs has been modified since last check! "
                        "Results may differ from expected."
                    )
                
                content = content_bytes.decode('utf-8')
                
                # Парсим константы из Rust кода
                # let iitml = 70;
                limit_match = re.search(r'let\s+iitml\s*=\s*(\d+)', content)
                if limit_match:
                    cls.LIMIT = int(limit_match.group(1))
                
                # / 1.234
                divisor_match = re.search(r'/\s*([\d.]+)', content)
                if divisor_match:
                    cls.DIVISOR = float(divisor_match.group(1))
                
                # 8.0 * (ffd as f64).sqrt()
                multiplier_match = re.search(r'(\d+\.\d+)\s*\*\s*\(ffd', content)
                if multiplier_match:
                    cls.MULTIPLIER = float(multiplier_match.group(1))
                
        except Exception as e:
            warnings.warn(f"Error reading star_key.rs: {e}. Using default constants.")
    
    @classmethod
    def new(cls):
        """Создать новый пустой StarKey"""
        return cls(0)
    
    def with_fuel(self, amount):
        """Зарядить ключ топливом"""
        return StarKey(amount)
    
    def engage(self):
        """Рассчитать массу, выводимую на орбиту местными жителями"""
        # Логика точно соответствует оригинальному star_key.rs
        first_part = min(self.fuel_amount, self.LIMIT) / self.DIVISOR
        
        second_part = 0.0
        if self.fuel_amount > self.LIMIT:
            excess = self.fuel_amount - self.LIMIT
            second_part = self.MULTIPLIER * math.sqrt(excess)
        
        return first_part + second_part