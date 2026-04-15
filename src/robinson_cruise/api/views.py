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
        physics = ShuttlePhysics(mass_shuttle, mass_fuel_unit, power_per_unit, oxygen_time)
        
        # Перебираем сколько топлива отдать местным
        for fuel_for_locals in range(total_fuel + 1):
            # Сколько массы выведут местные жители
            star_key = StarKey().with_fuel(fuel_for_locals)
            mass_from_locals = star_key.engage()
            
            # Оставшееся топливо после передачи местным
            remaining_fuel = total_fuel - fuel_for_locals
            
            # Максимально возможное топливо на борту из уравнения:
            # (remaining_fuel - fuel_on_board) >= (mass_shuttle - mass_from_locals + fuel_on_board * mass_fuel_unit) * fuel_consumption
            
            numerator = remaining_fuel - (mass_shuttle - mass_from_locals) * fuel_consumption
            denominator = 1 + mass_fuel_unit * fuel_consumption
            
            if denominator > 0:
                max_fuel_on_board = int(numerator / denominator)
                
                if max_fuel_on_board > 0:
                    distance = physics.calculate_max_distance(max_fuel_on_board)
                    
                    if distance > max_distance:
                        max_distance = distance
        
        return JsonResponse({'max_distance': round(max_distance, 1)}, status=200)
        
    except (ValueError, TypeError, json.JSONDecodeError):
        return JsonResponse({'status': 'incorrect_input'}, status=400)