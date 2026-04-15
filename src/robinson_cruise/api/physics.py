# src/api/physics.py
class ShuttlePhysics:
    """Физическая модель полета шаттла (версия 2)"""
    
    def __init__(self, mass_shuttle, mass_fuel_unit, power_per_unit, oxygen_time):
        """
        mass_shuttle: масса пустого шаттла (кг)
        mass_fuel_unit: масса единицы топлива (кг)
        power_per_unit: ускорение на единицу массы от единицы топлива (м/с)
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
        
        # Фаза 1: РАЗГОН
        # Половина топлива на разгон (округление вниз)
        acceleration_fuel = fuel_on_board // 2
        
        # Ограничение по кислороду: не более половины времени
        max_accel_fuel = self.oxygen_time // 2
        acceleration_fuel = min(acceleration_fuel, max_accel_fuel)
        
        if acceleration_fuel == 0:
            return 0.0
        
        # Начальная масса для разгона
        initial_mass = self.mass_shuttle + fuel_on_board * self.mass_fuel_unit
        
        # Время разгона
        time_accel = acceleration_fuel / initial_mass
        
        # Достигнутая скорость
        velocity = time_accel * self.power_per_unit
        
        # Расстояние при разгоне
        distance_accel = 0.5 * self.power_per_unit * time_accel**2
        
        # Фаза 2: ТОРМОЖЕНИЕ
        # Оставшееся топливо
        remaining_fuel = fuel_on_board - acceleration_fuel
        
        # Масса перед торможением
        mass_before_brake = self.mass_shuttle + remaining_fuel * self.mass_fuel_unit
        
        # Время торможения (если бы использовали всё топливо)
        time_brake_full = remaining_fuel / mass_before_brake
        max_brake_velocity = time_brake_full * self.power_per_unit
        
        distance_brake = 0.0
        time_brake = 0.0
        
        if max_brake_velocity >= velocity:
            # Топлива достаточно для полной остановки
            actual_brake_time = velocity / self.power_per_unit
            distance_brake = velocity * actual_brake_time - 0.5 * self.power_per_unit * actual_brake_time**2
            time_brake = actual_brake_time
            velocity_after_brake = 0.0
        else:
            # Топлива не хватает для полной остановки
            distance_brake = velocity * time_brake_full - 0.5 * self.power_per_unit * time_brake_full**2
            time_brake = time_brake_full
            velocity_after_brake = velocity - max_brake_velocity
        
        # Фаза 3: ИНЕРЦИЯ
        total_maneuver_time = time_accel + time_brake
        coast_time = self.oxygen_time - total_maneuver_time
        
        if coast_time < 0:
            coast_time = 0
        
        # Расстояние инерции (летим со скоростью после разгона)
        distance_coast = velocity * coast_time
        
        # Если не полностью затормозили, добавляем движение после торможения
        if velocity_after_brake > 0:
            distance_coast += velocity_after_brake * coast_time
        
        total_distance = distance_accel + distance_brake + distance_coast
        
        return total_distance