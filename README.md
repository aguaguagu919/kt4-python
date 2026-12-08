# Защищённый API-модуль
Установите зависимости (`pip install -r requirements.txt`), задайте JWT_SECRET и запустите API. В PowerShell:

```powershell
$env:JWT_SECRET = python -c "import secrets; print(secrets.token_hex(32))"
python -m uvicorn app.main:app
```

Swagger UI открыт по http://localhost:8000/docs. Через POST /auth/register зарегистрируйте отдельный email администратора. Из второго терминала в той же папке выполните `python -m app.make_admin <email>`. Обычная регистрация всегда назначает роль user.

## Демонстрация в Postman
Импортируйте `auth.postman_collection.json`. Укажите в переменных коллекции adminEmail и adminPassword для созданного администратора. На свежем запуске сервера выполните коллекцию по порядку. Она регистрирует обычного пользователя, повторяет регистрацию (409), входит под обеими ролями, проверяет профиль с токеном и без него (401), проверяет /admin (403 и 200) и шестую попытку входа с одного адреса (429). Для повторного запуска дождитесь новой минуты или перезапустите сервер.
