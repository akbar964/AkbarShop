import os
import time
import django
import requests

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'myshop.settings')
django.setup()

from shop.models import Product

# loremflickr.com — бесплатные фото по ключевому слову, без API-ключа
KEYWORDS = {
    'smartfon-xphone-15':         'smartphone',
    'noutbuk-probook-14':         'laptop',
    'naushniki-soundmax':         'headphones',
    'fitwatch-pro':               'smartwatch',
    'futbolka-classic-white':     'tshirt',
    'dzhinsy-slim-fit':           'jeans',
    'django-dlya-professionalov': 'book',
    'chistyj-kod':                'book',
    'ganteli-2x5kg':              'dumbbells',
    'kovrik-dlya-jogi':           'yoga',
}

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'
}

os.makedirs('media/products', exist_ok=True)

for product in Product.objects.all():
    keyword = KEYWORDS.get(product.slug, 'product')
    save_path = f'media/products/{product.slug}.jpg'

    if os.path.exists(save_path) and os.path.getsize(save_path) > 5000:
        print(f'  пропускаем (уже есть): {product.name}')
        product.image = f'products/{product.slug}.jpg'
        product.save()
        continue

    # loremflickr даёт случайное фото по тегу, каждый раз разное
    url = f'https://loremflickr.com/800/800/{keyword}'
    print(f'Скачиваю [{product.name}] ({keyword}) ...', end=' ', flush=True)

    try:
        r = requests.get(url, headers=HEADERS, timeout=20, allow_redirects=True)
        if r.status_code == 200 and len(r.content) > 5000:
            with open(save_path, 'wb') as f:
                f.write(r.content)
            product.image = f'products/{product.slug}.jpg'
            product.save()
            print(f'✓  {len(r.content)//1024} KB')
        else:
            print(f'✗  статус {r.status_code}')
    except Exception as e:
        print(f'✗  {e}')

    time.sleep(0.5)

print('\nГотово! http://127.0.0.1:8000/')
