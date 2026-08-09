# HeroGenerator v6.2

Генератор напрямую читает подтверждённые данные из `HMOS_Product_Master_Registry_v1.1.xlsx`. Для точного сопоставления укажите `product_id` и, при наличии, `sku_id` в `product_data.json`. Неподтверждённые размеры, материалы и комплектация не публикуются.

## Проверка брендов

В режиме `release` локальный Windows Media OCR запускается автоматически. В Preview его можно включить ключом `--ocr`. Обнаружение контрольного бренд-слова блокирует выпуск и отражается в `HMOS_RELEASE_QA.json`.

## Визуальные эталоны

После визуального утверждения полного комплекта запустите генератор с `--approve-baseline`. Следующие запуски сравнят все слайды и защищённые зоны Hero, полотен и рук с утверждённым состоянием. Изменения появятся как `visual_regression_change` в QA-отчёте.

## Примеры

```powershell
py -3 .\project_generator.py --mode preview --ocr
py -3 .\project_generator.py --mode preview --ocr --approve-baseline
```

Обычный запуск через `3_START_PROJECT_SLIDES.bat` уже включает OCR автоматически.
