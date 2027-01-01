# Proposal Brief Builder

Создаёт редактируемый DOCX-бриф: контекст, объём, приёмка и условия из JSON.

## Запуск

Python 3.9+. Из каталога проекта:

```sh
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 main.py example.json brief.docx
python3 -m unittest -v
```

Зависимость python-docx устанавливается отдельно; документ — черновик, не договор.

Примерные данные вымышлены. Работа локальная, без отправок, платных сервисов и токенов. При наличии выходного файла программа откажется его перезаписывать: укажите новое имя.

## Основа и лицензии

Самостоятельная реализация, MIT (см. LICENSE). Связанный проект: [proposal-brief](https://github.com/python-openxml/python-docx) (MIT). Это не официальный продукт и не копия исходников проекта. У сторонних зависимостей сохраняются их лицензии.
