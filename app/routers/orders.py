from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
import json
from app import models, schemas, database
from app.routers.auth import get_current_user


router = APIRouter(
    prefix="/orders",
    tags=["Orders"]
)


@router.post("/", response_model=schemas.OrderResponse)
def create_order(order: schemas.OrderCreate,
                 db: Session = Depends(database.get_db),
                 current_user=Depends(get_current_user)):

    # Create empty order
    new_order = models.Order(user_id=current_user.id, total_price=0)
    db.add(new_order)
    db.commit()
    db.refresh(new_order)

    total_price = 0
    order_items = []

    for item in order.items:
        dish = db.query(models.Dish).filter(models.Dish.id == item.dish_id).first()
        if not dish:
            raise HTTPException(status_code=404, detail="Dish not found")

        item_price = dish.price
        valid_addons = []

        for addon_id in item.addon_ids:
            addon = db.query(models.Addon).filter(models.Addon.id == addon_id).first()
            if addon:
                item_price += addon.price
                valid_addons.append(addon_id)

        db_item = models.OrderItem(
            order_id=new_order.id,
            dish_id=item.dish_id,
            addons=json.dumps(valid_addons),
            price=item_price
        )

        db.add(db_item)
        order_items.append(db_item)
        total_price += item_price

    new_order.total_price = total_price
    db.commit()
    db.refresh(new_order)

    return schemas.OrderResponse(
        id=new_order.id,
        total_price=new_order.total_price,
        items=[
            schemas.OrderItemResponse(
                id=i.id,
                dish_id=i.dish_id,
                addons=json.loads(i.addons),
                price=i.price
            ) for i in order_items
        ]
    )
