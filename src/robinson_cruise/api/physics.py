# src/api/physics.py
import math

class ShuttlePhysics:
    """Физическая модель полета шаттла"""
    
    def __init__(self, mass_shuttle, mass_fuel_unit, power_per_unit, oxygen_time):
        """
        mass_shuttle: масса пустого шаттла (кг)
        mass_fuel_unit: масса единицы топлива (кг)
        power_per_unit: ускорение на единицу массы от единицы топлива (кг*м/с²)
        oxygen_time: максимальное время полета (сек)
        """
        self.mass_shuttle = mass_shuttle
        self.mass_fuel_unit = mass_fuel_unit
        self.power_per_unit = power_per_unit
        self.oxygen_time = oxygen_time
    
    def calculate_max_distance(self, fuel_on_board):
        """
        Рассчитать максимальную дистанцию с заданным количеством топлива на борту
        fuel_on_board: количество единиц топлива (целое число)
        """
        if fuel_on_board <= 0:
            return 0.0
        
        # Фаза разгона
        acceleration_fuel = fuel_on_board // 2  # половина на разгон (округление вниз)
        
        # Ограничение по кислороду: на разгон не более oxygen_time // 2
        max_accel_time = self.oxygen_time // 2
        acceleration_fuel = min(acceleration_fuel, max_accel_time)
        
        if acceleration_fuel == 0:
            return 0.0
        
        # Симуляция разгона
        velocity = 0.0
        distance_accel = 0.0
        current_mass = self.mass_shuttle + fuel_on_board * self.mass_fuel_unit
        
        for i in range(acceleration_fuel):
            # Ускорение от сжигания 1 единицы топлива
            acceleration = (self.power_per_unit * 1.0) / current_mass
            velocity += acceleration
            distance_accel += velocity
            # Уменьшаем массу после сжигания топлива
            current_mass -= self.mass_fuel_unit
        
        # Оставшееся топливо после разгона
        remaining_fuel = fuel_on_board - acceleration_fuel
        
        # Торможение: нужно погасить набранную скорость
        if remaining_fuel <= 0:
            # Топлива не хватило на торможение - полет невозможен
            return 0.0
        
        # Симуляция торможения
        distance_brake = 0.0
        brake_fuel_used = 0
        
        for i in range(remaining_fuel):
            if velocity <= 0:
                break
            
            # Ускорение торможения
            deceleration = (self.power_per_unit * 1.0) / current_mass
            
            # Проверяем, не превысит ли торможение скорость
            if deceleration >= velocity:
                # Последняя секунда с частичным торможением
                time_fraction = velocity / deceleration
                distance_brake += velocity * time_fraction - 0.5 * deceleration * time_fraction**2
                velocity = 0.0
                brake_fuel_used += 1
                break
            else:
                velocity -= deceleration
                distance_brake += velocity
                brake_fuel_used += 1
                current_mass -= self.mass_fuel_unit
        
        # Фаза инерции: оставшееся время летим с постоянной скоростью
        total_time_used = acceleration_fuel + brake_fuel_used
        coast_time = self.oxygen_time - total_time_used
        
        if coast_time < 0:
            coast_time = 0
        
        distance_coast = velocity * coast_time
        
        total_distance = distance_accel + distance_brake + distance_coast
        return total_distance