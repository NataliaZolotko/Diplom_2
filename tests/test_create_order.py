import requests
import pytest
from data import DataCreateOrder, Url, DataCreateUser, DataAuthUser
from order_method import OrderMethods
from user_method import CreateUserMethod
import allure

class TestCreateOrder:
    @allure.title("Проверка создания заказа без авторизации и с/без ингредиентов ")
    @pytest.mark.parametrize("ingredients_option, expected_status, expected_success, expected_message", [
        (["61c0c5a71d1f82001bdaaa6d"], 200, True, None), 
        ([], 400, False, "Ingredient ids must be provided"),  
        ([""], 500, None, None),  
        (["sjfbjhgr7y97642734"], 500, None, None)  
])
    def test_create_order_with_not_ingredeints(self, ingredients_option, expected_status, expected_success, expected_message):
        order_data = DataCreateOrder.Create_Order_Body
        order_data["ingredients"] = ingredients_option
        response = OrderMethods.create_order(order_data)
        assert response.status_code == expected_status, f"Ожидался статус {expected_status}, получен {response.status_code}"
        if expected_status == 200:
            response_json = response.json()
            assert "success" in response_json
            assert "name" in response_json
            assert "order" in response_json
            assert "number" in response_json["order"]
            assert response_json["success"] == expected_success
    
        elif expected_status == 400:
            response_json = response.json()
            assert response_json["success"] == expected_success
            assert response_json["message"] == expected_message
    
        elif expected_status == 500:
            assert response.status_code == 500
            
    @allure.title("Проверка создания заказа с авторизацией и с/без ингредиентов ")
    @pytest.mark.parametrize("ingredients_option, expected_status, expected_success, expected_message", [
        (["61c0c5a71d1f82001bdaaa6d"], 200, True, None),
        ([], 400, False, "Ingredient ids must be provided"),
        ([""], 500, None, "Internal Server Error"),
        (["sjfbjhgr7y97642734"], 500, None, "Internal Server Error")
])
    def test_auth_user_create_order_with_not_engredeints(self, ingredients_option, expected_status, expected_success, expected_message):
        user_data = DataCreateUser.Create_User_Body
        response = CreateUserMethod.create_user(user_data)
        auth_data = DataAuthUser.Auth_User_Body
        response_auth = CreateUserMethod.auth_user(auth_data)
        assert response_auth.status_code == 200
        token = response_auth.json().get("accessToken")
        
        order_data = DataCreateOrder.Create_Order_Body
        order_data["ingredients"] = ingredients_option
        response = OrderMethods.create_order_with_auth(order_data, token)
        assert response.status_code == expected_status, f"Ожидался статус {expected_status}, получен {response.status_code}"
        if expected_status == 200:
            response_json = response.json()
            assert response_json["success"] == expected_success
            assert "name" in response_json
            assert "order" in response_json
            assert "number" in response_json["order"]
        
        elif expected_status == 400:
            response_json = response.json()
            assert response_json["success"] == expected_success
            assert response_json["message"] == expected_message
    
        elif expected_status == 500:
            assert response.status_code == 500
            