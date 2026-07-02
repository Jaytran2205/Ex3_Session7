from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field
from typing import List, Dict, Any

app = FastAPI()

products_db = [
    {"id": 101, "name": "Bàn phím cơ", "stock": 5, "price": 1200000.0},
    {"id": 102, "name": "Chuột Gaming", "stock": 2, "price": 600000.0}
]

orders_db = []
order_id_counter = 1  

class OrderCreateRequest(BaseModel):
    product_id: int = Field(..., description="ID của sản phẩm cần mua", example=101)
    quantity: int = Field(..., description="Số lượng đặt mua", example=2)


class OrderResponse(BaseModel):
    id: int
    product_id: int
    quantity: int
    total_price: float
    message: str

@app.post(
    "/orders", 
    status_code=status.HTTP_201_CREATED, 
    response_model=OrderResponse,
    summary="Khởi tạo đơn hàng mới"
)
def create_order(order_data: OrderCreateRequest):
    global order_id_counter
    
    if order_data.quantity <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Số lượng mua phải lớn hơn 0"
        )
    
    target_product = None
    for p in products_db:
        if p["id"] == order_data.product_id:
            target_product = p
            break
            
    if not target_product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Sản phẩm với ID {order_data.product_id} không tồn tại"
        )
    
    if order_data.quantity > target_product["stock"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Sản phẩm không đủ số lượng trong kho"
        )
        
    target_product["stock"] -= order_data.quantity
    
    total_price = order_data.quantity * target_product["price"]
    new_order = {
        "id": order_id_counter,
        "product_id": order_data.product_id,
        "quantity": order_data.quantity,
        "total_price": total_price
    }
    
    orders_db.append(new_order)
    order_id_counter += 1  
    
    return {
        "id": new_order["id"],
        "product_id": new_order["product_id"],
        "quantity": new_order["quantity"],
        "total_price": new_order["total_price"],
        "message": "Đơn hàng đã được tạo thành công!"
    }

@app.get("/products")
def get_products():
    return products_db

@app.get("/orders")
def get_orders():
    return orders_db