from pathlib import Path
from pypdf import PdfReader

# Пути относительно папки проекта.
raw_folder = Path('data/raw')
output_file = Path('data/source.txt')

# Сведения об авторах, публикациях и лицензиях.
sources = [
    ('article_1.pdf', 'Егоренко Т.А., Лобанова А.В., Чумаченко Д.В. (2023). Опросник «Школьная тревожность» Б. Филлипса: результаты стандартизации русскоязычной версии «Тест школьной тревожности Филлипса».', '10.17759/bppe.2023200303'),
    ('article_2.pdf', 'Тарасова С.Ю., Осницкий А.К. (2015). Психофизиологические и поведенческие показатели школьной тревожности.', '10.17759/pse.2015200107'),
    ('article_3.pdf', 'Иванова А.О., Степанова О.С. (2024). Особенности тревожности школьников во взаимосвязи с психологической безопасностью образовательной среды.', '10.17759/epps.2024010302'),
    ('article_4.pdf', 'Рудомазина В.М. (2016). Современная картина проявления тревожности у детей младшего школьного возраста.', '10.17759/psyedu.2016080107'),
    ('article_5.pdf', 'Дунская Т.П. (2020). Программа коррекции школьной дезадаптации детей младшего школьного возраста средствами арт-терапии «Я и мы».', '10.17759/bppe.2020170404'),
]


def parse_source():
    # Собираем тексты, сохраняя номера страниц для проверки источников.
    parts = ['Научные источники проекта «Школьная тревожность»\nТекст извлечён из PDF; форматирование изменено автоматически.']
    total_chars = 0
    try:
        for filename, citation, doi in sources:
            reader = PdfReader(raw_folder / filename)
            parts.append(f'\n=== {filename} ===\n{citation}\nhttps://doi.org/{doi}\nЛицензия: CC BY-NC 4.0 — https://creativecommons.org/licenses/by-nc/4.0/\n')
            article_chars = 0
            for number, page in enumerate(reader.pages, start=1):
                # Убираем лишние пробелы, оставляя исходный текст.
                text = ' '.join((page.extract_text() or '').split())
                parts.append(f'\n[Страница PDF {number}]\n{text}')
                article_chars += len(text)
            if article_chars < 5000:
                print(f'Предупреждение: в {filename} извлечено менее 5000 символов. Файл source.txt не сохранён.')
                return
            total_chars += article_chars
            print(f'{filename}: {len(reader.pages)} страниц, {article_chars} символов')

        # Проверяем минимальный объём по техническому заданию.
        if total_chars < 5000:
            print('Предупреждение: извлечено менее 5000 символов. Файл source.txt не сохранён.')
            return
        output_file.write_text('\n'.join(parts) + '\n', encoding='utf-8')
        print(f'Готово! Создан {output_file}: {total_chars} символов текста.')
    except Exception as error:
        print(f'Ошибка обработки: {error}. Проверьте папку data/raw и PDF-файлы.')


if __name__ == '__main__':
    parse_source()
