#!/usr/bin/env python3
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.database import SessionLocal
from models.lead import Lead, LeadCRUD
from models.lead_behavior import LeadBehavior, LeadBehaviorCRUD
from models.admin_config import AdminConfig, AdminConfigCRUD

LEADS = [
    {
        "name": "Александр",
        "surname": "Волков",
        "patronymic": "Игоревич",
        "business_niche": "Автодилерство премиум-сегмента",
        "company_size": "50-200",
        "role": "manager",
        "business_info": "Сеть салонов Mercedes-Benz, BMW. Требуется регулярное обслуживание автопарка.",
        "budget": "500000-1000000",
        "task_type": "Замена лобового стекла",
        "product_interest": "Стекло OEM для премиум-авто",
        "need_volume": "10-15 машин в месяц",
        "deadline": "В течение 2 недель",
        "task_volume": "Массовая замена стёкол после града в регионе",
        "business_size": "50-200",
        "preferred_contact_method": "telegram",
        "convenient_time": "10:00-18:00",
        "comments": "Приоритет — качество и скорость",
    },
    {
        "name": "Елена",
        "surname": "Соколова",
        "patronymic": "Михайловна",
        "business_niche": "Каршеринг премиум",
        "company_size": "10-50",
        "role": "manager",
        "business_info": "Каршеринг Porsche, Audi. Автопарк 30 машин.",
        "budget": "100000-500000",
        "task_type": "Детейлинг",
        "product_interest": "Химчистка и полировка",
        "need_volume": "Еженедельное обслуживание",
        "deadline": "1 месяц",
        "task_volume": "Подготовка машин к сезону",
        "business_size": "10-50",
        "preferred_contact_method": "whatsapp",
        "convenient_time": "9:00-17:00",
        "comments": "Нужен абонемент на регулярное обслуживание",
    },
    {
        "name": "Дмитрий",
        "surname": "Козлов",
        "patronymic": None,
        "business_niche": "Частный автопарк",
        "company_size": "1-10",
        "role": "employee",
        "business_info": "Личный водитель, 3 автомобиля: S-Class, Cayenne, Range Rover.",
        "budget": "50000-100000",
        "task_type": "Замена лобового",
        "product_interest": "Стекло с подогревом",
        "need_volume": "1 машина",
        "deadline": "Срочно, 3-5 дней",
        "task_volume": "Трещина на лобовом S-Class",
        "business_size": "1-10",
        "preferred_contact_method": "phone",
        "convenient_time": "Любое время",
        "comments": "Работаем только с оригинальными запчастями",
    },
    {
        "name": "Ольга",
        "surname": "Морозова",
        "patronymic": "Андреевна",
        "business_niche": "Страховая компания",
        "company_size": "200+",
        "role": "manager",
        "business_info": "Корпоративные клиенты, КАСКО. Много обращений по премиум-авто.",
        "budget": "1000000-5000000",
        "task_type": "Кузовной ремонт",
        "product_interest": "Партнёрская сеть для стекол и кузова",
        "need_volume": "50+ заявок в месяц",
        "deadline": "Постоянное сотрудничество",
        "task_volume": "Нужен надёжный подрядчик для премиум-сегмента",
        "business_size": "200+",
        "preferred_contact_method": "email",
        "convenient_time": "11:00-16:00",
        "comments": "Интересует франшиза или партнёрство",
    },
    {
        "name": "Игорь",
        "surname": "Новиков",
        "patronymic": "Петрович",
        "business_niche": "Такси премиум-класса",
        "company_size": "10-50",
        "role": "manager",
        "business_info": "VIP-такси на Mercedes E-Class. 25 машин.",
        "budget": "100000-500000",
        "task_type": "Замена лобового",
        "product_interest": "Быстрая замена, выезд на место",
        "need_volume": "2-3 машины в месяц",
        "deadline": "В течение месяца",
        "task_volume": "Сколы и трещины от камней",
        "business_size": "10-50",
        "preferred_contact_method": "telegram",
        "convenient_time": "8:00-20:00",
        "comments": "Важна мобильность — выезд к клиенту",
    },
]

BEHAVIORS = [
    {"time_on_page_seconds": 145, "buttons_clicked": '[{"el":"BUTTON","id":"","time":120}]', "cursor_hover_locations": '[{"x":45,"y":120},{"x":60,"y":135}]', "return_frequency": 1},
    {"time_on_page_seconds": 320, "buttons_clicked": '[{"el":"SELECT","id":"business_niche","time":45},{"el":"BUTTON","id":"","time":280}]', "cursor_hover_locations": '[{"x":12,"y":98},{"x":34,"y":156}]', "return_frequency": 2},
    {"time_on_page_seconds": 89, "buttons_clicked": '[{"el":"INPUT","id":"name","time":15}]', "cursor_hover_locations": '[{"x":78,"y":145}]', "return_frequency": 0},
    {"time_on_page_seconds": 520, "buttons_clicked": '[{"el":"SELECT","id":"task_type","time":90},{"el":"SELECT","id":"budget","time":200},{"el":"BUTTON","id":"","time":500}]', "cursor_hover_locations": '[{"x":23,"y":87},{"x":56,"y":134},{"x":89,"y":178}]', "return_frequency": 3},
    {"time_on_page_seconds": 210, "buttons_clicked": '[{"el":"INPUT","id":"convenient_time","time":180}]', "cursor_hover_locations": '[{"x":45,"y":112},{"x":67,"y":145}]', "return_frequency": 1},
]

ADMIN_CONFIGS = [
    ("services", '["Замена лобового стекла","Детейлинг","Кузовной ремонт","Химчистка","Полировка","Шиномонтаж премиум"]', "Услуги для премиум-авто"),
    ("budget_ranges", '[{"min":0,"max":50000,"label":"до 50 тыс."},{"min":50000,"max":100000,"label":"50-100 тыс."},{"min":100000,"max":500000,"label":"100-500 тыс."},{"min":500000,"max":1000000,"label":"500 тыс.-1 млн"},{"min":1000000,"max":999999999,"label":"1+ млн"}]', "Диапазоны бюджета"),
    ("company_sizes", '["1-10","10-50","50-200","200+"]', "Размеры компаний"),
    ("task_types", '["Замена лобового стекла","Детейлинг","Кузовной ремонт","Химчистка","Полировка"]', "Типы задач"),
    ("contact_methods", '["telegram","whatsapp","phone","email"]', "Способы связи"),
]


def seed():
    db = SessionLocal()
    try:
        for cfg in ADMIN_CONFIGS:
            existing = AdminConfigCRUD.get_by_key(db, cfg[0])
            if existing:
                AdminConfigCRUD.update(db, existing.id, value=cfg[1], description=cfg[2])
            else:
                AdminConfigCRUD.create(db, key=cfg[0], value=cfg[1], description=cfg[2])
        print("Admin configs: 5")

        for i, lead_data in enumerate(LEADS):
            lead = LeadCRUD.create(db, **lead_data)
            LeadBehaviorCRUD.create(db, lead_id=lead.id, **BEHAVIORS[i])
        print("Leads: 5")
        print("Lead behaviors: 5")
        print("Done.")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
