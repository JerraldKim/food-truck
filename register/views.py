import json, jwt, uuid, re
from django.shortcuts import render
from django.http import HttpResponse, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from jwt import InvalidTokenError
from .models import Users, Trucks, Menus
# Create your views here.

@csrf_exempt
def register_truck(request):
    if request.method != 'POST':
        return JsonResponse({"error": "Only POST allowed"}, status=405)
    try:
        data = json.loads(request.body)
        truck_name = str(data.get('truck_name'))
        description = str(data.get('description'))
        
        auth_header = request.headers.get('Authorization')

        if not auth_header:
            return JsonResponse({'error': 'Authorization header missing'}, status=401)

        payload = verify_jwt_token(auth_header)
        if payload is None:
            return JsonResponse({'error': 'Invalid token'}, status=401)
        sub = payload['sub']
        role = payload['role']
        
        if role != 'VENDOR':
            raise Exception("너 사장 아니지!")
        new_truck = Trucks(truck_name=truck_name, description=description, vendor_id=sub)
        new_truck.save()

        return JsonResponse({
            'truck_name': truck_name, 
            'description': description, 
            'vendor_id': sub
        })
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=400)

SECRET_KEY = 'tmvmfldxmfjrwhwuqjfurmseprlfdlrkwhaqnwhrgotjdlfjrhdlTdma'
ALGORITHM = 'HS256'  # 보통 HS256 사용

@csrf_exempt
def menu_add(request):
    if request.method != 'POST':
        return JsonResponse({"error": "Only POST allowed"}, status=405)
    try:
        data = json.loads(request.body)
        menu_name = str(data.get('menu_name'))
        menu_price = int(data.get('menu_price'))
        truck_id = int(data.get('truck_id'))
        
        auth_header = request.headers.get('Authorization')

        if not auth_header:
            return JsonResponse({'error': 'Authorization header missing'}, status=401)

        payload = verify_jwt_token(auth_header)
        if payload is None:
            return JsonResponse({'error': 'Invalid token'}, status=401)
        sub = payload['sub']
        role = payload['role']
        if role != 'VENDOR':
            raise Exception("너 사장 아니지!")
        truck = Trucks.objects.filter(id=truck_id).first()
        truck_id = truck.id
        vendor_id = truck.vendor_id
        if vendor_id != sub:
            raise Exception("너가 이 트럭 주인 ㄴㄴ")
        new_menu = Menus(truck_id=truck_id, menu_name=menu_name, price=int(menu_price))
        new_menu.save()

        formatted_price = f"{int(menu_price):,}원"

        return JsonResponse({
            "menu_name": new_menu.menu_name, 
            "menu_price": formatted_price, 
            "truck_id": truck_id
        })
    
    except Exception as e:
        print(f"Exception occurred: {e}")
        return JsonResponse({"error": str(e)}, status=400)

def verify_jwt_token(token: str):
    try:
        # 'Bearer <token>' 형식이면 앞부분 제거
        if token.startswith('Bearer '):
            token = token[7:]
        decoded = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return decoded  # payload dictionary 반환
    except InvalidTokenError as e:
        print(f"Invalid JWT: {e}")
        return None

def my_view(request):
    auth_header = request.headers.get('Authorization')

    if not auth_header:
        return JsonResponse({'error': 'Authorization header missing'}, status=401)

    payload = verify_jwt_token(auth_header)
    if payload is None:
        return JsonResponse({'error': 'Invalid token'}, status=401)

    # 인증된 사용자 정보 payload 사용 가능
    return JsonResponse({'message': 'Token is valid', 'user': payload})

def user_info(request):
    auth_header = request.headers.get('Authorization')

    if not auth_header:
        return JsonResponse({'error': 'Authorization header missing'}, status=401)

    payload = verify_jwt_token(auth_header)
    if payload is None:
        return JsonResponse({'error': 'Invalid token'}, status=401)
    sub = payload['sub']
    
    user_info = Users.objects.filter(sub=sub).first()
    username = user_info.username
    password = user_info.password
    role = user_info.role
    email = user_info.email

    # 인증된 사용자 정보 payload 사용 가능
    return JsonResponse({'message': 'Token is valid', 'user': {'username': user_info.username, 'email': user_info.email, 'password': user_info.password}})

