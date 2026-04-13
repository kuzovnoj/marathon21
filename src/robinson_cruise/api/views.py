# src/api/views.py
import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from .star_key import StarKey
from .physics import ShuttlePhysics

@csrf_exempt
@require_http_methods(["POST"])
def robinson_cruise(request):
    try:
        data = json.loads(request.body)
        
        # Валидация входных данных
        required_fields = [
            'mass_shuttle', 'mass_fuel_unit', 'power_per_unit',
            'oxygen_time', 'total_fuel', 'fuel_consumption'
        ]
        
        for field in required_fields:
            if field not in data:
                return JsonResponse({'status': 'incorrect_input'}, status=400)
        
        mass_shuttle = float(data['mass_shuttle'])
        mass_fuel_unit = float(data['mass_fuel_unit'])
        power_per_unit = float(data['power_per_unit'])
        oxygen_time = int(data['oxygen_time'])
        total_fuel = int(data['total_fuel'])
        fuel_consumption = float(data['fuel_consumption'])
        
        # Проверка на положительные значения
        if (mass_shuttle <= 0 or mass_fuel_unit <= 0 or power_per_unit <= 0 or
            oxygen_time <= 0 or total_fuel < 0 or fuel_consumption <= 0):
            return JsonResponse({'status': 'incorrect_input'}, status=400)
        
        # Поиск оптимального распределения топлива
        max_distance = 0.0
        
        # Перебираем возможные количества топлива для обмена с местными
        for fuel_for_locals in range(total_fuel + 1):
            # Сколько массы выведут местные жители
            star_key = StarKey().with_fuel(fuel_for_locals)
            mass_from_locals = star_key.engage()
            
            # Оставшееся топливо для самостоятельного вывода
            remaining_fuel = total_fuel - fuel_for_locals
            
            # Масса, которую нужно вывести самостоятельно
            mass_to_launch = mass_shuttle - mass_from_locals
            
            if mass_to_launch < 0:
                mass_to_launch = 0
            
            # Топливо, необходимое для вывода оставшейся массы
            fuel_for_launch = mass_to_launch * fuel_consumption
            
            # Топливо, которое останется на борту для полета
            fuel_on_board = remaining_fuel - fuel_for_launch
            
            if fuel_on_board < 0:
                continue  # Недостаточно топлива для вывода на орбиту
            
            # Округляем до целого (топливо - целые единицы)
            fuel_on_board = int(fuel_on_board)
            
            # Рассчитываем максимальную дистанцию с этим количеством топлива
            physics = ShuttlePhysics(
                mass_shuttle, mass_fuel_unit, power_per_unit, oxygen_time
            )
            distance = physics.calculate_max_distance(fuel_on_board)
            
            if distance > max_distance:
                max_distance = distance
        
        # Форматируем результат с одним знаком после запятой
        return JsonResponse({'max_distance': round(max_distance, 1)}, status=200)
        
    except (ValueError, TypeError, json.JSONDecodeError):
        return JsonResponse({'status': 'incorrect_input'}, status=400)