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
            'id': new_truck.id,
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

def get_all_trucks(request):
    if request.method != 'GET':
        return JsonResponse({"error": "only GET allowed"}, status=405)
    try: 
        trucks = Trucks.objects.all().values(
            'id', 'truck_name', 'description', 'vendor_id'
        )
        trucks_list = list(trucks)
        return JsonResponse({"trucks": trucks_list}, status=200, safe=False)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=400)

def get_truck_by_id(request):
    if request.method != 'GET':
        return JsonResponse({"error": "Only GET allowed"}, status=405)
    try:
        truck_id = request.GET.get('id')

        if not truck_id:
            return JsonResponse({"error": "Truck ID is required"}, status=400)

        truck = Trucks.objects.filter(id=truck_id).values(
            'id', 'truck_name', 'description', 'vendor_id'
        ).first()

        if not truck:
            return JsonResponse({"error": "Truck not found"}, status=404)

        return JsonResponse(truck, status=200)

    except Exception as e:
        return JsonResponse({"error": str(e)}, status=400)
    
def update_truck(request, truck_id=None):
    if request.method not in ('PATCH', 'PUT'):
        return JsonResponse({"error": "Only PATCH or PUT allowed"}, status=405)
    try:
        # --- Auth ---
        auth_header = request.headers.get('Authorization')
        if not auth_header:
            return JsonResponse({'error': 'Authorization header missing'}, status=401)

        payload = verify_jwt_token(auth_header)
        if payload is None:
            return JsonResponse({'error': 'Invalid token'}, status=401)

        sub = str(payload['sub'])
        role = payload['role']
        if role != 'VENDOR':
            return JsonResponse({"error": "너 사장 아니지!"}, status=403)

        # --- Body (parse early so we can also read id from body if needed) ---
        try:
            body = json.loads(request.body or '{}')
        except json.JSONDecodeError:
            return JsonResponse({"error": "Invalid JSON body"}, status=400)

        # --- Determine which truck to modify ---
        # Priority: path param > query param > body.id
        truck_id = truck_id or request.GET.get('id') or body.get('id')
        if not truck_id:
            return JsonResponse({"error": "Truck ID is required (path, ?id=, or JSON body)"},
                                status=400)

        # --- Fetch truck & ownership check ---
        truck = Trucks.objects.filter(id=truck_id).first()
        if not truck:
            return JsonResponse({"error": "Truck not found"}, status=404)
        if str(truck.vendor_id) != sub:
            return JsonResponse({"error": "You do not own this truck"}, status=403)

        # --- Allowed updates ---
        allowed_fields = ("truck_name", "description")
        updates = {k: v for k, v in body.items() if k in allowed_fields}

        if not updates:
            return JsonResponse({"error": "No updatable fields provided"}, status=400)

        # Apply updates
        if "truck_name" in updates and updates["truck_name"] is not None:
            truck.truck_name = str(updates["truck_name"]).strip()
        if "description" in updates and updates["description"] is not None:
            truck.description = str(updates["description"]).strip()

        truck.save(update_fields=[f for f in allowed_fields if f in updates])

        return JsonResponse({
            "id": truck.id,
            "truck_name": truck.truck_name,
            "description": truck.description,
            "vendor_id": truck.vendor_id
        }, status=200)

    except Exception as e:
        return JsonResponse({"error": str(e)}, status=400)



# 트럭을 리스트로 보여주기 (Vendor에 대한)
# 메뉴를 리스트로 보여주기 (각 트럭별 메뉴)