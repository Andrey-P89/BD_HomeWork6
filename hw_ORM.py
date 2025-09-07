import sqlalchemy
import json
from sqlalchemy.orm import sessionmaker
from hw_models import create_tables, Publisher, Shop, Book, Stock, Sale
from dotenv import load_dotenv
import os

load_dotenv()
login = os.getenv('LOGIN')
password = os.getenv('PASSWORD')
host = os.getenv('HOST')
port = os.getenv('PORT')
db_name = os.getenv('DB_NAME')

DSN = f'postgresql://{login}:{password}@{host}:{port}/{db_name}'
engine = sqlalchemy.create_engine(DSN)

create_tables(engine)
Session = sessionmaker(bind=engine)
session = Session()

with open('tests_data.json', 'r') as fd:
    data = json.load(fd)
for record in data:
    model = {
        'publisher': Publisher,
        'shop': Shop,
        'book': Book,
        'stock': Stock,
        'sale': Sale,
    }[record.get('model')]
    session.add(model(id=record.get('pk'), **record.get('fields')))
session.commit()

def get_Publisher(input_value):
    if input_value.isdigit():
        q = session.query(
            Book, Shop, Sale,
        ).select_from(Shop). \
            join(Stock, Stock.id_shop == Shop.id). \
            join(Book, Book.id == Stock.id_book). \
            join(Publisher, Publisher.id == Book.id_publisher). \
            join(Sale, Sale.id_stock == Stock.id). \
            filter(Publisher.id == input_value). \
            all()
    else:
        q = session.query(
            Book, Shop, Sale,
        ).select_from(Shop). \
            join(Stock, Stock.id_shop == Shop.id). \
            join(Book, Book.id == Stock.id_book). \
            join(Publisher, Publisher.id == Book.id_publisher). \
            join(Sale, Sale.id_stock == Stock.id). \
            filter(Publisher.name == input_value). \
            all()

    for book, shop, sale in q:
        print(f"{book.title: <40} | {shop.name: <10} | {sale.price: <4} | {sale.date_sale.strftime('%d-%m-%Y')}")

input_value = input('Введите имя или идентификатор издателя: ')
get_Publisher(input_value)
session.close()