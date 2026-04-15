# src/test_star_key.py
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from api.star_key import StarKey

# Тестируем загрузку констант
sk = StarKey()
print(f"Loaded constants from star_key.rs:")
print(f"  LIMIT = {StarKey.LIMIT}")
print(f"  DIVISOR = {StarKey.DIVISOR}")
print(f"  MULTIPLIER = {StarKey.MULTIPLIER}")

# Тестируем расчеты
test_values = [0, 35, 70, 100, 200, 4000]
print("\nTesting engage() values:")
for fuel in test_values:
    result = StarKey().with_fuel(fuel).engage()
    print(f"  engage({fuel}) = {result:.3f}")